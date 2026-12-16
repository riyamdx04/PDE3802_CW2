"""Combine ArUco and YOLO detection with 3D pose estimation."""

import cv2
import numpy as np

from core import aruco
from core.config import keypoint_objects, resolve
from core.pose_utils import solve_keypoint_pose


class PosePipeline:

    def __init__(self, cfg, K, D, model_path=None, use_model=True):

        # Store the camera calibration parameters
        self.K = K
        self.D = D

        # Store the TF frame name associated with each ArUco marker
        self.tag_frames = {}

        for marker_id, marker_details in cfg["aruco"]["tags"].items():

            self.tag_frames[int(marker_id)] = marker_details["frame"]

        # Physical ArUco marker size in metres
        self.tag_size = float(cfg["aruco"]["tag_size_m"])

        # Load the physical 3D keypoints of tagless objects
        self.objects = keypoint_objects(cfg)

        # Minimum confidence required for each detected keypoint
        self.kpt_conf = float(
            cfg["detector"].get("keypoint_conf", 0.5)
        )

        # Initially, the YOLO detector is disabled
        self.detector = None

        # Load YOLO only when tagless detection is enabled
        if use_model and self.objects:

            from core.keypoint_detector import KeypointDetector

            # Select the model path
            if model_path is None:
                model_path = cfg["detector"]["model"]

            # Retrieve the object detection confidence threshold
            detection_confidence = float(
                cfg["detector"].get("conf", 0.5)
            )

            # Initialise the keypoint detector
            self.detector = KeypointDetector(
                resolve(model_path),
                conf=detection_confidence
            )

    def process(self, frame):
        """Detect objects and return their poses and annotated image."""

        # Store the estimated poses
        poses = {}

        # Handle a missing camera frame
        if frame is None:
            return poses, None

        # Copy the image before drawing annotations
        annotated = frame.copy()

        # Detect the two ArUco-tagged objects
        self.detect_tagged_objects(frame, annotated, poses)

        # Detect the three tagless objects
        if self.detector is not None:
            self.detect_tagless_objects(frame, annotated, poses)

        # Draw the coordinate axes of successfully estimated poses
        self.draw_poses(annotated, poses)

        return poses, annotated

    def detect_tagged_objects(self, frame, annotated, poses):
        """Detect ArUco markers and estimate their 3D poses."""

        # Convert the camera image to grayscale
        gray_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )

        # Detect ArUco markers
        corners, ids = aruco.detect_markers(gray_frame)

        # Stop if no markers were detected
        if ids is None:
            return

        # Draw the detected marker boundaries
        cv2.aruco.drawDetectedMarkers(
            annotated,
            corners,
            ids
        )

        # Process each detected marker
        for marker_corners, marker_id in zip(corners, ids.flatten()):

            # Convert the marker ID into an integer
            marker_id = int(marker_id)

            # Retrieve the configured TF frame name
            frame_name = self.tag_frames.get(marker_id)

            # Ignore markers that are not part of the coursework
            if frame_name is None:
                continue

            # Estimate the marker position and orientation
            result = aruco.estimate_pose(
                marker_corners,
                self.K,
                self.D,
                self.tag_size
            )

            # Store successful pose estimates
            if result is not None:

                poses[frame_name] = result

    def detect_tagless_objects(self, frame, annotated, poses):
        """Detect tagless objects and estimate their 3D poses."""

        # Run YOLO keypoint detection
        detections = self.detector.detect(frame)

        # Process every detected object
        for object_name, detection in detections.items():

            # Retrieve the object's physical keypoint configuration
            object_specification = self.objects.get(object_name)

            # Ignore objects that are not configured
            if object_specification is None:
                continue

            # Retrieve the detected 2D keypoints
            image_points = detection["xy"]

            # Retrieve the confidence of each keypoint
            keypoint_confidences = detection["kconf"]

            # Retrieve the physical 3D keypoints
            object_points = object_specification["pts"]

            # Check that the keypoint dimensions are correct
            if image_points.shape != (6, 2):
                continue

            if object_points.shape != (6, 3):
                continue

            if keypoint_confidences.shape != (6,):
                continue

            # Identify valid and sufficiently confident keypoints
            visible = (
                (keypoint_confidences >= self.kpt_conf)
                & np.isfinite(keypoint_confidences)
                & np.all(np.isfinite(image_points), axis=1)
            )

            # Draw the object bounding box
            x1, y1, x2, y2 = detection["box"]

            cv2.rectangle(
                annotated,
                (int(x1), int(y1)),
                (int(x2), int(y2)),
                (255, 255, 0),
                2
            )

            # Display the object name and detection confidence
            confidence = detection["score"]

            cv2.putText(
                annotated,
                f"{object_name}: {confidence:.2f}",
                (int(x1), max(15, int(y1) - 10)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 0),
                1
            )

            # Draw the detected keypoints
            for index, point in enumerate(image_points):

                # Ignore invalid coordinates
                if not np.all(np.isfinite(point)):
                    continue

                x, y = point

                # Green indicates a confident keypoint
                if visible[index]:
                    colour = (0, 255, 0)

                # Red indicates a low-confidence keypoint
                else:
                    colour = (0, 0, 255)

                cv2.circle(
                    annotated,
                    (int(x), int(y)),
                    4,
                    colour,
                    -1
                )

                # Display the keypoint index
                cv2.putText(
                    annotated,
                    str(index),
                    (int(x) + 5, int(y) - 5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.4,
                    colour,
                    1
                )

            # At least four valid keypoints are required
            if np.count_nonzero(visible) < 4:
                continue

            # Estimate the object's 3D pose using valid keypoints
            result = solve_keypoint_pose(
                object_points[visible],
                image_points[visible],
                self.K,
                self.D
            )

            # Store successful pose estimates
            if result is not None:

                rotation_vector, translation_vector, error = result

                frame_name = object_specification["frame"]

                poses[frame_name] = (
                    rotation_vector,
                    translation_vector
                )

                # Display the mean reprojection error
                cv2.putText(
                    annotated,
                    f"Error: {error:.2f}px",
                    (int(x1), int(y2) + 15),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 255),
                    1
                )

    def draw_poses(self, annotated, poses):
        """Draw coordinate axes and depth for estimated poses."""

        # Process every successfully estimated pose
        for frame_name, pose in poses.items():

            rotation_vector, translation_vector = pose

            # Draw coordinate axes with a length of 4 cm
            cv2.drawFrameAxes(
                annotated,
                self.K,
                self.D,
                rotation_vector,
                translation_vector,
                0.04
            )

            # Project the object's coordinate origin onto the image
            origin, _ = cv2.projectPoints(
                np.zeros((1, 3)),
                rotation_vector,
                translation_vector,
                self.K,
                self.D
            )

            # Retrieve the image coordinates of the origin
            x, y = origin.reshape(2)

            # Retrieve the object's translation coordinates
            translation = np.asarray(
                translation_vector
            ).reshape(-1)

            # Display the frame name and depth along the camera Z-axis
            cv2.putText(
                annotated,
                f"{frame_name} z={translation[2]:.2f}m",
                (int(x) + 6, int(y) - 6),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 255),
                1
            )