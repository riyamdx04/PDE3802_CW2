
"""Calibrate a Raspberry Pi Camera or USB webcam using a chessboard."""
import argparse
import os
import time

import cv2
import numpy as np

from core.camera import Camera
from core.config import resolve


def calibrate(object_points, image_points, image_size):
    """Calculate the camera calibration parameters."""

    rms, camera_matrix, dist_coeffs, rvecs, tvecs = cv2.calibrateCamera(
        object_points,
        image_points,
        image_size,
        None,
        None
    )

    return camera_matrix, dist_coeffs, rms


def main():

    # Define the calibration settings
    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument("--cols", type=int, default=9)
    parser.add_argument("--rows", type=int, default=6)
    parser.add_argument("--square", type=float, default=0.026)
    parser.add_argument("--frames", type=int, default=25)
    parser.add_argument("--size", default="640x480")
    parser.add_argument("--timeout", type=int, default=600)
    # Select the type of camera connected to the Raspberry Pi
    parser.add_argument(
        "--source",
        choices=["auto", "picamera", "opencv"],
        default="auto",
        help="Select the camera source"
    )

    parser.add_argument(
        "--images-dir",
        default="calibration/images_pi"
    )

    parser.add_argument(
        "--out",
        default="calibration/camera_calibration_pi.npz"
    )

    # Enable a live preview when requested
    parser.add_argument("--show", action="store_true")

    args = parser.parse_args()

    if args.frames < 10:
        raise ValueError("At least 10 calibration views are required")

    # Read the requested camera resolution
    dimensions = args.size.lower().split("x")
    width = int(dimensions[0])
    height = int(dimensions[1])

    image_size = (width, height)

    # Define the chessboard inner corners
    pattern = (args.cols, args.rows)

    # Create the known 3D coordinates of the chessboard
    board = np.zeros(
        (args.rows * args.cols, 3),
        dtype=np.float32
    )

    board[:, :2] = np.mgrid[
        0:args.cols, 0:args.rows
    ].T.reshape(-1, 2)

    # Convert the chessboard coordinates into metres
    board = board * args.square

    # Create directories for the calibration evidence
    images_directory = resolve(args.images_dir)
    output_path = resolve(args.out)

    os.makedirs(images_directory, exist_ok=True)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Initialise the selected camera
    camera = Camera(
        size=image_size,
        source=args.source
    )

    object_points = []
    image_points = []

    previous_corners = None
    previous_capture_time = 0.0

    start_time = time.monotonic()

    criteria = (
        cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER,
        30,
        0.001
    )

    print("Camera calibration started")
    print(f"Camera source: {camera.kind}")
    print(f"Resolution: {width} x {height}")
    print(f"Chessboard: {args.cols} x {args.rows} inner corners")
    print(f"Square size: {args.square} metres")
    print(f"Target views: {args.frames}")
    print("Move and tilt the chessboard slowly.")

    try:

        while len(image_points) < args.frames:

            # Stop if the calibration time limit is reached
            elapsed_time = time.monotonic() - start_time

            if elapsed_time >= args.timeout:
                print("Calibration capture time limit reached")
                break

            # Capture a camera image
            frame = camera.read()

            if frame is None:
                continue

            # Verify that the actual resolution is correct
            frame_height, frame_width = frame.shape[:2]

            if (frame_width, frame_height) != image_size:
                raise RuntimeError(
                    f"Expected {width}x{height}, "
                    f"received {frame_width}x{frame_height}"
                )

            # Convert the image to grayscale
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # Detect the chessboard inner corners
            found, corners = cv2.findChessboardCorners(
                gray,
                pattern,
                cv2.CALIB_CB_ADAPTIVE_THRESH |
                cv2.CALIB_CB_NORMALIZE_IMAGE |
                cv2.CALIB_CB_FAST_CHECK
            )

            display = frame.copy()

            if found:

                # Improve the accuracy of the detected corners
                refined_corners = cv2.cornerSubPix(
                    gray,
                    corners,
                    (11, 11),
                    (-1, -1),
                    criteria
                )

                cv2.drawChessboardCorners(
                    display,
                    pattern,
                    refined_corners,
                    found
                )

                current_time = time.monotonic()

                enough_time = (
                    current_time - previous_capture_time >= 1.0
                )

                different_position = True

                # Avoid repeatedly saving the same board position
                if previous_corners is not None:

                    movement = np.mean(
                        np.linalg.norm(
                            refined_corners - previous_corners,
                            axis=2
                        )
                    )

                    if movement < 25:
                        different_position = False

                if enough_time and different_position:

                    view_number = len(image_points) + 1

                    image_path = os.path.join(
                        images_directory,
                        f"view_{view_number:02d}.png"
                    )

                    # Save the original calibration image
                    saved = cv2.imwrite(image_path, frame)

                    if not saved:
                        raise RuntimeError(
                            f"Cannot save image: {image_path}"
                        )

                    object_points.append(board.copy())
                    image_points.append(refined_corners.copy())

                    previous_corners = refined_corners.copy()
                    previous_capture_time = current_time

                    print(
                        f"Saved view {view_number}/{args.frames}"
                    )

            # Display the live calibration preview
            if args.show:

                cv2.putText(
                    display,
                    f"Views: {len(image_points)}/{args.frames}",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

                cv2.imshow("Camera Calibration", display)

                # Press Q to finish capturing calibration views
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

    finally:

        # Release the camera even if an error occurs
        camera.close()

        if args.show:
            cv2.destroyAllWindows()

    # Check that enough calibration images were captured
    if len(image_points) < 10:
        raise RuntimeError(
            "Not enough valid calibration views. "
            "At least 10 views are required."
        )

    # Calculate the camera parameters
    camera_matrix, dist_coeffs, rms = calibrate(
        object_points,
        image_points,
        image_size
    )

    # Save the camera calibration results
    np.savez(
        output_path,
        camera_matrix=camera_matrix,
        dist_coeffs=dist_coeffs,
        image_size=np.array(image_size),
        rms=rms,
        num_views=len(image_points),
        square_size_m=args.square,
        camera_source=args.source
    )

    # Display the final calibration results
    print("\nCalibration completed")
    print(f"Number of views: {len(image_points)}")
    print(f"RMS reprojection error: {rms:.3f} pixels")

    print("\nCamera matrix:")
    print(camera_matrix)

    print("\nDistortion coefficients:")
    print(dist_coeffs)

    print(f"\nCalibration saved to: {output_path}")


if __name__ == "__main__":
    main()
