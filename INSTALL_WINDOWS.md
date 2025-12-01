# Windows Installation Guide

Complete guide for installing the face detection system on Windows.

## The Problem

On Windows, some packages (like numpy, dlib) try to compile from source but fail because they can't find a C/C++ compiler. This guide shows you how to install everything correctly.

## Recommended: Use Conda (Easiest)

Conda provides pre-built packages that don't require compilation.

### Step 1: Install Miniconda/Anaconda

If you don't have it already:
- Download from: https://docs.conda.io/en/latest/miniconda.html
- Install and restart your terminal

### Step 2: Create Environment

```bash
# Create new environment with Python 3.10
conda create -n facerecog python=3.10
conda activate facerecog
```

### Step 3: Install Dependencies via Conda

```bash
# Install core packages from conda-forge
conda install -c conda-forge opencv numpy pillow scipy scikit-learn

# Install dlib (this is the tricky one on Windows)
conda install -c conda-forge dlib

# Install PyTorch (choose CPU or GPU version)
# For CPU:
conda install pytorch torchvision cpuonly -c pytorch

# For GPU (if you have NVIDIA GPU with CUDA):
conda install pytorch torchvision pytorch-cuda=11.8 -c pytorch -c nvidia

# Install remaining packages via pip
pip install face-recognition
pip install mtcnn
pip install facenet-pytorch
pip install imutils
```

### Step 4: Install Development Tools (Optional)

```bash
pip install pytest black flake8
```

### Step 5: Verify Installation

```bash
python -c "import cv2; import numpy; import dlib; import torch; print('Success!')"
```

## Alternative: Use Pip with Pre-built Wheels

If you prefer pip, use these specific versions with pre-built wheels:

### Step 1: Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate
```

### Step 2: Upgrade pip

```bash
python -m pip install --upgrade pip
```

### Step 3: Install Specific Versions

```bash
# Install these in order:
pip install numpy==1.24.3
pip install opencv-python==4.8.1.78
pip install pillow==10.0.1

# Install PyTorch (CPU version - smaller download)
pip install torch==2.1.0 torchvision==0.16.0 --index-url https://download.pytorch.org/whl/cpu

# Install other packages
pip install scipy==1.11.4
pip install scikit-learn==1.3.2
pip install imutils==0.5.4
pip install mtcnn==0.1.1
pip install facenet-pytorch==2.5.3

# For dlib - use pre-built wheel
pip install dlib-binary

# Finally install face-recognition
pip install face-recognition==1.3.0
```

## If You Get Compiler Errors

If you see errors about missing compilers (`cl`, `gcc`, etc.):

### Option 1: Use conda instead (recommended)
Follow the conda instructions above.

### Option 2: Install pre-built wheels
For packages that fail, search for pre-built wheels:
```bash
# Example for dlib:
pip install dlib-binary
```

### Option 3: Install Visual Studio Build Tools
1. Download: https://visualstudio.microsoft.com/downloads/
2. Install "Build Tools for Visual Studio 2022"
3. Select "Desktop development with C++"
4. Restart terminal and try again

## Quick Test After Installation

Create a test file `test_install.py`:

```python
import sys

packages = {
    'opencv-python': 'cv2',
    'numpy': 'numpy',
    'pillow': 'PIL',
    'torch': 'torch',
    'torchvision': 'torchvision',
    'face-recognition': 'face_recognition',
    'mtcnn': 'mtcnn',
    'facenet-pytorch': 'facenet_pytorch',
    'scikit-learn': 'sklearn',
    'scipy': 'scipy',
    'imutils': 'imutils',
}

print("Testing imports...")
print("-" * 50)

all_ok = True
for package, module in packages.items():
    try:
        __import__(module)
        print(f"✓ {package}")
    except ImportError as e:
        print(f"✗ {package} - {e}")
        all_ok = False

print("-" * 50)
if all_ok:
    print("\n✅ All packages installed successfully!")
else:
    print("\n❌ Some packages failed to import")
```

Run it:
```bash
python test_install.py
```

## Troubleshooting

### "No module named 'dlib'"

**Solution:**
```bash
# Option 1: Use conda
conda install -c conda-forge dlib

# Option 2: Use pre-built binary
pip uninstall dlib
pip install dlib-binary

# Option 3: Install from unofficial wheels
# Visit: https://github.com/jloh02/dlib/releases
# Download the .whl file for your Python version
pip install path\to\downloaded\dlib-19.24.0-cp310-cp310-win_amd64.whl
```

### "No module named 'cv2'" or OpenCV issues

**Solution:**
```bash
pip uninstall opencv-python opencv-python-headless
pip install opencv-python==4.8.1.78
```

### PyTorch CUDA errors

**Solution:**
```bash
# Uninstall existing PyTorch
pip uninstall torch torchvision

# Install CPU version (works everywhere)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# Or for CUDA 11.8
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### "numpy.dtype size changed" warning

**Solution:**
```bash
pip install --upgrade numpy
# Or use specific version:
pip install numpy==1.24.3
```

### Import errors after installation

**Solution:**
```bash
# Clear pip cache and reinstall
pip cache purge
pip uninstall -y numpy scipy scikit-learn
pip install numpy==1.24.3 scipy==1.11.4 scikit-learn==1.3.2
```

## Recommended Installation Method

**For Windows, I recommend:**

```bash
# 1. Install Miniconda
# Download from: https://docs.conda.io/en/latest/miniconda.html

# 2. Create environment
conda create -n facerecog python=3.10
conda activate facerecog

# 3. Install everything via conda
conda install -c conda-forge opencv numpy pillow scipy scikit-learn dlib
conda install pytorch torchvision cpuonly -c pytorch

# 4. Install remaining with pip
pip install face-recognition mtcnn facenet-pytorch imutils

# 5. Test
python test_install.py
```

This avoids all compilation issues!

## After Installation

Once everything is installed:

```bash
# Test face detection
python main.py --mode detect

# If camera doesn't work, try different index in config.py:
# CAMERA_INDEX = 1  # or 2
```

## GPU Support (Optional)

If you have an NVIDIA GPU:

1. **Install CUDA Toolkit**
   - Download from: https://developer.nvidia.com/cuda-downloads
   - Install CUDA 11.8 or 12.1

2. **Install cuDNN**
   - Download from: https://developer.nvidia.com/cudnn
   - Follow installation instructions

3. **Install PyTorch with CUDA**
   ```bash
   # For CUDA 11.8
   conda install pytorch torchvision pytorch-cuda=11.8 -c pytorch -c nvidia

   # Or with pip
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
   ```

4. **Verify GPU**
   ```python
   import torch
   print(torch.cuda.is_available())  # Should print True
   ```

5. **Use GPU in application**
   ```bash
   python main.py --mode recognize --gpu
   ```

## Summary

**Easiest path for Windows:**
1. Install Miniconda
2. Use conda for most packages (especially dlib)
3. Use pip only for packages not in conda
4. Test with `test_install.py`
5. Run `python main.py --mode detect`

Good luck! 🚀
