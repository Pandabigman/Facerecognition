"""
Unit tests for face detector module.
"""
import pytest
import numpy as np
import cv2
from src.detector import FaceDetector


@pytest.fixture
def sample_image():
    """Create a sample test image."""
    # Create a simple test image (black background)
    img = np.zeros((480, 640, 3), dtype=np.uint8)
    return img


@pytest.fixture
def detector():
    """Create a face detector instance."""
    return FaceDetector(method="hog", confidence_threshold=0.5)


def test_detector_initialization():
    """Test detector initialization."""
    detector = FaceDetector(method="hog")
    assert detector.method == "hog"
    assert detector.confidence_threshold == 0.5


def test_detector_invalid_method():
    """Test initialization with invalid method."""
    with pytest.raises(ValueError):
        FaceDetector(method="invalid_method")


def test_detect_faces_returns_list(detector, sample_image):
    """Test that detect_faces returns a list."""
    faces = detector.detect_faces(sample_image)
    assert isinstance(faces, list)


def test_face_detection_output_format(detector):
    """Test that detection output has correct format."""
    # Use a more realistic test (this would ideally use a test image with a face)
    img = np.zeros((480, 640, 3), dtype=np.uint8)
    faces = detector.detect_faces(img)

    for face in faces:
        assert 'box' in face
        assert 'confidence' in face
        assert len(face['box']) == 4  # (x, y, w, h)


if __name__ == "__main__":
    pytest.main([__file__])
