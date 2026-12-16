
"""Camera interface for Raspberry Pi Camera and OpenCV webcam."""

import cv2


class Camera:

    def __init__(self, size=(640, 480), source="auto", index=0):

        # Store the requested camera resolution
        self.size = (int(size[0]), int(size[1]))

        # Store the camera type and camera object
        self.kind = None
        self._cam = None

        # Check whether the requested camera source is valid
        if source not in ("auto", "picamera", "opencv"):
            raise ValueError("Invalid camera source")

        # Try to connect to the Raspberry Pi Camera
        if source == "auto" or source == "picamera":

            cam = None

            try:
                from picamera2 import Picamera2

                cam = Picamera2()

                configuration = cam.create_preview_configuration(
                    main={
                        "size": self.size,
                        "format": "RGB888"
                    }
                )

                cam.configure(configuration)
                cam.start()

                self._cam = cam
                self.kind = "picamera"

            except Exception as error:

                # Release the camera if initialisation fails
                if cam is not None:
                    cam.close()

                # Do not use a webcam if PiCamera was explicitly requested
                if source == "picamera":
                    raise RuntimeError(
                        f"PiCamera is not available: {error}"
                    ) from error

                print("PiCamera unavailable. Trying OpenCV webcam.")

        # Connect to a webcam if required
        if self._cam is None:

            cap = cv2.VideoCapture(index)

            cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.size[0])
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.size[1])

            if not cap.isOpened():
                cap.release()
                raise RuntimeError("Cannot open OpenCV webcam")

            self._cam = cap
            self.kind = "opencv"

        print(f"Camera connected: {self.kind}")

    def read(self):
        """Capture and return one camera frame."""

        if self._cam is None:
            return None

        # Capture an image using the Raspberry Pi Camera
        if self.kind == "picamera":
            return self._cam.capture_array()

        # Capture an image using the OpenCV webcam
        success, frame = self._cam.read()

        if success:
            return frame
        else:
            return None

    def close(self):
        """Release the camera when the program finishes."""

        if self._cam is None:
            return

        if self.kind == "picamera":
            self._cam.stop()
            self._cam.close()

        elif self.kind == "opencv":
            self._cam.release()

        self._cam = None
        self.kind = None

        print("Camera closed")
