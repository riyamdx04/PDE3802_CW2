import cv2
from core.aruco import detect_markers, estimate_pose, rvec_quaternion
from core.calibration_io import load_calibration

# Path to the camera calibration file
calFile = "calibration/camera_calibration.npz"

# Physical width of the ArUco marker in metres (36 mm)
MarkerLength = 0.036

# ArUco marker IDs and their corresponding objects
names = {
    0: "earphone_container",
    2: "book"
}
#function to run the marker detction safely 
def liveCam():
    K, dist, calib_size = load_calibration(calFile)
    cap = cv2.VideoCapture(0)
    while cap.isOpened():
        ok,frame = cap.read()
        if not ok:
            break
        h, w = frame.shape[:2]
        if(w,h) != calib_size:
            print(f"the resoltuiton is not same as calibrated size")
            break
        corners, ids, = detect_markers(frame)
        if ids is not None:
            cv2.aruco.drawDetectedMarkers(frame,corners,ids)
            for c, marker_id in zip(corners, ids.flatten()):
                if marker_id not in names:
                    continue
                pose = estimate_pose(c,K, dist, MarkerLength)
                if pose is None:
                    continue
                rvec, tvec = pose
                cv2.drawFrameAxes(frame, K, dist, rvec, tvec, MarkerLength/2)
                x, y , z = tvec.ravel()
                cv2.putText(frame,
                            f"{names[marker_id]}: {x:.3f} {y:.3f} {z:.3f} m",
                            (10,30 +25 * int(marker_id)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0,200,0),2)
        cv2.imshow("ArUco - press q", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()

#safe looping 
if __name__ == "__main__":
    liveCam()