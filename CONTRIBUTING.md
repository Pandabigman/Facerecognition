# Contributing Guide

Thank you for your interest in contributing to the Face Detection and Recognition System!

## Getting Started

### Prerequisites

- Python 3.8+
- Git
- CMake (for dlib)
- C++ compiler (MSVC on Windows, GCC/Clang on Linux/Mac)
- Virtual environment tool (venv or conda)

### Development Setup

1. **Fork and Clone**
   ```bash
   git clone https://github.com/yourusername/detector-project.git
   cd detector-project
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   pip install pytest pytest-cov black flake8  # Dev dependencies
   ```

4. **Run Setup**
   ```bash
   python setup.py
   ```

5. **Verify Installation**
   ```bash
   pytest
   python main.py --mode detect
   ```

## Development Workflow

### 1. Create a Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/bug-description
```

Branch naming conventions:
- `feature/` - New features
- `fix/` - Bug fixes
- `docs/` - Documentation updates
- `refactor/` - Code refactoring
- `test/` - Test additions/improvements

### 2. Make Changes

Follow the coding standards (see below).

### 3. Test Your Changes

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_detector.py

# Run with coverage
pytest --cov=src --cov-report=html

# Manual testing
python main.py --mode detect
```

### 4. Format and Lint

```bash
# Format code
black src/ tests/ utils/

# Check linting
flake8 src/ tests/ utils/

# Type checking (optional)
mypy src/
```

### 5. Commit Changes

```bash
git add .
git commit -m "feat: add new detection method"
```

Commit message format:
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `test:` - Test changes
- `refactor:` - Code refactoring
- `perf:` - Performance improvements

### 6. Push and Create Pull Request

```bash
git push origin feature/your-feature-name
```

Then create a pull request on GitHub.

## Coding Standards

### Python Style

Follow PEP 8 with these specifics:

```python
# Use black formatter (line length 100)
black --line-length 100 src/

# Imports order
import os  # Standard library
import sys

import cv2  # Third-party
import numpy as np

from src.detector import FaceDetector  # Local
import config
```

### Naming Conventions

```python
# Classes: PascalCase
class FaceDetector:
    pass

# Functions/methods: snake_case
def detect_faces(frame):
    pass

# Constants: UPPER_SNAKE_CASE
DETECTION_CONFIDENCE = 0.5

# Private methods: _leading_underscore
def _detect_mtcnn(self, frame):
    pass
```

### Documentation

Use docstrings for all public classes and functions:

```python
def detect_faces(self, frame):
    """
    Detect faces in a frame.

    Args:
        frame: Input image (BGR format from OpenCV)

    Returns:
        List of dictionaries with 'box' and 'confidence' keys
        box format: (x, y, width, height)

    Raises:
        ValueError: If frame is invalid
    """
    pass
```

### Type Hints (Recommended)

```python
from typing import List, Dict, Tuple, Optional

def detect_faces(self, frame: np.ndarray) -> List[Dict[str, any]]:
    pass
```

## Adding New Features

### Adding a New Detection Method

1. **Add method to FaceDetector** (`src/detector.py`):

```python
def _detect_your_method(self, frame):
    """Detect faces using YourMethod."""
    # Implementation
    faces = []
    # ... detection logic ...
    return faces
```

2. **Update initialization**:

```python
def __init__(self, method="mtcnn", ...):
    # ...
    elif method == "your_method":
        self.detector = YourDetector()
```

3. **Update routing**:

```python
def detect_faces(self, frame):
    # ...
    elif self.method == "your_method":
        return self._detect_your_method(frame)
```

4. **Add tests** (`tests/test_detector.py`):

```python
def test_your_method_detection():
    detector = FaceDetector(method="your_method")
    # Test logic
```

5. **Update documentation**:
   - Add to README.md
   - Add to CLAUDE.md
   - Update command-line help

### Adding a New Recognition Method

Similar process for `FaceRecognizer` in `src/recognizer.py`.

### Adding Utility Functions

Place in appropriate module or create new one in `utils/`.

