# PDE3802 Coursework 2

This project contains a camera-calibration script, a standalone ArUco pose demo,
and a separate ROS 2 dashboard.

## Project layout

- `core/calibration.py` - captures chessboard views and writes the camera
  calibration to `calibration/camera_calibration.npz`.
- `core/calibration_io.py` - loads the saved camera matrix, distortion
  coefficients, and calibrated image size.
- `core/aruco.py` - detects ArUco markers and estimates their poses.
- `scripts/aruco_demo.py` - opens a camera and displays detected marker axes.
- `ui/object_ui.py` - ROS 2 dashboard for a camera image topic and TF object
  transforms.
- `calibration/camera_calibration.npz` - the current calibration data.

## Install Python dependencies

For the calibration and standalone ArUco demo, install the Python packages:

```bash
python -m pip install -r requirements.txt
```

The ArUco API used here requires OpenCV's contrib modules. On Raspberry Pi,
prefer packages compatible with the system Python and ROS installation; avoid
mixing pip-installed OpenCV/NumPy with ROS packages if it causes dependency or
ABI conflicts.

## Calibrate the camera

Run commands from the repository root:

```bash
python -m core.calibration
```

Use a 10-by-7 chessboard (9-by-6 inner corners) with 25 mm squares, matching
`SQUARE_SIZE` in `core/calibration.py`. Press **Space** to save each valid,
varied view, then **Q** to finish. At least 12 views are required. The script
writes `calibration/camera_calibration.npz`; recalibrate if the camera,
resolution, or lens setup changes.

## Run the ArUco demo

Open `scripts/aruco_demo.py` in the editor, but run the complete module from a
terminal at the repository root:

```bash
python -m scripts.aruco_demo
```

This is the main standalone camera demo. It opens camera index `0`, loads the
calibration file, detects markers from `DICT_4X4_50`, and draws pose axes for
marker IDs `0` and `2`. The marker side length is currently set to 65 mm in
`scripts/aruco_demo.py`; change it to match the printed markers. The live
camera resolution must match the saved calibration size. Press **Q** to quit.

Avoid running only selected lines with VS Code Code Runner: it creates a
temporary script, which can cause import and path problems. Running the module
command above uses the project root and executes the full demo.

## Run the ROS 2 dashboard

`ui/object_ui.py` is a separate ROS 2 node. It subscribes to
`/camera/image_raw` and listens for TF frames including `camera_frame`,
`mug_frame`, and `bottle_frame`. It does not start the camera or publish those
transforms itself. A camera publisher and detector/TF publisher must already be
running, with matching topic and frame names.

On a Linux machine with ROS 2 installed and sourced, run:

```bash
source /opt/ros/<ros-distro>/setup.bash
python3 ui/object_ui.py
```

Replace `<ros-distro>` with the installed distribution (for example, `humble`
or `jazzy`). ROS dependencies such as `rclpy`, `cv_bridge`, `sensor_msgs`, and
`tf2_ros`, plus Tkinter, must be installed for that ROS/Python environment.
They are not installed by `requirements.txt`. Native Windows Python without a
ROS 2 installation cannot run this dashboard.
