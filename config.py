"""
Configuration settings for the face detection/recognition system.
"""
import os

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
KNOWN_FACES_DIR = os.path.join(DATA_DIR, "known_faces")
UNKNOWN_FACES_DIR = os.path.join(DATA_DIR, "unknown_faces")
EMBEDDINGS_DIR = os.path.join(DATA_DIR, "embeddings")
MODELS_DIR = os.path.join(BASE_DIR, "models")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# Camera Settings
CAMERA_INDEX = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
FPS = 30

# Detection Settings
DETECTION_METHOD = "mtcnn"  # Options: "hog", "cnn", "mtcnn", "facenet"
DETECTION_CONFIDENCE = 0.5
MIN_FACE_SIZE = 20  # Minimum face size in pixels

# Recognition Settings
RECOGNITION_METHOD = "facenet"  # Options: "facenet", "face_recognition"
RECOGNITION_THRESHOLD = 0.6  # Lower = stricter matching
USE_GPU = False  # Set to True if GPU is available

# Feature Extraction
EMBEDDING_SIZE = 512  # For FaceNet
NUM_SAMPLES_PER_PERSON = 5  # Minimum samples for recognition

# Display Settings
SHOW_FPS = True
SHOW_CONFIDENCE = True
DRAW_BOUNDING_BOXES = True
DRAW_LANDMARKS = False

# Colors (BGR format for OpenCV)
COLOR_KNOWN = (0, 255, 0)  # Green
COLOR_UNKNOWN = (0, 0, 255)  # Red
COLOR_TEXT = (255, 255, 255)  # White

# Performance
SKIP_FRAMES = 2  # Process every Nth frame for performance
RESIZE_FACTOR = 0.5  # Resize frame for faster processing

# Logging
LOG_LEVEL = "INFO"
LOG_FILE = os.path.join(BASE_DIR, "detector.log")

# Create necessary directories
for directory in [DATA_DIR, KNOWN_FACES_DIR, UNKNOWN_FACES_DIR,
                  EMBEDDINGS_DIR, MODELS_DIR, OUTPUT_DIR]:
    os.makedirs(directory, exist_ok=True)
