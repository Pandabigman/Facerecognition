# System Architecture

## Overview

The face detection and recognition system follows a layered architecture with clear separation of concerns. Each layer has specific responsibilities and well-defined interfaces.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        Application Layer                         │
│                           (main.py)                              │
│  - CLI Interface                                                 │
│  - Mode Selection (detect/recognize/register)                    │
│  - Component Orchestration                                       │
└────────────────────────┬────────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
         ▼               ▼               ▼
┌────────────────┐ ┌────────────┐ ┌────────────────┐
│   Detection    │ │ Recognition│ │    Camera      │
│     Layer      │ │    Layer   │ │     Layer      │
│ (detector.py)  │ │(recognizer)│ │  (camera.py)   │
└────────────────┘ └────────────┘ └────────────────┘
         │               │               │
         ▼               ▼               ▼
┌────────────────────────────────────────────────────┐
│              Pre-trained Models                    │
│  - MTCNN (detection)                               │
│  - FaceNet (embeddings)                            │
│  - dlib ResNet (alternative)                       │
└────────────────────────────────────────────────────┘
         │               │               │
         ▼               ▼               ▼
┌────────────────────────────────────────────────────┐
│           Configuration Layer                      │
│              (config.py)                           │
│  - Paths, Thresholds, Settings                    │
└────────────────────────────────────────────────────┘
         │
         ▼
┌────────────────────────────────────────────────────┐
│              Data Persistence                      │
│  - Embeddings (pickle)                             │
│  - Face Images (filesystem)                        │
└────────────────────────────────────────────────────┘
```

## Component Details

### 1. Application Layer (`main.py`)

**Responsibility**: Orchestrate components and provide user interface

**Key Classes**:
- `FaceRecognitionApp`: Main application controller

**Functions**:
- Mode switching (detection/recognition/registration)
- Frame processing loop
- User interaction handling
- FPS monitoring and display

**Design Pattern**: Facade pattern - provides simplified interface to complex subsystems

### 2. Detection Layer (`src/detector.py`)

**Responsibility**: Detect faces in images using pre-trained models

**Key Classes**:
- `FaceDetector`: Multi-backend face detection

**Supported Backends**:
- MTCNN (Keras/TensorFlow)
- FaceNet MTCNN (PyTorch)
- HOG (dlib)
- CNN (dlib)

**Interface**:
```python
detector = FaceDetector(method="mtcnn", confidence_threshold=0.5)
faces = detector.detect_faces(frame)
# Returns: [{'box': (x,y,w,h), 'confidence': 0.99, 'landmarks': {...}}]
```

**Design Pattern**: Strategy pattern - interchangeable detection algorithms

### 3. Recognition Layer (`src/recognizer.py`)

**Responsibility**: Generate embeddings and recognize faces

**Key Classes**:
- `FaceRecognizer`: Few-shot face recognition

**Supported Backends**:
- FaceNet (512-dim embeddings)
- face_recognition (128-dim embeddings)

**Interface**:
```python
recognizer = FaceRecognizer(method="facenet")
recognizer.register_person(name, face_images)  # Few-shot registration
name, confidence = recognizer.recognize_face(face_image)  # Recognition
```

**Design Pattern**: Template method - consistent interface with pluggable backends

### 4. Camera Layer (`src/camera.py`)

**Responsibility**: Abstract camera operations

**Key Classes**:
- `Camera`: Camera interface with context manager
- `FPSCounter`: Performance monitoring

**Interface**:
```python
with Camera() as cam:
    ret, frame = cam.read()
```

**Design Pattern**: Context manager - automatic resource cleanup

### 5. Configuration Layer (`config.py`)

**Responsibility**: Centralized configuration management

**Contains**:
- Path definitions
- Camera settings
- Detection/recognition parameters
- Performance tuning
- Display options

**Design Pattern**: Singleton-like - single source of truth

## Data Flow

### Detection Pipeline

```
1. Camera Capture
   ├─> OpenCV VideoCapture
   └─> BGR Frame (640x480)

2. Preprocessing
   ├─> Color Conversion (BGR → RGB)
   ├─> Optional Resize (for performance)
   └─> Normalization (model-specific)

3. Face Detection
   ├─> Pre-trained Model Inference
   ├─> Bounding Box Generation
   └─> Confidence Scoring

4. Post-processing
   ├─> Filter by Confidence Threshold
   ├─> Non-Maximum Suppression (some models)
   └─> Return Face Regions

5. Visualization
   ├─> Draw Bounding Boxes
   ├─> Add Confidence Labels
   └─> Display Frame
```

### Recognition Pipeline

```
1. Registration Phase (One-time per person)
   ├─> Load Face Images (1-5 images)
   ├─> Detect Face Regions
   ├─> Extract Embeddings
   │   ├─> Resize to 160x160
   │   ├─> Normalize
   │   └─> Model Inference → 512-dim vector
   ├─> Average Embeddings
   └─> Save to Disk (pickle)

2. Recognition Phase (Real-time)
   ├─> Detect Faces in Frame
   ├─> Extract Each Face Region
   ├─> Generate Embedding
   ├─> Compare with Stored Embeddings
   │   ├─> Cosine Similarity
   │   └─> Find Best Match
   ├─> Threshold Check
   └─> Return Name + Confidence
```

## Algorithm Details

### Face Detection (MTCNN)

MTCNN uses a three-stage cascade:

```
Stage 1: Proposal Network (P-Net)
├─> 12x12 sliding window
├─> Quick face/non-face classification
└─> Generate candidate regions

