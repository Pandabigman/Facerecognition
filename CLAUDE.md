# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **real-time face detection and recognition system** built with Python. The system uses **pre-trained deep learning models** that require no training data to perform face detection, and minimal data (1-5 images per person) for face recognition via few-shot learning.

**Key Design Principle**: Transfer learning approach - leverage models pre-trained on millions of faces rather than training from scratch.

## Core Architecture

### Module Structure

The system follows a modular architecture with clear separation of concerns:

1. **Detection Layer** ([src/detector.py](src/detector.py))
   - Wraps multiple pre-trained face detection models (MTCNN, FaceNet, dlib)
   - All models work out-of-the-box without training
   - Returns normalized face detections with bounding boxes and confidence scores

2. **Recognition Layer** ([src/recognizer.py](src/recognizer.py))
   - Generates face embeddings using pre-trained models (FaceNet, dlib ResNet)
   - Implements few-shot learning: only needs 1-5 samples per person
   - Uses cosine similarity for face matching
   - Persists embeddings to disk (avoiding model reloading)

3. **Camera Layer** ([src/camera.py](src/camera.py))
   - Abstracts OpenCV camera operations
   - Provides FPS monitoring for performance tracking
   - Context manager for proper resource cleanup

4. **Configuration** ([config.py](config.py))
   - Centralized settings for all parameters
   - Auto-creates required directories on import
   - Single source of truth for paths, thresholds, and display options

5. **Application** ([main.py](main.py))
   - CLI interface with three modes: detect, recognize, register
   - Orchestrates detector + recognizer + camera components
   - Implements frame skipping for performance optimization

### Data Flow

```
Camera → Frame → Detector → Face Boxes → Recognizer → Embeddings → Similarity Matching → Labels
```

**Detection Pipeline**:
- Capture frame from webcam
- Detect faces using pre-trained model (no processing needed)
- Extract face regions with bounding boxes

**Recognition Pipeline** (Few-Shot Learning):
- **Registration**: Extract embeddings from 1-5 sample images → Average → Store
- **Inference**: Extract embedding from detected face → Compare with stored embeddings using cosine similarity → Return best match if above threshold

### Model Backend Design

The system supports multiple detection and recognition backends through a strategy pattern:

- **Detection Methods**: `mtcnn` (default), `facenet`, `hog`, `cnn`
- **Recognition Methods**: `facenet` (default), `face_recognition`

Each backend is isolated within its respective class method (`_detect_mtcnn`, `_get_embedding_facenet`, etc.), making it easy to add new models.

## Common Development Commands

### Setup and Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

**Note**: dlib installation may require CMake and C++ build tools. On Windows, install Visual Studio Build Tools first.

### Running the Application

```bash
# Face detection only (no setup required)
python main.py --mode detect

# Face recognition (requires registration first)
python main.py --mode recognize

# Register a person from images
python main.py --mode register --name "John Doe" --images "./data/known_faces/john"

# Capture samples from webcam for registration
python utils/capture_samples.py --name "Your Name" --num-samples 5

# Use GPU acceleration
python main.py --mode recognize --gpu
```

### Testing

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_detector.py

# Run with verbose output
pytest -v

# Run with coverage
pytest --cov=src
```

### Code Quality

```bash
# Format code
black .

# Lint code
flake8 src/ tests/

