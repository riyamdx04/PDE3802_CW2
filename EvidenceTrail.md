**This document serves as a log for the decisions made, results obtained and issues found.

# Decision log for objects

| Object chosen + measurement | Dimensions (cm)        | Tagged/Tagless | Reason why it is chosen                                                            |
| --------------------------- | ---------------------- | -------------- | ---------------------------------------------------------------------------------- |
| Book                        | 16.6 x 10.9 x 1.5      | Tagged         | Flat, rigid surface that will fit the 6.5cm tag and the tag can be centered        |
| Paper box (cuboid)          | 10.9 x 9.4 x 5.3       | Tagged         | Flat, rigid surface that will fit the 6.5cm tag                                    |
| Mug                         | 7.3 diam x 9 height    | Tagless        | The handle widens the bounding box, so a specific orientation is needed every time |
| Cylindrical plastic bottle  | 6.7 diam x 24.7 Height | Tagless        | The width is too narrow to fit the 6.5cm tag                                       |
| Calculator [Casio]          | 15.3 x 7.3             | Tagless        | Contains distinct keypoints that will facilitate pose estimation                   |

# Decision log for the overall system architecture

| Decision                       | Choice                                                                                                                                                      | Reason and rejected alternatives                                                                                                |
| ------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| Team workflow                  | Separate branches for each member, pull request into main, mirror backup where necessary                                                                    | protect each member's commits.                                                                                                  |
| ArUco dictionary and tag size | DICT_4X4_50, maker size of 0.036m                                                                                                                           | fewer bits gives more stable results                                                                                            |
| Calibration                    | chessboard of 9x6 inner corners with 2.6cm small squares, calibrate camera using frame size of 640x480 with minimum 20 frames saved to create the .npz file | it is a standard method recommended from labsheets from earlier stages of project                                               |
| Rotation format                | Rodrigues vector is converted to quarternion by passing through normalisation with the w component                                                          | this is used for ROS system and also avoid the gimbal lock.                                                                     |
| Pose from a marker             | solvePnP with IPPE_SQUARE                                                                                                                                   | it is designed for the planar square markers                                                                                    |
| Tagless Pose                   | SolvePnP using measured keypoints                                                                                                                           | gives full 6DoF pose from one camera without tags                                                                               |
| Tageless detector              | Custom YOLO11n-pose model with 6 keypoints per object, imgsz = 416 and model is exported into NCNN                                                          | the export is needed as the raspberry pi can run small models and the keypoints are mapped to the 2D points needed for SolvePnP |

# Dataset and training log

| Task                                     | How it was done                                                                                                                                                                                                                                                                            |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Object and classes                       | Bottle, calculator, mug (3 classes with 100 pictures each and 15 mixed pictures of them in one frame)                                                                                                                                                                                      |
| Conditions applied when capturing images | - Dim and normal lighting- variation of distance from camera (30cm, 50cm, 80cm)<br />- orientation tilts variation with a maximum of 20°<br />- partial occlusion of keypoints<br />- rotation of object<br />- object mounted or handheld                                               |
| Labelling                                | using roboflow, the skeletons with 6 keypoints per class are designed from the measured ones found in the tables from lab week11 (document:  PDE3802_Week11_Lab1_Keypoints_to_Pose)                                                                                                       |
| Preprocessing                            | a split of 70/20/10 is used with criteria found in lab week11 (document: lab week11:  PDE3802_Week11_Lab1_Keypoints_to_Pose) such as:<br />- auto-orient<br />- augmentations for extra variations                                                                                      |
| Training                                 | before beginning with training the dataset is checked for any possible empty files.<br /><br />Google Colab with runtime CPU T4 is used with model YOLO11n-pose and hyperparameters:<br />- epochs = 150 <br />- imgsz = 416<br />- batch = 16<br />- fliplr = 0.0<br />- patience = 30 |
| Export                                   | NCNN model is used for Pi                                                                                                                                                                                                                                                                  |

Result obtained after training:

![1797492098006](image/EvidenceTrail/1797492098006.png)

# Challenge(issues found) log

