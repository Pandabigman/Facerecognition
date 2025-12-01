"""
Test script to verify all dependencies are installed correctly.
Run this after installation to check if everything works.
"""
import sys

def test_imports():
    """Test if all required packages can be imported."""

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

    print("\n" + "="*60)
    print("Testing Package Imports")
    print("="*60 + "\n")

    all_ok = True
    failed_packages = []

    for package, module in packages.items():
        try:
            mod = __import__(module)
            version = getattr(mod, '__version__', 'unknown')
            print(f"✓ {package:20s} (version: {version})")
        except ImportError as e:
            print(f"✗ {package:20s} - FAILED: {str(e)[:40]}")
            all_ok = False
            failed_packages.append(package)

    print("\n" + "="*60)

    if all_ok:
        print("✅ SUCCESS: All packages installed correctly!")
        print("="*60)

        # Test PyTorch CUDA
        try:
            import torch
            if torch.cuda.is_available():
                print(f"\n🎮 GPU Available: {torch.cuda.get_device_name(0)}")
            else:
                print("\n💻 Running on CPU (no GPU detected)")
        except:
            pass

        print("\n🚀 You can now run:")
        print("   python main.py --mode detect")

    else:
        print("❌ FAILED: Some packages are missing")
        print("="*60)
        print("\nFailed packages:")
        for pkg in failed_packages:
            print(f"  - {pkg}")

        print("\n📖 See INSTALL_WINDOWS.md for installation help")
        print("\nQuick fixes:")

        if 'face-recognition' in failed_packages or any('dlib' in str(p).lower() for p in failed_packages):
            print("\nFor dlib issues:")
            print("  conda install -c conda-forge dlib")
            print("  OR")
            print("  pip install dlib-binary")

        if any(p in failed_packages for p in ['numpy', 'scipy', 'scikit-learn']):
            print("\nFor numpy/scipy issues:")
            print("  pip install numpy==1.24.3 scipy==1.11.4 scikit-learn==1.3.2")

        sys.exit(1)


def test_camera():
    """Test if camera is accessible."""
    print("\n" + "="*60)
    print("Testing Camera Access")
    print("="*60 + "\n")

    try:
        import cv2
        cap = cv2.VideoCapture(0)

        if cap.isOpened():
            ret, frame = cap.read()
            cap.release()

            if ret:
                print("✓ Camera is accessible")
                print(f"  Frame shape: {frame.shape}")
            else:
                print("⚠ Camera opened but failed to read frame")
        else:
            print("⚠ Failed to open camera (index 0)")
            print("  Try changing CAMERA_INDEX in config.py to 1 or 2")
    except Exception as e:
        print(f"⚠ Camera test failed: {e}")


def test_models():
    """Test if models can be loaded."""
    print("\n" + "="*60)
    print("Testing Model Loading")
    print("="*60 + "\n")

    try:
        from mtcnn import MTCNN
        detector = MTCNN()
        print("✓ MTCNN detector loaded")
    except Exception as e:
        print(f"✗ MTCNN failed: {e}")

    try:
        from facenet_pytorch import InceptionResnetV1
        model = InceptionResnetV1(pretrained='vggface2')
        print("✓ FaceNet model loaded")
    except Exception as e:
        print(f"⚠ FaceNet loading (may download on first use): {e}")

    try:
        import face_recognition
        print("✓ face_recognition library ready")
    except Exception as e:
        print(f"✗ face_recognition failed: {e}")


if __name__ == "__main__":
    test_imports()
    test_camera()
    test_models()

    print("\n" + "="*60)
    print("Installation Test Complete")
    print("="*60 + "\n")
