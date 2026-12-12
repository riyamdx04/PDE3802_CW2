#!/usr/bin/env python3
"""Dashboard showing the camera image and the live 3D position of each object.

It only LISTENS: images come from a ROS topic and positions come from TF,
so it works with any detector that publishes the frames listed in OBJECTS.
"""
import math
import threading
import time
import tkinter as tk
from tkinter import ttk

import rclpy
from cv_bridge import CvBridge
from PIL import Image, ImageTk
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.time import Time
from sensor_msgs.msg import Image as ImageMsg
from tf2_ros import Buffer, TransformException, TransformListener

# Change these to your 5 objects: (name on screen, TF frame name)
OBJECTS = [
    ("Mug (ArUco)", "mug_frame"),
    ("Bottle (ArUco)", "bottle_frame"),
    ("Cereal box", "cereal_box_frame"),
    ("Book", "book_frame"),
    ("Game box", "game_box_frame"),
]
LOST_AFTER = 1.0  # seconds without an update before an object counts as lost


class UiNode(Node):
    """The ROS side: remembers the newest image and object positions."""

    def __init__(self):
        super().__init__("object_ui")
        self.declare_parameter("image_topic", "/camera/image_raw")
        self.declare_parameter("camera_frame", "camera_frame")
        topic = self.get_parameter("image_topic").value
        self.camera_frame = self.get_parameter("camera_frame").value

        self.bridge = CvBridge()
        self.latest_image = None
        self.create_subscription(ImageMsg, topic, self.on_image, qos_profile_sensor_data)

        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.seen = {}  # frame -> (last TF timestamp, time we noticed it)

    def on_image(self, msg):
        self.latest_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding="rgb8")

    def position_of(self, frame):
        """Return (x, y, z) in metres, or None if the object is not visible."""
        try:
            tf = self.tf_buffer.lookup_transform(self.camera_frame, frame, Time())
        except TransformException:
            return None

        # TF keeps old transforms, so check that the timestamp is still changing.
        stamp = (tf.header.stamp.sec, tf.header.stamp.nanosec)
        now = time.monotonic()
        if frame not in self.seen or self.seen[frame][0] != stamp:
            self.seen[frame] = (stamp, now)
        if now - self.seen[frame][1] > LOST_AFTER:
            return None

        p = tf.transform.translation
        return p.x, p.y, p.z


class Dashboard:
    """The window: video on the left, object table on the right."""

    def __init__(self, root, node):
        self.root = root
        self.node = node
        self.photo = None
        root.title("Object Pose Dashboard")

        self.video = ttk.Label(root, text="Waiting for camera...", anchor="center")
        self.video.grid(row=0, column=0, padx=10, pady=10)

        panel = ttk.Frame(root)
        panel.grid(row=0, column=1, sticky="n", padx=10, pady=10)

        columns = ("object", "status", "x", "y", "z", "distance")
        headings = ("Object", "Status", "X (m)", "Y (m)", "Z (m)", "Distance (m)")
        self.table = ttk.Treeview(panel, columns=columns, show="headings", height=len(OBJECTS))
        for column, heading in zip(columns, headings):
            self.table.heading(column, text=heading)
            self.table.column(column, width=130 if column == "object" else 90, anchor="center")
        self.table.tag_configure("found", background="#c8f7c5")
        for name, frame in OBJECTS:
            self.table.insert("", "end", iid=frame)
        self.table.pack()

        self.summary = ttk.Label(panel, font=("TkDefaultFont", 14, "bold"))
        self.summary.pack(pady=10)
        ttk.Button(panel, text="Save screenshot", command=self.save).pack()

        self.refresh()

    def refresh(self):
        """Redraw about 15 times a second."""
        image = self.node.latest_image
        if image is not None:
            picture = Image.fromarray(image)
            picture.thumbnail((640, 480))
            self.photo = ImageTk.PhotoImage(picture)  # keep a reference
            self.video.configure(image=self.photo, text="")

        found = 0
        for name, frame in OBJECTS:
            position = self.node.position_of(frame)
            if position is None:
                self.table.item(frame, values=(name, "Not seen", "-", "-", "-", "-"), tags=())
                continue
            found += 1
            x, y, z = position
            distance = math.sqrt(x * x + y * y + z * z)
            values = (name, "Found", f"{x:.2f}", f"{y:.2f}", f"{z:.2f}", f"{distance:.2f}")
            self.table.item(frame, values=values, tags=("found",))
        self.summary.configure(text=f"{found} of {len(OBJECTS)} objects visible")

        self.root.after(66, self.refresh)

    def save(self):
        if self.node.latest_image is not None:
            filename = time.strftime("screenshot_%Y%m%d_%H%M%S.png")
            Image.fromarray(self.node.latest_image).save(filename)
            self.node.get_logger().info(f"Saved {filename}")


def spin(node):
    try:
        rclpy.spin(node)
    except ExternalShutdownException:
        pass


def main():
    rclpy.init()
    node = UiNode()
    # ROS runs in a background thread so the window never freezes.
    thread = threading.Thread(target=spin, args=(node,), daemon=True)
    thread.start()

    root = tk.Tk()
    Dashboard(root, node)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        pass
    finally:
        rclpy.try_shutdown()
        thread.join(timeout=1.0)


if __name__ == "__main__":
    main()
