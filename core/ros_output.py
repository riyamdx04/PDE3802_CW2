"""Publish object transforms and annotated images to ROS 2."""

import numpy as np
import rclpy

from geometry_msgs.msg import TransformStamped
from sensor_msgs.msg import Image
from tf2_ros import TransformBroadcaster


class RosOutput:

    def __init__(self, parent_frame, image_topic="/debug/image"):

        # Initialise ROS 2
        rclpy.init()

        # Store the camera reference frame
        self.parent_frame = parent_frame

        # Create the ROS 2 node
        self.node = rclpy.create_node(
            "object_pose_publisher"
        )

        # Create the TF transform broadcaster
        self.broadcaster = TransformBroadcaster(
            self.node
        )

        # Create the annotated image publisher
        self.image_pub = self.node.create_publisher(
            Image,
            image_topic,
            1
        )

        print("ROS 2 node started")
        print("Parent frame:", self.parent_frame)
        print("Image topic:", image_topic)

    def publish(self, poses, frame_bgr=None):
        """Publish object poses and the annotated camera image."""

        # Retrieve the current ROS timestamp
        timestamp = self.node.get_clock().now().to_msg()

        # Store all valid object transforms
        transforms = []

        # Process each detected object's pose
        for frame_name, pose in poses.items():

            # Retrieve position and orientation
            position, quaternion = pose

            position = np.asarray(
                position,
                dtype=float
            ).reshape(-1)

            quaternion = np.asarray(
                quaternion,
                dtype=float
            ).reshape(-1)

            # Check the position dimensions
            if position.shape != (3,):
                continue

            # Check the quaternion dimensions
            if quaternion.shape != (4,):
                continue

            # Reject invalid position values
            if not np.all(np.isfinite(position)):
                continue

            # Reject invalid orientation values
            if not np.all(np.isfinite(quaternion)):
                continue

            # Normalise the quaternion
            quaternion_length = np.linalg.norm(quaternion)

            if quaternion_length == 0:
                continue

            quaternion = quaternion / quaternion_length

            # Create a ROS transform message
            transform = TransformStamped()

            # Assign the timestamp
            transform.header.stamp = timestamp

            # Set the parent camera frame
            transform.header.frame_id = self.parent_frame

            # Set the individual object frame
            transform.child_frame_id = frame_name

            # Assign the object's position in metres
            transform.transform.translation.x = float(
                position[0]
            )

            transform.transform.translation.y = float(
                position[1]
            )

            transform.transform.translation.z = float(
                position[2]
            )

            # Assign the object's quaternion orientation
            transform.transform.rotation.x = float(
                quaternion[0]
            )

            transform.transform.rotation.y = float(
                quaternion[1]
            )

            transform.transform.rotation.z = float(
                quaternion[2]
            )

            transform.transform.rotation.w = float(
                quaternion[3]
            )

            # Add the transform to the list
            transforms.append(transform)

        # Broadcast all valid object transforms
        if len(transforms) > 0:

            self.broadcaster.sendTransform(transforms)

        # Publish the annotated camera image
        if frame_bgr is not None:

            self.publish_image(frame_bgr, timestamp)

    def publish_image(self, frame_bgr, timestamp):
        """Publish the annotated OpenCV image to ROS 2."""

        # Check that the image has three colour channels
        if frame_bgr.ndim != 3:
            return

        if frame_bgr.shape[2] != 3:
            return

        # Check that the image uses 8-bit pixel values
        if frame_bgr.dtype != np.uint8:
            return

        # Create a ROS image message
        image_message = Image()

        # Assign the timestamp and reference frame
        image_message.header.stamp = timestamp
        image_message.header.frame_id = self.parent_frame

        # Assign the image dimensions
        image_message.height = frame_bgr.shape[0]
        image_message.width = frame_bgr.shape[1]

        # Specify the OpenCV colour format
        image_message.encoding = "bgr8"

        # Specify the byte order
        image_message.is_bigendian = 0

        # Calculate the number of bytes per image row
        image_message.step = image_message.width * 3

        # Convert the image into bytes
        image_message.data = frame_bgr.tobytes()

        # Publish the image
        self.image_pub.publish(image_message)

    def close(self):
        """Release the ROS node and shut down ROS 2."""

        # Destroy the ROS node
        if self.node is not None:

            self.node.destroy_node()
            self.node = None

        # Shut down ROS 2 if it is still running
        if rclpy.ok():

            rclpy.shutdown()

        print("ROS 2 node closed")