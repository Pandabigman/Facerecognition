"""
Setup script for the face recognition system.
Helps with initial configuration and dependency verification.
"""
import os
import sys
import subprocess


def check_python_version():
    """Check if Python version is compatible."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ required")
        print(f"Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
    return True


def check_cmake():
    """Check if CMake is installed (required for dlib)."""
    try:
        result = subprocess.run(['cmake', '--version'],
                              capture_output=True, text=True)
        if result.returncode == 0:
            version = result.stdout.split('\n')[0]
            print(f"✓ {version}")
            return True
    except FileNotFoundError:
        print("⚠ CMake not found (required for dlib installation)")
        print("  Install from: https://cmake.org/download/")
        return False


def install_dependencies():
    """Install required Python packages."""
    print("\n📦 Installing dependencies...")
    print("This may take several minutes...\n")

    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("\n✓ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Failed to install dependencies: {e}")
        print("\nIf dlib installation failed, try:")
        print("  pip install dlib-binary")
        print("  or use conda: conda install -c conda-forge dlib")
        return False


def create_directories():
    """Create necessary directories."""
    print("\n📁 Creating directories...")

    directories = [
        'data',
        'data/known_faces',
        'data/unknown_faces',
        'data/embeddings',
        'models',
        'output'
    ]

    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ {directory}/")

    return True


def test_imports():
    """Test if key packages can be imported."""
    print("\n🔍 Testing imports...")

    packages = [
        ('cv2', 'opencv-python'),
        ('face_recognition', 'face-recognition'),
        ('mtcnn', 'mtcnn'),
        ('torch', 'torch'),
        ('facenet_pytorch', 'facenet-pytorch'),
    ]

    all_ok = True
    for module, package in packages:
        try:
            __import__(module)
            print(f"✓ {package}")
        except ImportError:
            print(f"❌ {package} - import failed")
            all_ok = False

    return all_ok


def check_camera():
    """Test if camera is accessible."""
    print("\n📷 Testing camera access...")

    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            ret, frame = cap.read()
            cap.release()
            if ret:
                print("✓ Camera is accessible")
                return True
            else:
                print("⚠ Camera opened but failed to read frame")
                return False
        else:
            print("⚠ Failed to open camera")
            print("  Try different camera index in config.py (CAMERA_INDEX = 1 or 2)")
            return False
    except Exception as e:
        print(f"⚠ Camera test failed: {e}")
        return False


def print_next_steps():
    """Print next steps for the user."""
    print("\n" + "="*60)
    print("🎉 Setup complete!")
    print("="*60)
    print("\n📋 Next Steps:\n")
    print("1. Test face detection (no setup required):")
    print("   python main.py --mode detect\n")
    print("2. Capture your face samples:")
    print("   python utils/capture_samples.py --name \"Your Name\"\n")
    print("3. Register yourself:")
    print("   python main.py --mode register --name \"Your Name\" --images \"data/known_faces/your_name\"\n")
    print("4. Run face recognition:")
    print("   python main.py --mode recognize\n")
    print("📖 See README.md for more information")
    print("="*60)


def main():
    """Main setup function."""
    print("="*60)
    print("Face Recognition System - Setup")
    print("="*60)
    print("\n🔧 Checking system requirements...\n")

    # Check Python version
    if not check_python_version():
        sys.exit(1)

    # Check CMake
    cmake_ok = check_cmake()

    # Create directories
    create_directories()

    # Ask user if they want to install dependencies
    print("\n" + "-"*60)
    response = input("\nInstall dependencies now? (y/n): ").lower().strip()

    if response == 'y':
        if install_dependencies():
            test_imports()
            check_camera()
            print_next_steps()
        else:
            print("\n⚠ Setup incomplete - fix dependency installation and run again")
    else:
        print("\nSkipping dependency installation.")
        print("Install manually with: pip install -r requirements.txt")
        print_next_steps()


if __name__ == "__main__":
    main()
