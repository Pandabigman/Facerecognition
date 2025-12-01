"""
Face detection module using multiple pre-trained models.
No training data required - uses models pre-trained on large datasets.
"""
import cv2
import numpy as np
from mtcnn import MTCNN
import face_recognition
from facenet_pytorch import MTCNN as MTCNN_Torch
import torch
import config


class FaceDetector:
    """
    Multi-backend face detector supporting various pre-trained models.
    All models work out-of-the-box without additional training.
    """

    def __init__(self, method="mtcnn", confidence_threshold=0.5, use_gpu=False):
        """
        Initialize face detector.

        Args:
            method: Detection method ("hog", "cnn", "mtcnn", "facenet")
            confidence_threshold: Minimum confidence for detection
            use_gpu: Use GPU acceleration if available
        """
        self.method = method
        self.confidence_threshold = confidence_threshold
        self.device = torch.device('cuda' if use_gpu and torch.cuda.is_available() else 'cpu')

        # Initialize the appropriate detector
        if method == "mtcnn":
            # MTCNN library doesn't accept min_face_size parameter
            self.detector = MTCNN()
        elif method == "facenet":
            self.detector = MTCNN_Torch(
                keep_all=True,
                device=self.device,
                min_face_size=config.MIN_FACE_SIZE
            )
        elif method in ["hog", "cnn"]:
            # face_recognition library (dlib-based)
            self.detector = None  # Uses face_recognition functions directly
        else:
            raise ValueError(f"Unknown detection method: {method}")

    def detect_faces(self, frame):
        """
        Detect faces in a frame.

        Args:
            frame: Input image (BGR format from OpenCV)

        Returns:
            List of dictionaries with 'box' and 'confidence' keys
            box format: (x, y, width, height)
        """
        if self.method == "mtcnn":
            return self._detect_mtcnn(frame)
        elif self.method == "facenet":
            return self._detect_facenet(frame)
        elif self.method in ["hog", "cnn"]:
            return self._detect_dlib(frame)

        return []

    def _detect_mtcnn(self, frame):
        """Detect faces using MTCNN (Keras/TensorFlow)."""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        detections = self.detector.detect_faces(rgb_frame)

        faces = []
        for detection in detections:
            if detection['confidence'] >= self.confidence_threshold:
                box = detection['box']
                faces.append({
                    'box': box,
                    'confidence': detection['confidence'],
                    'landmarks': detection.get('keypoints', None)
                })

        return faces

    def _detect_facenet(self, frame):
        """Detect faces using FaceNet MTCNN (PyTorch)."""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        boxes, probs, landmarks = self.detector.detect(rgb_frame, landmarks=True)

        faces = []
        if boxes is not None:
            for box, prob, landmark in zip(boxes, probs, landmarks):
                if prob >= self.confidence_threshold:
                    x1, y1, x2, y2 = box.astype(int)
                    faces.append({
                        'box': (x1, y1, x2 - x1, y2 - y1),
                        'confidence': float(prob),
                        'landmarks': landmark
                    })

        return faces

    def _detect_dlib(self, frame):
        """Detect faces using dlib (HOG or CNN)."""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Get face locations
        face_locations = face_recognition.face_locations(
            rgb_frame,
            model=self.method
        )

        faces = []
        for (top, right, bottom, left) in face_locations:
            faces.append({
                'box': (left, top, right - left, bottom - top),
                'confidence': 1.0,  # dlib doesn't provide confidence scores
                'landmarks': None
            })

        return faces

    def draw_detections(self, frame, faces, show_confidence=True):
        """
        Draw bounding boxes and labels on the frame.

        Args:
            frame: Input frame
            faces: List of face detections
            show_confidence: Whether to show confidence scores

        Returns:
            Annotated frame
        """
        annotated_frame = frame.copy()

        for face in faces:
            x, y, w, h = face['box']
            confidence = face['confidence']

            # Draw bounding box
            cv2.rectangle(
                annotated_frame,
                (x, y),
                (x + w, y + h),
                config.COLOR_UNKNOWN,
                2
            )

            # Draw confidence score
            if show_confidence:
                label = f"{confidence:.2f}"
                cv2.putText(
                    annotated_frame,
                    label,
                    (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    config.COLOR_UNKNOWN,
                    2
                )

            # Draw landmarks if available
            if config.DRAW_LANDMARKS and face.get('landmarks'):
                self._draw_landmarks(annotated_frame, face['landmarks'])

        return annotated_frame

    def _draw_landmarks(self, frame, landmarks):
        """Draw facial landmarks on the frame."""
        if isinstance(landmarks, dict):
            # MTCNN format
            for point in landmarks.values():
                cv2.circle(frame, tuple(point), 2, (0, 255, 255), -1)
        elif isinstance(landmarks, np.ndarray):
            # FaceNet format
            for point in landmarks:
                cv2.circle(frame, tuple(point.astype(int)), 2, (0, 255, 255), -1)
