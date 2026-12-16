"""Run live object detection, pose estimation and ROS 2 publishing."""

import argparse
import sys
import time

import cv2

from core.aruco import rvec_quaternion
from core.calibration_io import load_calibration
from core.camera import Camera
from core.config import load_config, resolve
from core.pipeline import PosePipeline
from core.pose_utils import PoseSmoother


def main():

    # Create the command-line argument parser
    parser = argparse.ArgumentParser(
        description="Live object detection and 3D pose estimation"
    )

    # Specify the object configuration file
    parser.add_argument(
        "--config",
        default="config/objects.yaml"
    )

    # Select the camera source
    parser.add_argument(
        "--source",
        default="auto",
        choices=["auto", "picamera", "opencv"]
    )

    # Enable ROS 2 publishing
    parser.add_argument(
        "--ros",
        action="store_true",
        help="Publish object transforms and annotated images"
    )

    # Enable the live camera preview
    parser.add_argument(
        "--show",
        action="store_true",
        help="Display the annotated camera image"
    )

    # Disable YOLO for ArUco-only testing
    parser.add_argument(
        "--no-model",
        action="store_true",
        help="Detect ArUco markers only"
    )

    # Save the latest annotated image
    parser.add_argument(
        "--save-frame",
        help="Save the latest annotated camera image"
    )

    # Allow a different calibration file for testing
    parser.add_argument(
        "--calibration",
        help="Override the configured camera calibration file"
    )

    # Read the command-line arguments
    args = parser.parse_args()

    # Load the object configuration
    config = load_config(args.config)

    # Retrieve the camera calibration file
    calibration_file = config["camera"]["calibration_file"]

    if args.calibration is not None:
        calibration_file = args.calibration

    # Load camera calibration parameters
    camera_matrix, distortion_coefficients, image_size = (
        load_calibration(resolve(calibration_file))
    )

    print("Calibration file:", calibration_file)
    print("Calibration resolution:", image_size)

    # Determine whether YOLO detection should be enabled
    use_model = True

    if args.no_model:
        use_model = False

    # Initialise the integrated detection pipeline
    pipeline = PosePipeline(
        config,
        camera_matrix,
        distortion_coefficients,
        use_model=use_model
    )

    # Initialise the pose smoother
    smoother = PoseSmoother()

    # Initially, no camera or ROS node is active
    camera = None
    ros = None

    try:

        # Connect to the selected camera
        camera = Camera(
            size=image_size,
            source=args.source
        )

        # Initialise ROS 2 when requested
        if args.ros:

            try:

                from core.ros_output import RosOutput

            except ImportError as error:

                raise RuntimeError(
                    "ROS 2 is unavailable. Source the ROS environment first."
                ) from error

            ros = RosOutput(
                config["camera"]["frame_id"]
            )

        # Display the current system configuration
        print("Camera source:", camera.kind)

        if pipeline.detector is not None:
            print("YOLO detection: Enabled")
        else:
            print("YOLO detection: Disabled")

        if ros is not None:
            print("ROS 2 publishing: Enabled")
        else:
            print("ROS 2 publishing: Disabled")

        print("Press Ctrl+C to stop the program")

        # Initialise FPS measurement
        frame_count = 0
        last_print = time.monotonic()

        # Count consecutive failed camera captures
        failed_frames = 0

        # Continuously process live camera images
        while True:

            # Capture a camera frame
            frame = camera.read()

            # Handle unsuccessful camera captures
            if frame is None:

                failed_frames = failed_frames + 1

                if failed_frames >= 30:

                    raise RuntimeError(
                        "Camera failed to capture 30 consecutive frames"
                    )

                time.sleep(0.05)

                continue

            # Reset the failed capture counter
            failed_frames = 0

            # Retrieve the actual camera resolution
            actual_size = (
                frame.shape[1],
                frame.shape[0]
            )

            # Ensure the camera matches the calibration resolution
            if actual_size != tuple(image_size):

                raise RuntimeError(
                    f"Camera resolution {actual_size} does not match "
                    f"calibration resolution {image_size}. "
                    "Recalibrate the camera at the correct resolution."
                )

            # Detect objects and estimate their 3D poses
            poses, annotated = pipeline.process(frame)

            # Retrieve the current time for pose smoothing
            current_time = time.monotonic()

            # Process every successfully estimated pose
            for frame_name, pose in poses.items():

                rotation_vector, translation_vector = pose

                # Convert the rotation vector into a quaternion
                quaternion = rvec_quaternion(
                    rotation_vector
                )

                # Update the object's smoothed pose
                smoother.update(
                    frame_name,
                    translation_vector,
                    quaternion,
                    current_time
                )

            # Retrieve recently detected object poses
            current_poses = smoother.current(
                current_time
            )

            # Publish object transforms and annotated images
            if ros is not None:

                if not ros.node.context.ok():
                    break

                ros.publish(
                    current_poses,
                    annotated
                )

            # Display the live camera preview when requested
            if args.show:

                cv2.imshow(
                    "Object Pose Estimation",
                    annotated
                )

                # Press Q to close the preview
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

            # Count the processed camera frames
            frame_count = frame_count + 1

            # Calculate elapsed processing time
            elapsed_time = current_time - last_print

            # Display system information once per second
            if elapsed_time >= 1.0:

                # Calculate frames per second
                fps = frame_count / elapsed_time

                print(f"\nFPS: {fps:.1f}")

                # Display the detected object positions
                if len(current_poses) == 0:

                    print("No valid object poses")

                else:

                    for frame_name, pose in current_poses.items():

                        position, quaternion = pose

                        print(
                            f"{frame_name}: "
                            f"X={position[0]:+.3f} m, "
                            f"Y={position[1]:+.3f} m, "
                            f"Z={position[2]:.3f} m"
                        )

                # Save the annotated image when requested
                if args.save_frame is not None:

                    saved = cv2.imwrite(
                        args.save_frame,
                        annotated
                    )

                    if not saved:
                        print("Warning: Unable to save image")

                # Reset FPS measurement
                frame_count = 0
                last_print = current_time

    except KeyboardInterrupt:

        print("\nProgram stopped by user")

    except RuntimeError as error:

        print("Error:", error, file=sys.stderr)
        return 1

    finally:

        # Release the camera
        if camera is not None:
            camera.close()

        # Close the OpenCV preview window
        if args.show:
            cv2.destroyAllWindows()

        # Shut down the ROS node
        if ros is not None:
            ros.close()

        print("System closed")

    return 0


if __name__ == "__main__":
    sys.exit(main())