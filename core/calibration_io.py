import numpy as np

def load_calibration(path):
    with np.load(path) as cal:
        camera_matrix = cal["camera_matrix"]
        dist_coeffs = cal["dist_coeffs"]
        image_size = tuple(int(value) for value in cal["image_size"])

    return camera_matrix, dist_coeffs, image_size
