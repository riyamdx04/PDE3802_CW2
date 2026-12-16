# PDE3802 Coursework 2 - 3D Object Pose Estimation

## Team Members (Group no: 2)

- Deveshi Dowlol
- Namrata Nunkoo

## Folder structure

```
.                                                it commit -a")
│   .gitignoremra\Desktop\PDE3802CW2\PDE3802_CW2> 
│   EvidenceTrail.md
│   PDE3802_CW2_DEMO.mp4
│   PDE3802_CW2_Slides.pptx
│   README.md
│   requirements.txt
│   training.ipynb
│   
├───AruCo_Tags
│       aruco_id0.jpg
│       aruco_id2.jpg
│     
├───calibration
│       camera_calibration.npz
│       camera_calibration_usb.npz
│     
├───config
│       objects.yaml
│     
├───core
│   │   aruco.py
│   │   calibration.py
│   │   calibration_io.py
│   │   camera.py
│   │   color_detect.py
│   │   config.py
│   │   keypoint_detector.py
│   │   pipeline.py
│   │   pose_utils.py
│   │   position.py
│   │   ros_output.py
│   │   __init__.py
│   │   
│   └───__pycache__
│           aruco.cpython-314.pyc
│           calibration_io.cpython-314.pyc
│         
├───docs
│       Assessment_2_Description.pdf
│     
├───image
│   └───EvidenceTrail
├───models
│   │   best.pt
│   │   
│   └───best_ncnn_model
│           metadata.yaml
│           model.ncnn.bin
│           model.ncnn.param
│         
├───observations
├───results
│       rvizFrames.jpeg
│     
├───rviz
│       object_poses.rviz
│     
├───scripts
│       aruco_demo.py
│       calibrate_pi.py
│       run_pose.py
│       test_keypoints.py
│       __init__.py
│     
├───tests
│       test_core.py
│       __init__.py
│     
└───ui
        object_ui.py
```

## Project Overview

This project implements a real-time object detection and
3D pose estimation system on a Raspberry Pi.

The system detects five physical objects using two methods:
ArUco marker detection and YOLO keypoint detection.

The estimated positions and orientations are published
through ROS 2 and visualised using RViz and a custom
Python dashboard.

## Objects Detected

| Object             | Detection Method | ArUco ID | TF Frame           |
| ------------------ | ---------------- | -------- | ------------------ |
| Earphone container | ArUco            | 0        | earphone_container |
| Book               | ArUco            | 2        | book               |
| Mug                | YOLO Pose        | N/A      | mug_frame          |
| Bottle             | YOLO Pose        | N/A      | bottle_frame       |
| Calculator         | YOLO Pose        | N/A      | calculator_frame   |

All object poses are expressed relative to camera_frame.

## Technologies Used

- Python
- OpenCV
- NumPy
- SciPy
- PyYAML
- YOLO11n-pose
- NCNN
- ROS 2 Jazzy
- TF2
- RViz2
- Tkinter
- Pillow
- Docker
- Raspberry Pi
- USB webcam
- Git and GitHub

## System Architecture

1. The USB camera captures an image.
2. ArUco detects the two tagged objects.
3. YOLO detects the three tagless objects and their keypoints.
4. Perspective-n-Point (PnP) estimates the 3D poses.
5. Rotation vectors are converted into quaternions.
6. Pose smoothing reduces frame-to-frame fluctuations.
7. ROS 2 publishes the object transforms and annotated image.
8. RViz visualises the 3D coordinate frames.
9. The dashboard displays the camera image and object positions.

## Project Structure

