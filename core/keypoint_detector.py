"""Detect tagless objects and their 2D keypoints using YOLO."""

import numpy as np


class KeypointDetector:

    def __init__(self, model_path, conf=0.5, imgsz=416):

        # Import YOLO only when tagless detection is required
        from ultralytics import YOLO

        # Load the trained pose estimation model
        self.model = YOLO(model_path, task="pose")

        # Minimum object detection confidence
        self.conf = conf

        # Model input image size
        self.imgsz = imgsz

    def detect(self, frame):
        """Detect objects and return the best detection per class."""

        # Store the detected objects
        found = {}

        # Return an empty dictionary if no image is available
        if frame is None:
            return found

        # Run YOLO pose estimation on the camera image
        results = self.model(
            frame,
            conf=self.conf,
            imgsz=self.imgsz,
            device="cpu",
            verbose=False
        )

        # Get the prediction result for the current image
        result = results[0]

        # Check whether any objects were detected
        if result.boxes is None:
            return found

        if len(result.boxes) == 0:
            return found

        # Check whether keypoints are available
        if result.keypoints is None:
            return found

        # Extract the 2D keypoint coordinates
        keypoint_coordinates = result.keypoints.xy.cpu().numpy()

        # Extract the confidence of each keypoint
        if result.keypoints.conf is not None:
            keypoint_confidences = (
                result.keypoints.conf.cpu().numpy()
            )
        else:
            keypoint_confidences = np.ones(
                keypoint_coordinates.shape[:2]
            )

        # Process each detected object
        for index, box in enumerate(result.boxes):

            # Retrieve the object class ID
            class_id = int(box.cls.item())

            # Retrieve the object class name
            object_name = result.names[class_id]

            # Retrieve the object detection confidence
            confidence_score = float(box.conf.item())

            # Retrieve the keypoints for this object
            object_keypoints = keypoint_coordinates[index]

            # Retrieve the keypoint confidence values
            object_keypoint_confidences = (
                keypoint_confidences[index]
            )

            # Each object must contain six 2D keypoints
            if object_keypoints.shape != (6, 2):
                continue

            # Check whether this is the best detection
            save_detection = False

            if object_name not in found:
                save_detection = True

            elif confidence_score > found[object_name]["score"]:
                save_detection = True

            # Store the best detection for each object class
            if save_detection:

                found[object_name] = {
                    "score": confidence_score,
                    "xy": object_keypoints,
                    "kconf": object_keypoint_confidences,
                    "box": box.xyxy[0].cpu().numpy()
                }

        return found