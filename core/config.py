
"""Load object configuration and resolve project file paths."""

from pathlib import Path

import numpy as np
import yaml


# Locate the root directory of the coursework repository
ROOT = Path(__file__).resolve().parents[1]


def resolve(path):
    """Return the absolute path of a project file."""

    file_path = Path(path)

    # Keep the path if it is already absolute
    if file_path.is_absolute():
        return str(file_path)

    # Otherwise, build the path from the repository root
    return str(ROOT / file_path)


def load_config(path="config/objects.yaml"):
    """Load the settings stored in the YAML configuration file."""

    config_path = resolve(path)

    with open(config_path, encoding="utf-8") as config_file:
        configuration = yaml.safe_load(config_file)

    return configuration


def keypoint_objects(cfg, n_keypoints=6):
    """Load and validate the 3D keypoints of tagless objects."""

    objects = {}

    object_settings = cfg.get("keypoint_objects")

    if object_settings is None:
        return objects

    # Process each tagless object
    for name, specification in object_settings.items():

        points = specification.get("keypoints_3d")

        # Check whether keypoints have been provided
        if not points:
            print(f"Skipping {name}: no keypoints provided")
            continue

        valid_points = True

        # Check that every keypoint contains X, Y and Z
        for point in points:

            if point is None:
                valid_points = False
                break

            if len(point) != 3:
                valid_points = False
                break

            if any(value is None for value in point):
                valid_points = False
                break

        if not valid_points:
            print(f"Skipping {name}: incomplete 3D keypoints")
            continue

        # Check the expected number of keypoints
        if len(points) != n_keypoints:
            raise ValueError(
                f"{name} needs exactly {n_keypoints} keypoints"
            )

        # Convert the coordinates into a NumPy array
        objects[name] = {
            "frame": specification["frame"],
            "pts": np.array(points, dtype=np.float32)
        }

    return objects
