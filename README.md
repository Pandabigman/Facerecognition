# Real-Time Face Detection and Recognition System

A Python-based real-time facial detection and recognition system using pre-trained deep learning models. **No training data required** - works out-of-the-box with minimal setup and supports one-shot/few-shot learning for face recognition.

## Features

- **Zero-Training Detection**: Uses pre-trained models (MTCNN, FaceNet, dlib) for immediate face detection
- **Few-Shot Recognition**: Register new faces with just 1-5 images per person
- **Multiple Backends**: Support for various detection and recognition methods
- **Real-Time Processing**: Optimized for live webcam feed processing
- **GPU Acceleration**: Optional CUDA support for improved performance
- **Easy Registration**: Simple interface to add new faces to the system

## Pre-Trained Models Used

This system leverages state-of-the-art models trained on millions of faces:

1. **MTCNN** (Multi-task Cascaded Convolutional Networks) - Face detection
2. **FaceNet** - Face embeddings (trained on VGGFace2 - 3.3M images)
3. **dlib ResNet** - Face recognition (trained on ~3M faces)

## Installation

### Prerequisites

- Python 3.8+
- Webcam or camera device
- (Optional) CUDA-capable GPU for acceleration

### Setup

1. Clone or download this repository

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

**Note**: Installing dlib may require CMake and C++ build tools. If you encounter issues:
- Windows: Install Visual Studio Build Tools
- Linux: `sudo apt-get install build-essential cmake`
- macOS: `brew install cmake`

Alternatively, use conda: `conda install -c conda-forge dlib`

## Quick Start

### 1. Face Detection Only (No Setup Required)

Run face detection on your webcam:

```bash
python main.py --mode detect
```

This will detect faces in real-time without requiring any setup or training data.

### 2. Face Recognition with Registration

#### Step 1: Register Known Faces

Create a directory with 1-5 images of a person and register them:

```bash
# Example: Register yourself
python main.py --mode register --name "Your Name" --images "path/to/your/photos"
```

The images can be:
- Any common format (JPG, PNG, etc.)
- Different angles and lighting conditions
- Just 1-5 images per person (more is better, but not required)

#### Step 2: Run Recognition

```bash
python main.py --mode recognize
```

The system will now detect and recognize registered faces in real-time.

## Usage

### Basic Commands

```bash
# Face detection only
python main.py --mode detect

# Face recognition (after registration)
python main.py --mode recognize

# Register a new person
python main.py --mode register --name "John Doe" --images "./data/known_faces/john"
```

### Advanced Options

```bash
# Use GPU acceleration (requires CUDA)
python main.py --mode recognize --gpu

# Use different detection method
python main.py --mode detect --detection-method facenet

# Use different recognition method
python main.py --mode recognize --recognition-method face_recognition
```

### Detection Methods

- `mtcnn` (default): Multi-task CNN, accurate and fast
- `facenet`: FaceNet MTCNN (PyTorch), GPU-optimized
- `hog`: HOG-based (CPU-friendly, faster but less accurate)
- `cnn`: CNN-based dlib (more accurate, slower on CPU)

### Recognition Methods

- `facenet` (default): FaceNet embeddings (512-dim vectors)
- `face_recognition`: dlib ResNet embeddings (128-dim vectors)

## Configuration

Edit [config.py](config.py) to customize:

```python
# Camera settings
CAMERA_INDEX = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480

# Detection settings
DETECTION_METHOD = "mtcnn"
DETECTION_CONFIDENCE = 0.5

# Recognition settings
RECOGNITION_METHOD = "facenet"
RECOGNITION_THRESHOLD = 0.6  # Lower = stricter matching

# Performance
SKIP_FRAMES = 2  # Process every Nth frame
USE_GPU = False
```

## Project Structure

```
detector Project/
├── main.py                 # Main application entry point
├── config.py               # Configuration settings
├── requirements.txt        # Python dependencies
├── src/
│   ├── __init__.py
│   ├── detector.py        # Face detection module
│   ├── recognizer.py      # Face recognition module
│   └── camera.py          # Camera interface
├── data/
│   ├── known_faces/       # Store registered face images here
│   ├── embeddings/        # Saved face embeddings
│   └── unknown_faces/     # For testing/validation
└── models/                # Model weights (auto-downloaded)
```

## How It Works

### Face Detection

1. Captures frame from webcam
2. Runs pre-trained detection model (no training needed)
3. Returns bounding boxes and confidence scores
4. Draws annotations on frame

### Face Recognition (Few-Shot Learning)

1. **Registration Phase**:
   - Extract face region from 1-5 images
   - Generate 512-dim embedding using pre-trained FaceNet
   - Average embeddings for robust representation
   - Save to disk for future use

2. **Recognition Phase**:
   - Detect faces in real-time
   - Generate embedding for detected face
   - Compare with registered embeddings using cosine similarity
   - Return best match if similarity exceeds threshold

### Why It Works Without Training

- Models are pre-trained on millions of faces
- Transfer learning: learned features generalize to new faces
- Embeddings capture facial features in a way that similar faces cluster together
- Only need to compare embeddings, not retrain the model

## Performance Tips

1. **For better accuracy**:
   - Use multiple images (3-5) per person during registration
   - Include different angles and lighting conditions
   - Increase `RECOGNITION_THRESHOLD` in config

2. **For better speed**:
   - Use `hog` detection method
   - Increase `SKIP_FRAMES` to process fewer frames
   - Lower camera resolution in config
   - Enable GPU if available

3. **For GPU acceleration**:
   - Install CUDA and cuDNN
   - Set `USE_GPU = True` in config
   - Use `--gpu` flag when running

## Troubleshooting

### Camera not found
- Check `CAMERA_INDEX` in config (try 0, 1, 2)
- Ensure camera permissions are granted

### dlib installation fails
- Install CMake and C++ build tools
- Or use: `pip install dlib-binary` (unofficial pre-built wheels)

### Low FPS
- Increase `SKIP_FRAMES` in config
- Lower camera resolution
- Use `hog` detection method
- Enable GPU if available

### Recognition not accurate
- Register more images per person (3-5 recommended)
- Lower `RECOGNITION_THRESHOLD` in config
- Ensure good lighting conditions

## Controls

- **q**: Quit application
- **ESC**: Exit (alternative)

## Future Enhancements

Potential improvements to consider:

- [ ] Live registration mode (capture faces from webcam)
- [ ] Anti-spoofing (liveness detection)
- [ ] Face tracking across frames
- [ ] Database integration for large-scale recognition
- [ ] REST API for remote access
- [ ] Multi-face batch processing
- [ ] Attendance logging system

## License

This project uses various open-source libraries with their respective licenses.

## Acknowledgments

- **FaceNet**: Schroff et al., "FaceNet: A Unified Embedding for Face Recognition and Clustering"
- **MTCNN**: Zhang et al., "Joint Face Detection and Alignment using Multi-task Cascaded Convolutional Networks"
- **dlib**: Davis King's dlib library