# Type checking (if using mypy)
mypy src/
```

## Key Implementation Details

### Few-Shot Learning Strategy

The recognition system achieves high accuracy with minimal training data through:

1. **Pre-trained Embeddings**: Uses FaceNet (trained on 3.3M faces) or dlib (trained on 3M faces)
2. **Embedding Averaging**: Multiple samples per person are averaged to create a robust representation
3. **Similarity Matching**: Cosine similarity in embedding space (not retraining the model)

**Why this works**: The pre-trained models already learned generalizable facial features. We only need to compute embeddings for new faces and compare them - no model retraining required.

### Performance Optimization

The system employs several performance strategies:

1. **Frame Skipping** (`config.SKIP_FRAMES`): Process every Nth frame to reduce computational load
2. **Resize Factor** (`config.RESIZE_FACTOR`): Optionally downscale frames before processing
3. **GPU Acceleration**: Optional CUDA support for PyTorch-based models
4. **Embedding Caching**: Face embeddings are computed once and saved to disk

### Recognition Threshold Tuning

The `RECOGNITION_THRESHOLD` in [config.py](config.py) controls matching strictness:
- **Lower values** (0.4-0.5): Stricter matching, fewer false positives, may miss valid matches
- **Higher values** (0.7-0.8): Looser matching, more false positives, catches more variations
- **Default** (0.6): Balanced trade-off

### Model Selection Guidelines

**For Detection**:
- `mtcnn`: Best balance of accuracy and speed (default)
- `facenet`: GPU-optimized, use with `--gpu`
- `hog`: Fastest on CPU, lower accuracy
- `cnn`: Most accurate, slowest on CPU

**For Recognition**:
- `facenet`: 512-dim embeddings, better with GPU (default)
- `face_recognition`: 128-dim embeddings, faster on CPU

## Directory Structure and Conventions

```
detector Project/
├── main.py                    # Application entry point
├── config.py                  # Configuration (auto-creates directories)
├── requirements.txt           # Python dependencies
├── src/                       # Core modules
│   ├── detector.py           # Face detection (multi-backend)
│   ├── recognizer.py         # Face recognition (few-shot learning)
│   └── camera.py             # Camera interface
├── utils/                     # Utility scripts
│   └── capture_samples.py    # Webcam capture tool
├── tests/                     # Unit tests
│   └── test_detector.py      # Detector tests
├── data/                      # Runtime data (git-ignored)
│   ├── known_faces/          # Organized by person name
│   ├── embeddings/           # Serialized embeddings (*.pkl)
│   └── unknown_faces/        # Test images
├── models/                    # Model weights (auto-downloaded)
└── output/                    # Saved outputs (git-ignored)
```

### File Organization Patterns

- **Person images**: `data/known_faces/[person_name]/[person_name]_1.jpg`
- **Embeddings**: `data/embeddings/embeddings.pkl` (single file with all registered faces)
- **Model weights**: Auto-downloaded to `models/` on first use (varies by library)

## Important Constraints and Conventions

### Model Assumptions

1. **Pre-trained models are immutable**: Never modify model weights. All customization happens at the embedding comparison level.

2. **Embeddings are deterministic**: Same face image → same embedding (for a given model). Exploit this for caching.

3. **Transfer learning only**: This system does NOT support model fine-tuning or retraining. Add new faces by computing and storing their embeddings only.

### Camera and Frame Processing

- **Color space**: OpenCV uses BGR by default; most models expect RGB. Always convert before inference.
- **Coordinate format**: Bounding boxes are `(x, y, width, height)` not `(x1, y1, x2, y2)`.
- **Frame skipping**: When modifying frame processing logic, respect `config.SKIP_FRAMES` for performance.

### Recognition System

- **Registration requires face detection**: Images must contain detectable faces. Handle cases where detection fails.
- **Embedding persistence**: Always save embeddings after registration using `recognizer.save_embeddings()`.
- **Thread safety**: Current implementation is not thread-safe. Camera and models should be used from a single thread.

## Common Pitfalls and Solutions

### dlib Installation Issues

**Problem**: dlib installation fails with compiler errors.

**Solutions**:
- Install CMake and C++ build tools first
- Use pre-built wheels: `pip install dlib-binary` (unofficial)
- Use conda: `conda install -c conda-forge dlib`

### Low FPS / Performance Issues

**Problem**: Real-time processing is slow.

**Solutions**:
1. Increase `SKIP_FRAMES` in [config.py](config.py)
2. Lower camera resolution (`FRAME_WIDTH`, `FRAME_HEIGHT`)
3. Use `hog` detection method instead of `cnn`/`mtcnn`
4. Enable GPU with `--gpu` flag (requires CUDA)

### Recognition Inaccuracy

**Problem**: System confuses people or shows too many "Unknown" results.

**Solutions**:
- Register more samples per person (3-5 recommended)
- Include variety in registration images (different angles, lighting)
- Adjust `RECOGNITION_THRESHOLD` in [config.py](config.py)
- Ensure good lighting during recognition
- Check that registration images have clearly visible faces

### Camera Not Found

**Problem**: Camera fails to initialize.

**Solutions**:
- Try different camera indices: `CAMERA_INDEX = 1` or `2` in [config.py](config.py)
- Check camera permissions (especially on macOS/Linux)
- Verify camera works with other applications

## Extension Points

### Adding a New Detection Model

1. Add method to `FaceDetector` class (e.g., `_detect_yolo`)
2. Update `__init__` to initialize the model
3. Update `detect_faces` to route to new method
4. Add method name to CLI choices in [main.py](main.py)

### Adding a New Recognition Model

1. Add method to `FaceRecognizer` class (e.g., `_get_embedding_arcface`)
2. Initialize model in `__init__`
3. Update `get_embedding` to route to new method
4. Ensure embedding dimension consistency or add conversion layer

### Adding New Features

Common enhancement areas:

- **Liveness detection**: Add anti-spoofing to prevent photo attacks
- **Face tracking**: Use object tracking across frames to reduce re-detection
- **Database integration**: Replace pickle files with SQLite/PostgreSQL for scalability
- **REST API**: Wrap main functionality in Flask/FastAPI for remote access
- **Batch processing**: Add video file processing mode

## Dependencies and Versions

Critical dependencies and their roles:

- **opencv-python**: Camera interface and image processing
- **face-recognition**: dlib wrapper for face detection/recognition
- **dlib**: C++ library with pre-trained models
- **facenet-pytorch**: PyTorch implementation of FaceNet
- **mtcnn**: Keras/TensorFlow implementation of MTCNN detector
- **torch/torchvision**: Deep learning framework (for FaceNet)
- **scikit-learn**: Cosine similarity calculations

**Compatibility Notes**:
- PyTorch GPU support requires CUDA toolkit
- dlib requires C++ compiler for source builds
- Face-recognition requires dlib to be installed first

## Debugging Tips

### Enable Verbose Logging

Modify [config.py](config.py):
```python
LOG_LEVEL = "DEBUG"
```

### Visualize Detections

Enable debug visualizations in [config.py](config.py):
```python
DRAW_LANDMARKS = True
SHOW_CONFIDENCE = True
```

### Test Individual Components

```python
# Test detector only
from src.detector import FaceDetector
detector = FaceDetector(method="mtcnn")
faces = detector.detect_faces(image)

# Test recognizer only
from src.recognizer import FaceRecognizer
recognizer = FaceRecognizer(method="facenet")
embedding = recognizer.get_embedding(face_image)
```

### Performance Profiling

```python
import time

start = time.time()
faces = detector.detect_faces(frame)
print(f"Detection took: {time.time() - start:.3f}s")
```

## Testing Strategy

- **Unit tests**: Test individual components in isolation (detector, recognizer, camera)
- **Integration tests**: Test component interactions (detector + recognizer pipeline)
- **Visual tests**: Manual testing with live camera feed for user experience

**Note**: Automated testing of camera functionality is limited. Focus unit tests on model interfaces and data processing logic.
