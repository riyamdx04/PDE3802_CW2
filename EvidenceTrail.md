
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
| Calibration results not eligible for use due to poor rms scoreOn first run - rms = 8.184 pixelsSecond run= 3.402 pixelspixels target value= 0.5 pixels(local PC webcam) | Not confirmed yet.<br />//Possible cause- checkerboard is printed on a thin or less rigid material |                                                                                                                                                               |
|                                                                                                                                                                         |                                                                                                    |                                                                                                                                                               |

# results screenshots log

1. Calibration results

![]()![1795697876473](image/EvidenceTrail/1795697876473.png)

# Measurement (result) log

Testing

| Object name | Condition(dim/far/near) | Detected well (Y/N) | Can you tell object apart easily (Y/N) |
| ----------- | ----------------------- | ------------------- | -------------------------------------- |
|             |                         |                     |                                        |
|             |                         |                     |                                        |
|             |                         |                     |                                        |
|             |                         |                     |                                        |

# Likely questions to be answered

**need to show progress to lecturer first
