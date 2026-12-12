import cv2
import numpy as np
import math

#for coursework, 2 tagged objetcs are needed
#using a predefined dataset
dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
parameters = cv2.aruco.DetectorParameters()
detector = cv2.aruco.ArucoDetector(dictionary, parameters)

def detect_markers(frame):
    corners, ids, rejected = detector.detectMarkers(frame)
    return corners, ids

def estimate_pose(markerCorners,cameraMatrix, dist_coeffs,markerLen):
    """REturn (rvec, tvec) of one marker in the camera frame"""
    h = markerLen/2.0

    #adjusting corners
    objPts = np.array([[-h, h, 0], [h,h,0],[h,-h,0],[-h,-h,0]], dtype=np.float32)
    imgPts = markerCorners.reshape(4,2).astype(np.float32)
    ok, rvec, tvec = cv2.solvePnP(objPts,imgPts, cameraMatrix, dist_coeffs, flags= cv2.SOLVEPNP_IPPE_SQUARE)
    if not ok:
        return None
    return rvec, tvec

#function to convert rodrigues vector to a quaternion vector (4 component vector) for processing on ROS TF
def rvec_quaternion(rvec):
    #the rodrigues vector containing 3 numbers is read in R
    # the values for rvec are then expanded into a 3x3 matrix along with the sum of diagonals, making R the trace
    R,  _ = cv2.Rodrigues(rvec)

    #the 4th component of quaternion vector is w and stored as t
    t= R[0,0] + R[1,1] + R[2,2]

    #setting up the matrix to quaternion
    #Note: the quaternion is stored in terms of half of the rotation angle but R is the full angle
    if t > 0:
        s= 2 * math.sqrt( t + 1)
        return((R[2,1] - R[1,2])/s, 
               (R[0,2] - R[2,0])/s,
               (R[1,0] - R[0,1])/s, 0.25 * s)

    if (R[0,0] > R[1,1]) and (R[0,0] > R[2,2]):
        s= 2 * math.sqrt(1 + R[0,0] - R[1,1] - R[2,2])
        return(0.25 * s, (R[0,1] + R[1,0])/s, 
               (R[0,2] + R[2,0])/s,
               (R[2,1] - R[1,2])/s)
    
    if R[1,1] > R[2,2]:
        s =2 * math.sqrt(1 + R[1,1] -R[0,0] - R[2,2])
        return ((R[0,1]+ R[1,0])/s,
                0.25 * s,
                (R[1,2]+R[2,1])/s, 
                (R[0,2] - R[2,0])/s) 
    
    s=  2 * math.sqrt(1 +R[2,2] - R[0,0] - R[1,1])
    return ((R[0,2]+ R[2,0])/s, 
            (R[1,2] + R[2,1])/s, 
            0.25 *5, 
            (R[1,0] - R[0,1])/s)