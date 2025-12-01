# Quick Start Guide

Get up and running with face detection and recognition in 5 minutes.

## Installation

### 1. Run Setup Script

```bash
python setup.py
```

This will:
- Check Python version (3.8+ required)
- Check for CMake (needed for dlib)
- Create necessary directories
- Install dependencies
- Test camera access

### 2. Manual Installation (Alternative)

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Option A: Detection Only (Zero Setup)

Just detect faces without recognition:

```bash
python main.py --mode detect
```

Press 'q' to quit.

### Option B: Full Recognition System

#### Step 1: Capture Your Face Samples

```bash
python utils/capture_samples.py --name "Your Name"
```

- Position your face in frame
- Press SPACE 5 times to capture samples from different angles
- Press 'q' when done

#### Step 2: Register Your Face

```bash
python main.py --mode register --name "Your Name" --images "data/known_faces/your_name"
```

#### Step 3: Run Recognition

```bash
python main.py --mode recognize
```

The system will now recognize you in real-time!

## Adding More People

### From Webcam

```bash
# Capture samples
python utils/capture_samples.py --name "Friend Name"

# Register
python main.py --mode register --name "Friend Name" --images "data/known_faces/friend_name"
```

### From Existing Photos

```bash
# Create folder and add 3-5 photos
mkdir -p data/known_faces/friend_name
# Copy photos to the folder

# Register
python main.py --mode register --name "Friend Name" --images "data/known_faces/friend_name"
```

## Troubleshooting

### dlib won't install

```bash
# Try pre-built wheels
pip install dlib-binary

# Or use conda
conda install -c conda-forge dlib
```

### Camera not working

Edit `config.py` and try different camera indices:
```python
CAMERA_INDEX = 1  # or 2, 3, etc.
```

### Low FPS

Edit `config.py` for better performance:
```python
SKIP_FRAMES = 3  # Process every 4th frame
DETECTION_METHOD = "hog"  # Faster method
FRAME_WIDTH = 480  # Lower resolution
```

### Recognition not accurate

- Capture more samples (5-10 per person)
- Use different angles and lighting
- Lower threshold in `config.py`:
  ```python
  RECOGNITION_THRESHOLD = 0.5  # Stricter matching
  ```

## Advanced Usage

### GPU Acceleration

```bash
# Requires CUDA installed
python main.py --mode recognize --gpu
```

### Different Detection Methods

```bash
python main.py --mode detect --detection-method facenet
# Options: hog, cnn, mtcnn, facenet
```

### Different Recognition Methods

```bash
python main.py --mode recognize --recognition-method face_recognition
# Options: facenet, face_recognition
```

## Next Steps

- Read [README.md](README.md) for detailed documentation
- Check [CLAUDE.md](CLAUDE.md) for architecture details
- Modify [config.py](config.py) to customize behavior
- Explore source code in `src/` directory

## Common Workflows

### Daily Use
```bash
python main.py --mode recognize
```

### Register New Person
```bash
python utils/capture_samples.py --name "Name"
python main.py --mode register --name "Name" --images "data/known_faces/name"
```

### Test Different Models
```bash
# Try different combinations
python main.py --mode recognize --detection-method hog --recognition-method facenet
python main.py --mode recognize --detection-method mtcnn --recognition-method face_recognition
```
