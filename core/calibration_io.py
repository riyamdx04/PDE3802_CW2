import numpy as np

def load_calibration(path):
    cal = np.load("camera_calibration.npz")
    print(cal.files)  # should include camera_matrix, dist_coeffs, image_size
    print("K shape:", cal["camera_matrix"].shape)  # (3, 3)
    print("Distortion shape:", cal["dist_coeffs"].shape)
    print("Calibrated image size:", cal["image_size"])
