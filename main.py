"""
Real-time Face Detection and Recognition System
Main application entry point.
"""
import cv2
import argparse
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.detector import FaceDetector
from src.recognizer import FaceRecognizer
from src.camera import Camera, FPSCounter
import config


class FaceRecognitionApp:
    """
    Main application for real-time face detection and recognition.
    """

    def __init__(self, detection_method="mtcnn", recognition_method="facenet", use_gpu=False):
        """
        Initialize the application.

        Args:
            detection_method: Face detection method
            recognition_method: Face recognition method
            use_gpu: Use GPU acceleration
        """
        print("Initializing Face Recognition System...")
        self.detector = FaceDetector(
            method=detection_method,
            confidence_threshold=config.DETECTION_CONFIDENCE,
            use_gpu=use_gpu
        )
        self.recognizer = FaceRecognizer(
            method=recognition_method,
            use_gpu=use_gpu
        )
        self.camera = Camera(
            camera_index=config.CAMERA_INDEX,
            width=config.FRAME_WIDTH,
            height=config.FRAME_HEIGHT
        )
        self.fps_counter = FPSCounter()
        self.frame_count = 0

    def run_detection_only(self):
        """Run face detection without recognition."""
        print("\nStarting face detection mode...")
        print("Press 'q' to quit")

        with self.camera as cam:
            while True:
                ret, frame = cam.read()
                if not ret:
                    print("Failed to read frame")
                    break

                # Process every Nth frame for performance
                if self.frame_count % (config.SKIP_FRAMES + 1) == 0:
                    # Detect faces
                    faces = self.detector.detect_faces(frame)

                    # Draw detections
                    frame = self.detector.draw_detections(
                        frame,
                        faces,
                        show_confidence=config.SHOW_CONFIDENCE
                    )

                    # Update FPS
                    self.fps_counter.update()

                # Display FPS
                if config.SHOW_FPS:
                    fps = self.fps_counter.get_fps()
                    cv2.putText(
                        frame,
                        f"FPS: {fps:.1f}",
                        (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        config.COLOR_TEXT,
                        2
                    )

                # Show frame
                cv2.imshow("Face Detection", frame)

                self.frame_count += 1

                # Check for quit
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

        cv2.destroyAllWindows()

    def run_recognition(self):
        """Run face detection and recognition."""
        print("\nStarting face recognition mode...")
        print(f"Registered faces: {len(self.recognizer.get_registered_names())}")
        print("Press 'q' to quit")

        with self.camera as cam:
            while True:
                ret, frame = cam.read()
                if not ret:
                    print("Failed to read frame")
                    break

                # Process every Nth frame for performance
                if self.frame_count % (config.SKIP_FRAMES + 1) == 0:
                    # Detect faces
                    faces = self.detector.detect_faces(frame)

                    # Recognize each face
                    for face in faces:
                        x, y, w, h = face['box']

                        # Extract face region
                        face_img = frame[y:y + h, x:x + w]

                        if face_img.size > 0:
                            # Recognize face
                            name, confidence = self.recognizer.recognize_face(face_img)

                            # Determine color based on recognition
                            color = config.COLOR_KNOWN if name != "Unknown" else config.COLOR_UNKNOWN

                            # Draw bounding box
                            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)

                            # Draw label
                            label = f"{name}"
                            if config.SHOW_CONFIDENCE:
                                label += f" ({confidence:.2f})"

                            cv2.putText(
                                frame,
                                label,
                                (x, y - 10),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.6,
                                color,
                                2
                            )

                    # Update FPS
                    self.fps_counter.update()

                # Display FPS
                if config.SHOW_FPS:
                    fps = self.fps_counter.get_fps()
                    cv2.putText(
                        frame,
                        f"FPS: {fps:.1f}",
                        (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        config.COLOR_TEXT,
                        2
                    )

                # Show frame
                cv2.imshow("Face Recognition", frame)

                self.frame_count += 1

                # Check for quit
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

        cv2.destroyAllWindows()


def register_face_from_images(name, image_dir):
    """
    Register a person from a directory of images.

    Args:
        name: Person's name
        image_dir: Directory containing person's images
    """
    recognizer = FaceRecognizer(method=config.RECOGNITION_METHOD, use_gpu=config.USE_GPU)
    num_images = recognizer.register_from_directory(name, image_dir)

    if num_images > 0:
        print(f"Successfully registered '{name}' with {num_images} images")
    else:
        print(f"Failed to register '{name}' - no valid images found")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Real-time Face Detection and Recognition")
    parser.add_argument(
        "--mode",
        choices=["detect", "recognize", "register"],
        default="detect",
        help="Operation mode"
    )
    parser.add_argument(
        "--detection-method",
        choices=["hog", "cnn", "mtcnn", "facenet"],
        default=config.DETECTION_METHOD,
        help="Face detection method"
    )
    parser.add_argument(
        "--recognition-method",
        choices=["facenet", "face_recognition"],
        default=config.RECOGNITION_METHOD,
        help="Face recognition method"
    )
    parser.add_argument(
        "--gpu",
        action="store_true",
        default=config.USE_GPU,
        help="Use GPU acceleration"
    )
    parser.add_argument(
        "--name",
        type=str,
        help="Name of person to register (used with --mode register)"
    )
    parser.add_argument(
        "--images",
        type=str,
        help="Directory containing images for registration"
    )

    args = parser.parse_args()

    # Registration mode
    if args.mode == "register":
        if not args.name or not args.images:
            print("Error: --name and --images are required for registration mode")
            sys.exit(1)

        if not os.path.isdir(args.images):
            print(f"Error: Directory '{args.images}' not found")
            sys.exit(1)

        register_face_from_images(args.name, args.images)
        return

    # Detection/Recognition mode
    app = FaceRecognitionApp(
        detection_method=args.detection_method,
        recognition_method=args.recognition_method,
        use_gpu=args.gpu
    )

    if args.mode == "detect":
        app.run_detection_only()
    elif args.mode == "recognize":
        app.run_recognition()


if __name__ == "__main__":
    main()