Stage 2: Refine Network (R-Net)
├─> Refine candidate regions
├─> Filter false positives
└─> Better bounding boxes

Stage 3: Output Network (O-Net)
├─> Final refinement
├─> Facial landmark detection
└─> High-quality bounding boxes
```

### Face Recognition (FaceNet)

FaceNet uses a triplet loss architecture:

```
Input: Face Image (160x160x3)
       ↓
Inception ResNet V1
├─> Convolutional Layers
├─> Residual Blocks
└─> Fully Connected Layer
       ↓
Embedding (512-dim vector)
       ↓
L2 Normalization
       ↓
Comparison (Cosine Similarity)
```

**Why it works with few samples**:
- Model pre-trained on 3.3M images
- Learned to map faces to embedding space
- Similar faces cluster together
- Only need to compute embeddings, not retrain

### Similarity Matching

```python
# Cosine Similarity Formula
similarity = (A · B) / (||A|| × ||B||)

# Where:
# A = Query face embedding
# B = Known face embedding
# · = Dot product
# || || = L2 norm

# Result: -1 to 1 (higher = more similar)
# Typical threshold: 0.6
```

## Design Patterns Used

### 1. Strategy Pattern
**Where**: Detection and Recognition backends
**Why**: Allow runtime selection of algorithms

### 2. Facade Pattern
**Where**: Main application class
**Why**: Simplify complex subsystem interactions

### 3. Template Method
**Where**: Base detection/recognition flow
**Why**: Consistent interface across backends

### 4. Context Manager
**Where**: Camera class
**Why**: Ensure proper resource cleanup

### 5. Factory Pattern (Implicit)
**Where**: Model initialization
**Why**: Create appropriate model based on configuration

## Performance Optimizations

### 1. Frame Skipping
```python
if frame_count % (SKIP_FRAMES + 1) == 0:
    # Process this frame
```
**Benefit**: 2-3x FPS improvement

### 2. Embedding Caching
```python
# Compute once during registration
embedding = model(face_image)
save_to_disk(embedding)

# Reuse during recognition
loaded_embeddings = load_from_disk()
```
**Benefit**: Avoid recomputing embeddings

### 3. Lazy Loading
```python
# Models loaded only when needed
if method == "mtcnn":
    self.detector = MTCNN()
```
**Benefit**: Faster startup time

### 4. GPU Acceleration
```python
device = torch.device('cuda' if use_gpu else 'cpu')
model.to(device)
```
**Benefit**: 2-5x faster on CUDA GPUs

## Scalability Considerations

### Current Limitations
- **Single thread**: No parallel processing
- **In-memory**: All embeddings in RAM
- **Local only**: No distributed processing

### Scaling Strategies

**For more users (100s)**:
```python
# Replace pickle with database
embeddings_db = SQLite('embeddings.db')
```

**For higher throughput**:
```python
# Use multiprocessing
from multiprocessing import Pool
pool.map(process_frame, frames)
```

**For distributed deployment**:
```python
# Add REST API
from flask import Flask
app.route('/recognize', methods=['POST'])
```

## Error Handling Strategy

### Graceful Degradation
```python
try:
    faces = detector.detect_faces(frame)
except Exception as e:
    log.error(f"Detection failed: {e}")
    faces = []  # Continue with empty list
```

### Resource Cleanup
```python
with Camera() as cam:
    # Automatic cleanup on exit
```

### User Feedback
```python
if not registration_successful:
    print("Registration failed - ensure face is visible")
```

## Security Considerations

### Current Implementation
- **Local only**: No network exposure
- **File-based**: Embeddings stored locally
- **No encryption**: Embeddings in plain pickle

### Production Hardening
1. **Encrypt embeddings**: Use `cryptography` library
2. **Rate limiting**: Prevent abuse
3. **Input validation**: Sanitize file paths
4. **Audit logging**: Track registration/recognition events
5. **Anti-spoofing**: Add liveness detection

## Testing Strategy

### Unit Tests
```python
# Test individual components
test_detector_initialization()
test_face_detection_output_format()
```

### Integration Tests
```python
# Test component interactions
test_detection_and_recognition_pipeline()
```

### Performance Tests
```python
# Measure FPS and latency
benchmark_detection_speed()
```

See full testing guide in test files.

## Future Architecture Improvements

### Microservices Architecture
```
┌────────────┐    ┌─────────────┐    ┌──────────────┐
│  Camera    │───▶│  Detection  │───▶│ Recognition  │
│  Service   │    │   Service   │    │   Service    │
└────────────┘    └─────────────┘    └──────────────┘
      │                  │                    │
      └──────────────────┴────────────────────┘
                         │
                    ┌─────────┐
                    │   API   │
                    │ Gateway │
                    └─────────┘
```

### Event-Driven Architecture
```
Camera → Frame Event → Detection Queue → Recognition Queue → Result Event
```

### Containerization
```dockerfile
FROM python:3.10
COPY . /app
RUN pip install -r requirements.txt
CMD ["python", "main.py"]
```

---

This architecture is designed to be:
- ✅ **Modular**: Easy to modify individual components
- ✅ **Extensible**: Simple to add new models
- ✅ **Maintainable**: Clear separation of concerns
- ✅ **Testable**: Components can be tested independently
- ✅ **Scalable**: Can be adapted for production use
