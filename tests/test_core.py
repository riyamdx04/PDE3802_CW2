"""Run from the repository root:  python -m unittest tests.test_core -v"""
import unittest

import cv2
import numpy as np
from scipy.spatial.transform import Rotation

from core import aruco
from core.config import keypoint_objects
from core.pose_utils import PoseSmoother, solve_keypoint_pose
from scripts.calibrate_pi import calibrate

K = np.array([[600.0, 0, 320], [0, 600.0, 240], [0, 0, 1]])
D = np.zeros(5)


class QuaternionTests(unittest.TestCase):
    def test_matches_scipy_for_random_and_extreme_rotations(self):
        rotations = list(Rotation.random(300, random_state=1).as_rotvec())
        for axis in np.eye(3):                       # 180 degree turns hit the rare branches
            rotations.append(axis * np.pi)
        for rv in rotations:
            q = np.array(aruco.rvec_quaternion(np.array(rv).reshape(3, 1)))
            ref = Rotation.from_rotvec(rv).as_quat()
            self.assertTrue(np.allclose(q, ref, atol=1e-6) or np.allclose(q, -ref, atol=1e-6), rv)


class ArucoTests(unittest.TestCase):
    def test_tag_pose(self):
        dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
        tag = cv2.aruco.generateImageMarker(dictionary, 0, 200)
        canvas = np.full((480, 640), 255, np.uint8)
        canvas[140:340, 220:420] = tag               # 200 px tag centred on the image
        corners, ids = aruco.detect_markers(canvas)
        self.assertEqual(ids.flatten().tolist(), [0])
        # Estimate the pose using our 36 mm ArUco marker
        rvec, tvec = aruco.estimate_pose(
            corners[0],
            K,
            D,
            0.036
        )

        # Expected depth using the synthetic camera parameters
        # Z = focal length * marker size / marker width in pixels
        expected_depth = 600.0 * 0.036 / 200

        # Verify that the estimated position is close to the expected position
        self.assertTrue(
            np.allclose(
                tvec.ravel(),
                [0, 0, expected_depth],
                atol=0.005
            ),
            tvec.ravel()
        )

class KeypointPoseTests(unittest.TestCase):
    pts3d = np.array([[0, 0, 0], [0.10, 0, 0], [0.10, 0.15, 0], [0, 0.15, 0],
                      [0.05, 0.07, 0.05], [0.02, 0.10, 0.08]], np.float32)
    rvec = np.array([0.2, -0.3, 0.1])
    tvec = np.array([0.05, -0.02, 0.6])

    def project(self, noise=0.0):
        pts, _ = cv2.projectPoints(self.pts3d, self.rvec, self.tvec, K, D)
        pts = pts.reshape(-1, 2)
        return pts + np.random.default_rng(0).normal(0, noise, pts.shape) if noise else pts

    def test_six_points_with_noise(self):
        rvec, tvec, err = solve_keypoint_pose(self.pts3d, self.project(0.5), K, D)
        self.assertLess(np.linalg.norm(tvec.ravel() - self.tvec), 0.02)
        self.assertLess(err, 2.0)

    def test_four_visible_points(self):
        result = solve_keypoint_pose(self.pts3d[:4], self.project()[:4], K, D)
        self.assertIsNotNone(result)
        self.assertLess(np.linalg.norm(result[1].ravel() - self.tvec), 0.01)

    def test_too_few_points_or_garbage_is_rejected(self):
        self.assertIsNone(solve_keypoint_pose(self.pts3d[:3], self.project()[:3], K, D))
        garbage = np.random.default_rng(3).uniform(0, 600, (6, 2))
        self.assertIsNone(solve_keypoint_pose(self.pts3d, garbage, K, D))


class SmootherTests(unittest.TestCase):
    def test_hold_and_expire(self):
        s = PoseSmoother(alpha=0.5, hold_s=0.3)
        s.update("a", [0, 0, 1], [0, 0, 0, 1], now=10.0)
        s.update("a", [0, 0, 2], [0, 0, 0, 1], now=10.1)
        self.assertAlmostEqual(s.current(10.2)["a"][0][2], 1.5)
        self.assertIn("a", s.current(10.35))
        self.assertEqual(s.current(10.6), {})


class ConfigTests(unittest.TestCase):
    def test_unfilled_objects_are_skipped_and_filled_ones_kept(self):
        full = [[0, 0, 0]] * 6
        cfg = {"keypoint_objects": {"mug": {"frame": "m", "keypoints_3d": [[None, None, None]] * 6},
                                    "bottle": {"frame": "b", "keypoints_3d": full}}}
        self.assertEqual(list(keypoint_objects(cfg)), ["bottle"])


class CalibrationTests(unittest.TestCase):
    def test_recovers_focal_length(self):
        board = np.zeros((54, 3), np.float32)
        # Generate the 54 internal chessboard corners
        # Each chessboard square measures 26 mm
        board[:, :2] = (
            np.mgrid[0:9, 0:6].T.reshape(-1, 2) * 0.026
        )
        rng = np.random.default_rng(0)
        obj, img = [], []
        for _ in range(15):
            rv = rng.uniform(-0.4, 0.4, 3)
            tv = np.array([-0.1, -0.06, 0.0]) + rng.uniform([-0.05, -0.05, 0.4], [0.05, 0.05, 0.7])
            pts, _ = cv2.projectPoints(board, rv, tv, K, D)
            obj.append(board)
            img.append(pts.astype(np.float32))
        K_est, _D, rms = calibrate(obj, img, (640, 480))
        self.assertLess(rms, 0.1)
        self.assertAlmostEqual(K_est[0, 0] / 600.0, 1.0, delta=0.02)


if __name__ == "__main__":
    unittest.main()