| File or Folder            | Purpose                                               |
| ------------------------- | ----------------------------------------------------- |
| config/objects.yaml       | Object names, dimensions, thresholds and 3D keypoints |
| core/aruco.py             | ArUco detection and pose estimation                   |
| core/camera.py            | Reusable camera interface                             |
| core/calibration.py       | Manual webcam calibration                             |
| core/calibration_io.py    | Loads camera calibration parameters                   |
| core/config.py            | Reads and processes configuration settings            |
| core/keypoint_detector.py | YOLO keypoint detection                               |
| core/pose_utils.py        | Pose estimation and smoothing                         |
| core/pipeline.py          | Integrates ArUco and YOLO processing                  |
| core/ros_output.py        | Publishes ROS 2 transforms and images                 |
| scripts/calibrate_pi.py   | Camera calibration on Raspberry Pi                    |
| scripts/run_pose.py       | Main live detection program                           |
| scripts/aruco_demo.py     | Standalone ArUco testing script                       |
| scripts/test_keypoints.py | Pose estimation testing using an image                |
| ui/object_ui.py           | Live object pose dashboard                            |
| rviz/object_poses.rviz    | Saved RViz visualisation configuration                |
| models/best.pt            | Trained PyTorch pose model                            |
| models/best_ncnn_model/   | Exported NCNN model for Raspberry Pi                  |
| calibration/              | Camera calibration parameters                         |
| tests/test_core.py        | Automated unit tests                                  |
| requirements.txt          | Python dependencies                                   |
| EvidenceTrail.md          | Development decisions and testing evidence            |

The __init__.py files identify directories as Python
packages and support consistent imports.

## Hardware Requirements

- Raspberry Pi
- USB webcam
- Monitor, keyboard and mouse
- Cooling fan
- Printed chessboard
- Two printed ArUco markers
- Five selected physical objects

## Software Environment

The project was deployed using Docker on Raspberry Pi OS.

The Docker environment uses Ubuntu 24.04 and ROS 2 Jazzy.

The following image was used for the prepared demonstration
environment:

```
pde3802/cw2-ready:v1
```

This is a locally prepared image based on the university's
ROS 2 vision environment.

The existing demonstration containers are:

| Container                 | Purpose               |
| ------------------------- | --------------------- |
| cw2_deveshi_detection_gui | Live object detection |
| cw2_deveshi_rviz          | RViz visualisation    |
| cw2_deveshi_visualisation | UI dashboard          |

All containers access the same project directory mounted
at /workspace.

Only the detection container accesses the physical camera.

The containers communicate using ROS 2.

## Installation

Clone the repository:

```bash
git clone https://github.com/riyamdx04/PDE3802_CW2.git
cd PDE3802_CW2
```

During development, individual branches were used
before integration into the main branch.

Python dependencies are listed in requirements.txt.

For laptop-based computer vision testing, install them
in an appropriate Python virtual environment:

```bash
python -m pip install -r requirements.txt
```

For Raspberry Pi deployment, use the prepared ROS 2 vision
Docker environment with compatible versions of Python,
OpenCV, NumPy, Ultralytics and NCNN.

The UI also requires Tkinter and Pillow.

ROS 2 packages are provided by the ROS Docker environment.
They are not installed through requirements.txt.

The prepared Docker image and containers must already exist
on the Raspberry Pi for the startup commands below.

## Camera Calibration

Camera calibration is required to estimate real-world
object positions using image coordinates.

The chessboard specifications are:

- Inner corners: 9 x 6
- Square width: 26 mm
- Image resolution: 640 x 480

The ArUco marker specifications are:

- Dictionary: DICT_4X4_50
- Marker width: 36 mm
- Marker IDs: 0 and 2

The chessboard square size and ArUco marker size differ.

To calibrate the USB camera, stop any running detection
program and run the following inside the Docker environment:

```bash
python3 -m scripts.calibrate_pi \
  --source opencv \
  --cols 9 \
  --rows 6 \
  --square 0.026 \
  --frames 25 \
  --size 640x480 \
  --timeout 600 \
  --images-dir calibration/images_usb_run1 \
  --out calibration/camera_calibration_usb.npz
```

The saved calibration file contains the camera matrix,
distortion coefficients and image resolution.

The completed USB calibration run used 25 views and
produced an RMS reprojection error of 2.073 pixels.

This calibration was used for the demonstration.
Further calibration and physical measurements would be
needed to improve and verify absolute pose accuracy.

## Running the Project on Raspberry Pi

### 1. Initial checks

Run outside Docker:

```bash
cd ~/Desktop/PDE3802_CW2_Deveshi
docker ps -a
v4l2-ctl --list-devices
vcgencmd measure_temp
```

### 2. Configure ROS 2

Run the following inside every container before
launching a ROS 2 program:

