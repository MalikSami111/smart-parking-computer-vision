"""
Camera Module
=============
Handles video input from a webcam, an IP/CCTV camera (RTSP/HTTP URL),
or a saved video file.
"""

import cv2


class Camera:
    def __init__(self, source=0):
        """
        source:
            0 or 1 ...      -> local webcam index
            "videos/x.mp4"  -> video file path
            "rtsp://..."    -> IP / CCTV camera stream URL
        """
        self.source = source
        self.cap = cv2.VideoCapture(source)

        if not self.cap.isOpened():
            raise RuntimeError(f"Could not open camera/video source: {source}")

    def get_frame(self):
        """Return (success, frame). Loops video files automatically."""
        ret, frame = self.cap.read()

        # If it's a video file and it ended, loop back to the start
        if not ret and isinstance(self.source, str):
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.cap.read()

        return ret, frame

    def release(self):
        self.cap.release()
