"""Calculate and smooth the 3D poses of detected objects."""

import cv2
import numpy as np


def solve_keypoint_pose(
    points_3d,
    points_2d,
    K,
    D,
    min_points=4,
    max_error_px=8.0
):
    """Estimate an object's 3D position and orientation."""

    # Convert physical 3D keypoints into NumPy arrays
    object_points = np.asarray(
        points_3d,
        dtype=np.float32
    ).reshape(-1, 3)

    # Convert detected 2D keypoints into NumPy arrays
    image_points = np.asarray(
        points_2d,
        dtype=np.float32
    ).reshape(-1, 2)

    # Check that the number of 3D and 2D points matches
    if len(object_points) != len(image_points):
        return None

    # At least four corresponding points are required
    if len(object_points) < max(4, min_points):
        return None

    # Reject invalid numerical values
    if not np.all(np.isfinite(object_points)):
        return None

    if not np.all(np.isfinite(image_points)):
        return None

    # Centre the physical keypoints to examine their geometry
    centred_points = object_points - np.mean(
        object_points,
        axis=0
    )

    # Determine whether the points are planar or non-planar
    point_rank = np.linalg.matrix_rank(centred_points)

    # Reject points that are identical or arranged in a line
    if point_rank < 2:
        return None

    # Select the pose estimation method
    if point_rank == 2:

        # IPPE is suitable for planar objects such as the calculator
        pose_method = cv2.SOLVEPNP_IPPE

    else:

        # EPNP is suitable for non-planar objects
        pose_method = cv2.SOLVEPNP_EPNP

    try:

        # Estimate the rotation and translation vectors
        success, rotation_vector, translation_vector = cv2.solvePnP(
            object_points,
            image_points,
            K,
            D,
            flags=pose_method
        )

        # Stop if pose estimation fails
        if not success:
            return None

        # Refine the estimated pose to improve accuracy
        rotation_vector, translation_vector = cv2.solvePnPRefineLM(
            object_points,
            image_points,
            K,
            D,
            rotation_vector,
            translation_vector
        )

        # Project the physical 3D points back onto the image
        projected_points, _ = cv2.projectPoints(
            object_points,
            rotation_vector,
            translation_vector,
            K,
            D
        )

    except cv2.error:
        return None

    # Reject invalid pose values
    if not np.all(np.isfinite(rotation_vector)):
        return None

    if not np.all(np.isfinite(translation_vector)):
        return None

    # Convert projected points into 2D coordinates
    projected_points = projected_points.reshape(-1, 2)

    # Calculate the pixel distance between each pair of points
    point_errors = np.linalg.norm(
        projected_points - image_points,
        axis=1
    )

    # Calculate the mean reprojection error
    reprojection_error = float(np.mean(point_errors))

    # Reject invalid or inaccurate pose estimates
    if not np.isfinite(reprojection_error):
        return None

    if reprojection_error > max_error_px:
        return None

    # Convert the rotation vector into a rotation matrix
    rotation_matrix, _ = cv2.Rodrigues(rotation_vector)

    # Transform the physical keypoints into camera coordinates
    camera_points = (
        rotation_matrix @ object_points.T
        + translation_vector.reshape(3, 1)
    )

    # Reject poses that place the object behind the camera
    if float(translation_vector.reshape(-1)[2]) <= 0:
        return None

    if np.any(camera_points[2] <= 0):
        return None

    # Return the estimated pose and reprojection error
    return rotation_vector, translation_vector, reprojection_error


class PoseSmoother:
    """Reduce sudden changes in object position and orientation."""

    def __init__(self, alpha=0.5, hold_s=0.3):

        # Check the smoothing parameters
        if alpha <= 0 or alpha > 1:
            raise ValueError("Alpha must be greater than 0 and at most 1")

        if hold_s < 0:
            raise ValueError("Hold time cannot be negative")

        # Weight assigned to the latest detected pose
        self.alpha = alpha

        # Time to retain a pose after detection is lost
        self.hold_s = hold_s

        # Store the latest pose of each object
        self._state = {}

    def update(self, name, tvec, quat, now):
        """Update the stored pose of an object."""

        # Convert translation into a position array
        position = np.asarray(
            tvec,
            dtype=float
        ).reshape(-1)

        # Convert rotation into a quaternion array
        quaternion = np.asarray(
            quat,
            dtype=float
        ).reshape(-1)

        # Check the position and quaternion dimensions
        if position.shape != (3,):
            return

        if quaternion.shape != (4,):
            return

        # Reject invalid numerical values
        if not np.all(np.isfinite(position)):
            return

        if not np.all(np.isfinite(quaternion)):
            return

        # Normalise the quaternion
        quaternion_length = np.linalg.norm(quaternion)

        if quaternion_length == 0:
            return

        quaternion = quaternion / quaternion_length

        # Retrieve the previously stored pose
        previous_pose = self._state.get(name)

        # Smooth the pose if a recent previous pose exists
        if previous_pose is not None:

            time_difference = now - previous_pose["t"]

            if 0 <= time_difference < 1.0:

                # Ensure both quaternions use the same sign
                if np.dot(previous_pose["q"], quaternion) < 0:
                    quaternion = -quaternion

                # Smooth the position
                position = (
                    self.alpha * position
                    + (1 - self.alpha) * previous_pose["p"]
                )

                # Smooth the orientation
                quaternion = (
                    self.alpha * quaternion
                    + (1 - self.alpha) * previous_pose["q"]
                )

                # Normalise the smoothed quaternion
                quaternion = quaternion / np.linalg.norm(quaternion)

        # Store the updated pose
        self._state[name] = {
            "p": position,
            "q": quaternion,
            "t": now
        }

    def current(self, now):
        """Return objects whose poses are still recent."""

        active_poses = {}

        # Examine every stored object
        for object_name, object_pose in self._state.items():

            # Calculate the time since the last detection
            elapsed_time = now - object_pose["t"]

            # Keep the pose only within the allowed hold time
            if 0 <= elapsed_time <= self.hold_s:

                active_poses[object_name] = (
                    object_pose["p"],
                    object_pose["q"]
                )

        return active_poses