## Testing Guidelines

### Unit Tests

Test individual components in isolation:

```python
def test_detector_initialization():
    """Test detector can be initialized."""
    detector = FaceDetector(method="hog")
    assert detector.method == "hog"

def test_detect_faces_returns_list():
    """Test detect_faces returns a list."""
    detector = FaceDetector(method="hog")
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    faces = detector.detect_faces(frame)
    assert isinstance(faces, list)
```

### Integration Tests

Test component interactions:

```python
def test_detection_and_recognition_pipeline():
    """Test full pipeline from detection to recognition."""
    detector = FaceDetector()
    recognizer = FaceRecognizer()
    # Test logic
```

### Test Data

- Use synthetic test images (avoid committing large files)
- Generate test data programmatically when possible
- Document external test data sources

### Coverage Goals

- Aim for >80% code coverage
- Focus on critical paths
- Don't obsess over 100% coverage

## Performance Guidelines

### Benchmarking

```python
import time

def benchmark_detection(detector, num_frames=100):
    """Benchmark detection speed."""
    start = time.time()
    for _ in range(num_frames):
        detector.detect_faces(test_frame)
    elapsed = time.time() - start
    fps = num_frames / elapsed
    print(f"Detection FPS: {fps:.2f}")
```

### Optimization Tips

1. **Profile first**:
   ```python
   import cProfile
   cProfile.run('detector.detect_faces(frame)')
   ```

2. **Avoid premature optimization**
3. **Measure impact** of changes
4. **Consider trade-offs** (accuracy vs speed)

## Documentation

### Code Comments

```python
# Use comments for "why", not "what"
# Good:
# Skip GPU if not available to avoid CUDA errors
use_gpu = False

# Bad:
# Set use_gpu to False
use_gpu = False
```

### README Updates

Update README.md when:
- Adding new features
- Changing installation process
- Adding new dependencies
- Changing usage patterns

### CLAUDE.md Updates

Update CLAUDE.md when:
- Changing architecture
- Adding new modules
- Modifying key design decisions
- Adding new conventions

## Common Development Tasks

### Adding a Dependency

1. Add to `requirements.txt`
2. Update `setup.py` if it checks for the dependency
3. Document in README.md if it requires special installation
4. Test fresh installation

### Changing Configuration

1. Update `config.py`
2. Update documentation
3. Consider backward compatibility
4. Add migration notes if needed

### Fixing Bugs

1. Write a failing test that reproduces the bug
2. Fix the bug
3. Ensure test passes
4. Add regression test if needed

## Troubleshooting Development Issues

### dlib won't compile

```bash
# Option 1: Use pre-built wheels
pip install dlib-binary

# Option 2: Use conda
conda install -c conda-forge dlib
```

### Tests failing with camera errors

```python
# Mock camera in tests
from unittest.mock import Mock, patch

@patch('cv2.VideoCapture')
def test_camera(mock_camera):
    mock_camera.return_value.read.return_value = (True, test_frame)
    # Test logic
```

### Import errors

```bash
# Ensure src is in Python path
export PYTHONPATH="${PYTHONPATH}:${PWD}"
```

## Release Process

1. **Update version** in `src/__init__.py`
2. **Update CHANGELOG** (if exists)
3. **Run full test suite**
4. **Build and test** in clean environment
5. **Tag release**: `git tag v0.2.0`
6. **Push tags**: `git push --tags`

## Getting Help

- Check existing documentation (README, CLAUDE.md, ARCHITECTURE.md)
- Review existing code for patterns
- Look at similar implementations
- Ask questions in issues/discussions

## Code Review Guidelines

### For Contributors

- Keep PRs focused and small
- Write clear PR descriptions
- Link related issues
- Respond to feedback promptly

### For Reviewers

- Be constructive and respectful
- Suggest alternatives, don't just criticize
- Approve when it's good enough (perfection is the enemy of done)
- Test the changes if possible

## Recognition

Contributors will be acknowledged in:
- Repository README
- Release notes
- Documentation

Thank you for contributing! 🎉
