**This document serves as a log for the decisions made, results obtained and issues found.

# Decision log

| Object chosen + measurement | Tagged/Tagless | Reason why it is chosen |
| --------------------------- | -------------- | ----------------------- |
| Cylindrical bottle          | Tagged         |                         |
| Plastic box (cuboid)        | Tagged         |                         |
| Mug                         | Tagless        |                         |
| Notebook                    | Tagless        |                         |
|                             | Tagless        |                         |

# Challenge(issues found) log

| Issue found                                                                                                                                                             | Reason                                                                                             | Suggested fix                                                                                                                                                 |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Cannot run the calibration and aruco marker detection scripts directly(local PC webcam)                                                                                 | The initial scripts makes use of a loop that accesses camera directly which would                  | * Separate the main function where the logic is found from the loop* Use If “__name__” == ”__main__” to allow ROS to reuse, then put the loop |
| Calibration results not eligible for use due to poor rms scoreOn first run - rms = 8.184 pixelsSecond run= 3.402 pixelspixels target value= 0.5 pixels(local PC webcam) | Not confirmed yet.<br />//Possible cause- checkerboard is printed on a thin or less rigid material | more frames need to be taken with different orientation and a maximum tilt angle of 45 degrees. after recalibration with 18 frames, rms is reduced to 1.94px |
|                                                                                                                                                                         |                                                                                                    |                                                                                                                                                               |
| in pose estimation - z underestimates and the error grows as distance grows and this trend is seen with both tags                                                       | suspected cause could be due to wrong calibration and webcam autofocus                             | recalibration is needed and retesting is needed                                                                                                               |

# results screenshots log

1. Calibration results

# Measurement (result) log

**BASELINE CALIBRATION EXPERIMENT**

Testing the tag facing the webcam using a tape measure to determine the real distance of tag from webcam

| Tag ID | Real dist from cam (cm) | z (cm) | Error(cm) | Error(%) |
| ------ | ----------------------- | ------ | --------- | -------- |
| 0      | 20                      | 19.5   | -0.5      | 2.5      |
| 0      | 30                      | 28.0   | -0.2      | 6.7      |
| 0      | 50                      | 44.7   | -5.3      | 10.6     |
| 2      | 20                      | 19.2   | -0.8      | 4.00     |
| 2      | 30                      | 28.9   | -1.1      | 3.67     |
| 2      | 50                      | 44.2   | -5.8      | 11.6     |

observations made:

- the error grows with distance: 3% at 20cm and 11% at 50cm
- both tags behave the same way - the same display can be seen from both tags
- possible focal length error can be noted and the cause of this could be with the distortiion coefficients

**NEW CALIBRATION EXPERIMENT**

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

| Object name | Condition(dim/far/near) | Detected well (Y/N) | Can you tell object apart easily (Y/N) |
| ----------- | ----------------------- | ------------------- | -------------------------------------- |
|             |                         |                     |                                        |
|             |                         |                     |                                        |
|             |                         |                     |                                        |
|             |                         |                     |                                        |

# Likely questions to be answered

**need to show progress to lecturer first