| Issue found                                                                                                                                                                    | Reason                                                                            | Suggested fix/outcome                                                                                                                                               |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Cannot run the calibration and aruco marker detection scripts directly(local PC webcam)                                                                                        | The initial scripts makes use of a loop that accesses camera directly which would |  Separate the main function where the logic is found from the loop<br /> Use If “__name__” == ”__main__” to allow ROS to reuse, then put the loop |
| Calibration results not eligible for use due to poor rms score<br />On first run - rms = 8.184 pixelsSecond run= 3.402 pixels<br /> target value= 0.5 pixels(local PC webcam) | <br />Possible cause: checkerboard is printed on a thin or less rigid material   | The Pi camera should be used instead and there should be a greater range of views to minimise the per view errors and RMS.                                          |
| in pose estimation - z underestimates and the error grows as distance grows and this trend is seen with both tags                                                              | suspected cause could be due to wrong calibration and webcam autofocus            | recalibration is needed and retesting is needed                                                                                                                     |
| in model training - the roboflow API key is inside the training Colab notebook                                                                                                 | key was found in the code initally for obtaining the dataset.                     | the key has been removed from the file before commit.                                                                                                               |
| Mug was detected by Pi Camera but no frame was appearing on RViz                                                                                                               | pose was rejected dut to one wrong keypoint (k1) found in the objects.yaml        | the x value was been set to +0.0645 and the program was restarted which then worked                                                                                 |
| Mug live test showed 9.7 px error; bottle 4.1 px                                                                                                                               | probable cause: poor calibration<br />weak camera setup                           | Expect lower error with another Pi calibration and a steadier setup                                                                                                 |
| Pi: --show crashed with a Qt display error                                                                                                                                     | No display inside the container                                                   | Run scripts.run_pose without --no-model                                                                                                                             |
| Disappearing TF frames                                                                                                                                                         | the default and suggseted timeout set were too short for the TF display          | the frame timeout has been increased until the frames were consistent                                                                                               |

# results screenshots log

# Measurement (result) log

**BASELINE CALIBRATION EXPERIMENT**

Testing the tag facing the webcam using a tape measure to determine the real distance of tag from webcam

| Tag ID | Real dist from cam (cm) | z (cm) | Error(cm) | Error(%) |
| ------ | ----------------------- | ------ | --------- | -------- |
| 0      | 20                      | 19.5   | -0.5      | 2.5      |
| 0      | 30                      | 28.0   | -2.0      | 6.7      |
| 0      | 50                      | 44.7   | -5.3      | 10.6     |
| 2      | 20                      | 19.2   | -0.8      | 4.00     |
| 2      | 30                      | 28.9   | -1.1      | 3.67     |
| 2      | 50                      | 44.2   | -5.8      | 11.6     |

observations made:

- the error grows with distance: 3% at 20cm and 11% at 50cm
- both tags behave the same way - the same display can be seen from both tags
- possible focal length error can be noted and the cause of this could be with the distortiion coefficients

**NEW CALIBRATION EXPERIMENT (Webcam)**

| Tag ID | Real dist from cam (cm) | z (cm) | Error(cm) | Error(%) |
| ------ | ----------------------- | ------ | --------- | -------- |
| 0      | 20                      | 20.4   | +0.4      | 2        |
| 0      | 30                      | 29.6   | -0.4      | 2        |
| 0      | 50                      | 47.7   | -2.3      | 4.6      |
| 2      | 20                      | 19.6   | -0.4      | 2        |
| 2      | 30                      | 30.4   | +0.4      | 2        |
| 2      | 50                      | 47.1   | -2.9      | 5.8      |

observations made:

- per view error fits overalll rms value
- calibration errors remain at long distances as seen in the table above the percentage error is highest for both tags at a distance of 50cm

**OVERALL PI CAMERA EXPERIMENT**

| **Result**                           | **Details**                                                                                                                                             |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Experiment 3: Pi camera calibration        | 20 views, 640x480; RMS 0.392px on last calibration made                                                                                                       |
| Pi ArUco tracking                          | Both tags tracked at about 0.50 m and 0.54 m, about 7.7 fps (ArUco only)                                                                                     |
| Pi keypoints                               | Tagged box and the bottle detected with YOLO enabled; mug detected, TF frame fixed after the config                                                          |
| PC webcam keypoint test (live_kp_test.py) | Bottle z about 0.50 m, error 4.1 px (green, under 5 px); a pinhole check from dot spacing agreed with about 0.5 m. Mug: all 6 keypoints found, 9.7 px (red) |

RViz TF Frames for all five objects:

![All objects in frame on RViz](results/rvizFrames.jpeg)