```bash
source /opt/ros/jazzy/setup.bash
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
export FASTDDS_BUILTIN_TRANSPORTS=UDPv4
export ROS_DOMAIN_ID=0
```

These settings allow the containers to communicate
using the same ROS 2 domain and transport configuration.

### 3. Terminal 1 - Object Detection

Outside Docker:

```bash
docker start -ai cw2_deveshi_detection_gui
```

Inside Docker, configure ROS 2 using the commands above.

Then run:

```bash
python3 -m scripts.run_pose \
  --source opencv \
  --calibration calibration/camera_calibration_usb.npz \
  --ros
```

This starts the integrated detection and pose estimation
system for all five objects.

### 4. Terminal 2 - RViz

Open a separate terminal.

Outside Docker:

```bash
docker start -ai cw2_deveshi_rviz
```

Inside Docker, configure ROS 2 and run:

```bash
rviz2 -d /workspace/rviz/object_poses.rviz
```

RViz displays the position and orientation of the detected
objects relative to camera_frame.

### 5. Terminal 3 - UI Dashboard

Open another terminal.

Outside Docker:

```bash
docker start -ai cw2_deveshi_visualisation
```

Inside Docker, configure ROS 2 and run:

```bash
python3 -m ui.object_ui \
  --ros-args -p image_topic:=/debug/image
```

The dashboard displays:

- Live annotated camera image
- Object names
- Detection status
- X, Y and Z coordinates
- Distance from the camera
- Number of visible objects

The dashboard converts the published image using NumPy
instead of CV Bridge.

The detection program must remain running while RViz
and the dashboard are being used.

If a container is already running, enter it using:

```bash
docker exec -it CONTAINER_NAME bash
```

Replace CONTAINER_NAME with the appropriate container name.

## Alternative Detection Modes

ArUco-only detection:

```bash
python3 -m scripts.run_pose \
  --source opencv \
  --calibration calibration/camera_calibration_usb.npz \
  --ros \
  --no-model
```

Detection with an OpenCV preview window:

```bash
python3 -m scripts.run_pose \
  --source opencv \
  --calibration calibration/camera_calibration_usb.npz \
  --ros \
  --show
```

## ROS 2 Topics and Transforms

| Topic             | Purpose                                     |
| ----------------- | ------------------------------------------- |
| /tf               | Publishes object positions and orientations |
| /debug/image      | Publishes the annotated camera image        |
| /rosout           | Publishes ROS 2 logging information         |
| /parameter_events | Publishes parameter-related events          |

The transforms contain:

- Parent coordinate frame
- Child object frame
- Translation in metres
- Rotation as a quaternion
- Timestamp

To verify ROS 2 communication:

```bash
ros2 node list
ros2 topic list
ros2 topic echo /tf --once
```

To inspect an individual object transform:

```bash
ros2 run tf2_ros tf2_echo camera_frame book
```

## Automated Testing

Run the following command from the repository root:

```bash
python3 -m unittest tests.test_core -v
```

The automated tests cover:

- ArUco detection and pose estimation
- Camera calibration
- Quaternion conversion
- 3D pose estimation using keypoints
- Rejection of invalid keypoints
- Pose smoothing
- Object configuration validation

All eight automated tests passed during testing on
both the laptop and Raspberry Pi.

Synthetic unit tests validate the software logic but
do not establish physical measurement accuracy.

Additional physical testing and development evidence
are recorded in EvidenceTrail.md.

## Troubleshooting

| Problem                         | Solution                                                       |
| ------------------------------- | -------------------------------------------------------------- |
| Camera not detected             | Check the USB connection using lsusb and v4l2-ctl              |
| Camera fails after reconnection | Verify the host camera device and Docker device mapping        |
| ROS commands unavailable        | Source the ROS 2 Jazzy environment inside Docker               |
| ROS topics not received         | Check ROS_DOMAIN_ID and DDS transport settings                 |
| RViz displays no frames         | Start detection and check that the fixed frame is camera_frame |
| Dashboard displays no image     | Verify that /debug/image is being published                    |
| Incorrect distances             | Check camera calibration, resolution and object dimensions     |
| Unstable pose estimates         | Check lighting, keypoint accuracy and calibration quality      |
| Raspberry Pi overheats          | Use cooling and avoid unnecessary display windows              |

