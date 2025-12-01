"""
Basic usage examples for the face detection and recognition system.
Demonstrates how to use the core components programmatically.
"""
import sys
import os
import cv2

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.detector import FaceDetector
from src.recognizer import FaceRecognizer
from src.camera import Camera


def example_1_basic_detection():
    """Example 1: Basic face detection on a single image."""
    print("\n" + "="*60)
    print("Example 1: Basic Face Detection")
    print("="*60)

    # Initialize detector
    detector = FaceDetector(method="mtcnn", confidence_threshold=0.7)

    # Load an image
    image_path = "path/to/your/image.jpg"  # Replace with your image
    if not os.path.exists(image_path):
        print(f"Image not found: {image_path}")
        print("Please provide a valid image path")
        return

    image = cv2.imread(image_path)

    # Detect faces
    faces = detector.detect_faces(image)

    print(f"\nDetected {len(faces)} face(s)")

    for i, face in enumerate(faces, 1):
        x, y, w, h = face['box']
        confidence = face['confidence']
        print(f"  Face {i}: Box=({x}, {y}, {w}, {h}), Confidence={confidence:.2f}")

    # Draw detections
    annotated = detector.draw_detections(image, faces)

    # Display result
    cv2.imshow("Detections", annotated)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


def example_2_realtime_detection():
    """Example 2: Real-time face detection from webcam."""
    print("\n" + "="*60)
    print("Example 2: Real-time Face Detection")
    print("="*60)
    print("Press 'q' to quit\n")

    # Initialize components
    detector = FaceDetector(method="mtcnn")
    camera = Camera()

    with camera:
        while True:
            ret, frame = camera.read()
            if not ret:
                break

            # Detect faces
            faces = detector.detect_faces(frame)

            # Draw results
            annotated = detector.draw_detections(frame, faces)

            # Display
            cv2.imshow("Real-time Detection", annotated)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    cv2.destroyAllWindows()


def example_3_register_and_recognize():
    """Example 3: Register a face and recognize it."""
    print("\n" + "="*60)
    print("Example 3: Face Registration and Recognition")
    print("="*60)

    # Initialize recognizer
    recognizer = FaceRecognizer(method="facenet")

    # Register a person from image
    image_path = "path/to/person/image.jpg"  # Replace with your image
    if not os.path.exists(image_path):
        print(f"Image not found: {image_path}")
        print("Please provide a valid image path")
        return

    person_image = cv2.imread(image_path)

    # Register the person
    name = "John Doe"
    success = recognizer.register_person(name, person_image)

    if success:
        print(f"✓ Successfully registered {name}")
    else:
        print(f"✗ Failed to register {name}")
        return

    # Now recognize from webcam
    print("\nStarting recognition... Press 'q' to quit")

    detector = FaceDetector(method="mtcnn")
    camera = Camera()

    with camera:
        while True:
            ret, frame = camera.read()
            if not ret:
                break

            # Detect faces
            faces = detector.detect_faces(frame)

            # Recognize each face
            for face in faces:
                x, y, w, h = face['box']
                face_img = frame[y:y+h, x:x+w]

                if face_img.size > 0:
                    # Recognize
                    recognized_name, confidence = recognizer.recognize_face(face_img)

                    # Draw result
                    color = (0, 255, 0) if recognized_name != "Unknown" else (0, 0, 255)
                    cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                    cv2.putText(frame, f"{recognized_name} ({confidence:.2f})",
                              (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

            cv2.imshow("Recognition", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    cv2.destroyAllWindows()


def example_4_batch_registration():
    """Example 4: Register multiple people from directories."""
    print("\n" + "="*60)
    print("Example 4: Batch Registration")
    print("="*60)

    recognizer = FaceRecognizer(method="facenet")

    # Register multiple people
    people = {
        "John Doe": "data/known_faces/john",
        "Jane Smith": "data/known_faces/jane",
    }

    for name, directory in people.items():
        if os.path.isdir(directory):
            num_images = recognizer.register_from_directory(name, directory)
            print(f"✓ Registered {name} with {num_images} images")
        else:
            print(f"✗ Directory not found: {directory}")

    # Show registered people
    registered = recognizer.get_registered_names()
    print(f"\nTotal registered people: {len(registered)}")
    for name in registered:
        print(f"  - {name}")


def example_5_custom_configuration():
    """Example 5: Using custom configuration."""
    print("\n" + "="*60)
    print("Example 5: Custom Configuration")
    print("="*60)

    # Create detector with custom settings
    detector = FaceDetector(
        method="hog",  # Faster method for CPU
        confidence_threshold=0.8,  # Higher threshold
        use_gpu=False
    )

    # Create recognizer with custom settings
    recognizer = FaceRecognizer(
        method="face_recognition",  # Alternative method
        use_gpu=False
    )

    print("✓ Components initialized with custom configuration")
    print(f"  Detection method: {detector.method}")
    print(f"  Recognition method: {recognizer.method}")
    print(f"  Confidence threshold: {detector.confidence_threshold}")


def example_6_save_and_load_embeddings():
    """Example 6: Save and load face embeddings."""
    print("\n" + "="*60)
    print("Example 6: Embedding Persistence")
    print("="*60)

    # Create recognizer and register a face
    recognizer = FaceRecognizer(method="facenet")

    # Embeddings are automatically saved after registration
    # Let's load existing embeddings
    recognizer.load_embeddings()

    registered = recognizer.get_registered_names()
    print(f"Loaded {len(registered)} registered faces:")
    for name in registered:
        print(f"  - {name}")

    # You can also manually save
    # recognizer.save_embeddings()


def main():
    """Run examples."""
    print("\n" + "="*60)
    print("Face Recognition System - Usage Examples")
    print("="*60)
    print("\nAvailable examples:")
    print("  1. Basic face detection on image")
    print("  2. Real-time face detection")
    print("  3. Register and recognize faces")
    print("  4. Batch registration from directories")
    print("  5. Custom configuration")
    print("  6. Save and load embeddings")
    print("\n  0. Run all examples")
    print("  q. Quit")

    while True:
        choice = input("\nSelect example (0-6, q): ").strip()

        if choice == 'q':
            break
        elif choice == '1':
            example_1_basic_detection()
        elif choice == '2':
            example_2_realtime_detection()
        elif choice == '3':
            example_3_register_and_recognize()
        elif choice == '4':
            example_4_batch_registration()
        elif choice == '5':
            example_5_custom_configuration()
        elif choice == '6':
            example_6_save_and_load_embeddings()
        elif choice == '0':
            # Note: Skipping examples 1-3 which require user images
            example_4_batch_registration()
            example_5_custom_configuration()
            example_6_save_and_load_embeddings()
            break
        else:
            print("Invalid choice")


if __name__ == "__main__":
    main()
