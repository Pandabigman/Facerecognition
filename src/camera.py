"""
Camera interface for real-time video capture and processing.
"""
import cv2
import time
import config


class Camera:
    """
    Handles camera initialization and frame capture.
    """

    def __init__(self, camera_index=0, width=None, height=None, fps=None):
        """
        Initialize camera.

        Args:
            camera_index: Camera device index (0 for default)
            width: Frame width (uses config default if None)
            height: Frame height (uses config default if None)
            fps: Frames per second (uses config default if None)
        """
        self.camera_index = camera_index
        self.width = width or config.FRAME_WIDTH
        self.height = height or config.FRAME_HEIGHT
        self.fps = fps or config.FPS

        self.cap = None
        self.is_running = False

    def start(self):
        """Start the camera."""
        self.cap = cv2.VideoCapture(self.camera_index)

        if not self.cap.isOpened():
            raise RuntimeError(f"Failed to open camera {self.camera_index}")

        # Set camera properties
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self.cap.set(cv2.CAP_PROP_FPS, self.fps)

        self.is_running = True
        print(f"Camera started: {self.width}x{self.height} @ {self.fps} FPS")

    def read(self):
        """
        Read a frame from the camera.

        Returns:
            Tuple of (success, frame)
        """
        if not self.is_running or self.cap is None:
            return False, None

        return self.cap.read()

    def stop(self):
        """Stop the camera and release resources."""
        if self.cap is not None:
            self.cap.release()
            self.is_running = False
            print("Camera stopped")

    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()


class FPSCounter:
    """
    Simple FPS counter for performance monitoring.
    """

    def __init__(self, avg_frames=30):
        """
        Initialize FPS counter.

        Args:
            avg_frames: Number of frames to average over
        """
        self.avg_frames = avg_frames
        self.frame_times = []
        self.last_time = time.time()

    def update(self):
        """Update the FPS counter."""
        current_time = time.time()
        self.frame_times.append(current_time - self.last_time)
        self.last_time = current_time

        # Keep only recent frames
        if len(self.frame_times) > self.avg_frames:
            self.frame_times.pop(0)

    def get_fps(self):
        """
        Get current FPS.

        Returns:
            FPS as float
        """
        if not self.frame_times:
            return 0.0

        avg_time = sum(self.frame_times) / len(self.frame_times)
        return 1.0 / avg_time if avg_time > 0 else 0.0