## Limitations and Future Improvements

- Object detection depends on adequate lighting and visibility.
- Occluded keypoints may prevent reliable pose estimation.
- Pose accuracy depends on camera calibration and measured
  object geometry.
- Raspberry Pi performance is limited by its available
  processing resources.
- Further calibration and measurements could improve
  absolute position accuracy.
- Additional training data could improve detection
  under different conditions.

## Team Contributions

| Area                                   | Namrata                                                                                                   | Deveshi                                                                                                         |
| -------------------------------------- | --------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| Research and Development               | Conducted background research on object detection, keypoint detection and computer vision techniques.     | Implemented the 3D pose estimation workflow using PnP, rotation vectors, quaternions and pose smoothing.        |
| Dataset and Object Configuration       | Captured images of the tagless objects and annotated their keypoints to prepare the training dataset.     | Configured object dimensions, measured 3D keypoint coordinates and defined individual object coordinate frames. |
| Model Development and Integration      | Trained the YOLO pose model for the three tagless objects.                                                | Integrated the trained model into the object detection pipeline and prepared it for Raspberry Pi deployment.    |
| ArUco Detection and System Integration | Developed the initial ArUco marker detection system and performed initial camera calibration and testing. | Combined ArUco and YOLO detection into a unified real-time 3D pose estimation system.                           |
| Testing and Visualisation              | Tested the initial detection system and evaluated camera calibration and marker detection results.        | Implemented automated unit tests, ROS 2 transform publishing, RViz visualisation and the live UI dashboard.     |
| Version Control                        | Maintained the Riya development branch through meaningful Git commits.                                    | Maintained the Deveshi development branch through meaningful Git commits.                                       |

Both team members contributed to the development of
the final project through complementary responsibilities,
individual development branches and GitHub version control.

The contribution table records the contributions identified
from development and testing. Both members should confirm
the final division of work, including dataset preparation,
annotation and model training.

## Conclusion

The project integrates marker-based and tagless object
detection with camera calibration, 3D pose estimation,
ROS 2 communication and live visualisation on Raspberry Pi.

The modular structure allows individual components to be
tested, maintained and improved independently.

## References

Medium (September 2024) What is SolvePnP and how does
it work. Available at:
https://medium.com/@abdulhaq.ah/what-is-solvepnp-and-how-does-it-work-d9ac70823724
(Accessed: 26 November 2026).

Kevin Wood. (September 2023) OpenCV Python Camera Calibration (Intrinsic, Extrinsic,
Distortion). Available at: https://www.youtube.com/watch?v=H5qbRTikxI4&t=5s
(Accessed: 15 November 2026).

OpenCV (December 2025) Pose computation overview Available at:
https://docs.opencv.org/4.13.0/d5/d1f/calib3d_solvePnP.html (Accessed: 15
November 2026).

OpenCV (June 2023) ArUco marker detection Available at: https://docs.opencv.org/3.4.20/d9/d6a/group__aruco.html (Accessed: 20
November 2026).

Medium(September 2025) ArUco marker detection Available at:
https://medium.com/@dmdinithipurna/understanding-quaternions-67cf263c276f
(Accessed: 25 November 2026).

Medium(September 2025) Quaternion Rotation in 3D: A Solution to Gimbal Lock. Available at:
https://medium.com/@ratwolf/quaternion-3d-rotation-32a3de61a373(Accessed: 25
November 2026).

Ultralytics (2024). YOLO11 documentation (pose estimation, NCNN export). Available at:
https://docs.ultralytics.com

Open Robotics (n.d.) ROS 2 Jazzy documentation. Available at: https://docs.ros.org/en/jazzy/
(Accessed: 16 December 2026

Roboflow(n.d.) Roboflow documentation. Available at: https://docs.roboflow.com/ (Accessed: 16 December
2026)

Middlesex University (2026) PDE3802 Week 9: Raspberry Pi and Docker. Unpublished teaching material.-

MiddlesexUniversity (2026) PDE3802 Week 11: Keypoints to pose. Unpublished teaching material.
