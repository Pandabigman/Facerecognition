"""
Utility script to capture face samples from webcam for registration.
This makes it easy to register yourself without external images.
"""
import cv2
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.detector import FaceDetector
from src.camera import Camera
import config


def capture_samples(name, num_samples=5, output_dir=None):
    """
    Capture face samples from webcam for registration.

    Args:
        name: Person's name
        num_samples: Number of samples to capture
        output_dir: Output directory (uses config default if None)
    """
    if output_dir is None:
        output_dir = os.path.join(config.KNOWN_FACES_DIR, name.replace(" ", "_").lower())

    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    print(f"\nCapturing {num_samples} samples for '{name}'")
    print(f"Output directory: {output_dir}")
    print("\nInstructions:")
    print("- Position your face in the frame")
    print("- Press SPACE to capture a sample")
    print("- Try different angles and expressions")
    print("- Press 'q' to quit early")
    print("\nStarting camera...\n")

    detector = FaceDetector(method="mtcnn", confidence_threshold=0.9)
    camera = Camera()

    captured_count = 0

    with camera:
        while captured_count < num_samples:
            ret, frame = camera.read()
            if not ret:
                print("Failed to read frame")
                break

            # Detect faces
            faces = detector.detect_faces(frame)

            # Draw detections
            display_frame = frame.copy()

            if faces:
                # Use the largest face (closest to camera)
                faces.sort(key=lambda x: x['box'][2] * x['box'][3], reverse=True)
                face = faces[0]
                x, y, w, h = face['box']

                # Draw green box if good detection
                color = (0, 255, 0) if face['confidence'] > 0.9 else (0, 165, 255)
                cv2.rectangle(display_frame, (x, y), (x + w, y + h), color, 2)

                # Show confidence
                label = f"Confidence: {face['confidence']:.2f}"
                cv2.putText(display_frame, label, (x, y - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

            # Show capture count
            status_text = f"Captured: {captured_count}/{num_samples}"
            cv2.putText(display_frame, status_text, (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            instruction_text = "Press SPACE to capture, Q to quit"
            cv2.putText(display_frame, instruction_text, (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

            cv2.imshow("Capture Samples", display_frame)

            key = cv2.waitKey(1) & 0xFF

            # Capture on SPACE
            if key == ord(' '):
                if faces and faces[0]['confidence'] > 0.9:
                    # Save the face region
                    face = faces[0]
                    x, y, w, h = face['box']

                    # Add margin
                    margin = int(0.2 * w)
                    x1 = max(0, x - margin)
                    y1 = max(0, y - margin)
                    x2 = min(frame.shape[1], x + w + margin)
                    y2 = min(frame.shape[0], y + h + margin)

                    face_img = frame[y1:y2, x1:x2]

                    # Save image
                    filename = f"{name.replace(' ', '_')}_{captured_count + 1}.jpg"
                    filepath = os.path.join(output_dir, filename)
                    cv2.imwrite(filepath, face_img)

                    captured_count += 1
                    print(f"Captured sample {captured_count}/{num_samples}")
                else:
                    print("No good face detected. Please try again.")

            # Quit on 'q'
            elif key == ord('q'):
                print("\nCapture cancelled")
                break

    cv2.destroyAllWindows()

    if captured_count > 0:
        print(f"\n✓ Successfully captured {captured_count} samples")
        print(f"Directory: {output_dir}")
        print(f"\nNext step: Run registration with:")
        print(f'python main.py --mode register --name "{name}" --images "{output_dir}"')
    else:
        print("\nNo samples captured")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Capture face samples from webcam")
    parser.add_argument("--name", type=str, required=True, help="Person's name")
    parser.add_argument("--num-samples", type=int, default=5,
                       help="Number of samples to capture (default: 5)")
    parser.add_argument("--output-dir", type=str, default=None,
                       help="Output directory (default: data/known_faces/[name])")

    args = parser.parse_args()

    capture_samples(args.name, args.num_samples, args.output_dir)
