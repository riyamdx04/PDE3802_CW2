"""Test object detection and 3D pose estimation using a saved image."""

import argparse

import cv2

from core.aruco import rvec_quaternion
from core.calibration_io import load_calibration
from core.config import load_config, resolve
from core.pipeline import PosePipeline


def main():

    # Create the command-line argument parser
    parser = argparse.ArgumentParser(
        description="Test object pose estimation using an image"
    )

    # Specify the input image
    parser.add_argument(
        "--image",
        required=True
    )

    # Specify the trained YOLO model
    parser.add_argument(
        "--model",
        default="models/best.pt"
    )

    # Specify an optional calibration file
    parser.add_argument(
        "--calib",
        default=None
    )

    # Specify the object configuration file
    parser.add_argument(
        "--config",
        default="config/objects.yaml"
    )

    # Specify the output image filename
    parser.add_argument(
        "--out",
        default="result.jpg"
    )

    args = parser.parse_args()

    # Load the object configuration
    config = load_config(args.config)

    # Select the camera calibration file
    calibration_file = config["camera"]["calibration_file"]

    if args.calib is not None:
        calibration_file = args.calib

    # Load the camera calibration parameters
    camera_matrix, distortion_coefficients, image_size = (
        load_calibration(resolve(calibration_file))
    )

    # Load the input image
    frame = cv2.imread(args.image)

    # Verify that the image was loaded successfully
    if frame is None:

        raise SystemExit(
            f"Unable to read image: {args.image}"
        )

    # Retrieve the actual image resolution
    actual_size = (
        frame.shape[1],
        frame.shape[0]
    )

    print("Image resolution:", actual_size)
    print("Calibration resolution:", image_size)

    # Ensure the image matches the calibration resolution
    if actual_size != tuple(image_size):

        raise SystemExit(
            "Image resolution does not match calibration resolution. "
            "Use an image captured with the calibrated camera "
            "at the correct resolution."
        )

    # Initialise the object detection and pose estimation pipeline
    pipeline = PosePipeline(
        config,
        camera_matrix,
        distortion_coefficients,
        model_path=args.model
    )

    # Detect objects and estimate their 3D poses
    poses, annotated = pipeline.process(frame)

    # Display the number of successful pose estimates
    print("Number of valid object poses:", len(poses))

    # Display each object's estimated position and orientation
    for frame_name, pose in poses.items():

        rotation_vector, translation_vector = pose

        position = translation_vector.reshape(-1)

        quaternion = rvec_quaternion(
            rotation_vector
        )

        print("\nObject frame:", frame_name)

        print(f"X: {position[0]:+.3f} m")
        print(f"Y: {position[1]:+.3f} m")
        print(f"Z: {position[2]:.3f} m")

        print("Quaternion orientation:")

        print(f"qx: {quaternion[0]:+.4f}")
        print(f"qy: {quaternion[1]:+.4f}")
        print(f"qz: {quaternion[2]:+.4f}")
        print(f"qw: {quaternion[3]:+.4f}")

    # Inform the user when no valid poses are available
    if len(poses) == 0:

        print("No valid object poses estimated")

    # Save the annotated output image
    saved = cv2.imwrite(
        args.out,
        annotated
    )

    if saved:

        print("\nAnnotated image saved:", args.out)

    else:

        raise SystemExit(
            "Unable to save the annotated image"
        )


if __name__ == "__main__":
    main()