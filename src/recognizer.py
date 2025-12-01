"""
Face recognition module using pre-trained embeddings.
Supports one-shot and few-shot learning - requires minimal samples per person.
"""
import cv2
import numpy as np
import pickle
import os
from pathlib import Path
import face_recognition
from facenet_pytorch import InceptionResnetV1
import torch
from sklearn.metrics.pairwise import cosine_similarity
import config


class FaceRecognizer:
    """
    Face recognizer using pre-trained embeddings.
    Requires only 1-5 images per person for registration.
    """

    def __init__(self, method="facenet", use_gpu=False):
        """
        Initialize face recognizer.

        Args:
            method: Recognition method ("facenet", "face_recognition")
            use_gpu: Use GPU acceleration if available
        """
        self.method = method
        self.device = torch.device('cuda' if use_gpu and torch.cuda.is_available() else 'cpu')
        self.known_embeddings = []
        self.known_names = []
        self.embeddings_file = os.path.join(config.EMBEDDINGS_DIR, "embeddings.pkl")

        # Initialize the embedding model
        if method == "facenet":
            # Pre-trained FaceNet model (VGGFace2 dataset)
            self.model = InceptionResnetV1(pretrained='vggface2').eval().to(self.device)
        elif method == "face_recognition":
            # Uses dlib's ResNet model (trained on ~3 million faces)
            self.model = None  # Uses face_recognition functions
        else:
            raise ValueError(f"Unknown recognition method: {method}")

        # Load existing embeddings if available
        self.load_embeddings()

    def get_embedding(self, face_image):
        """
        Get face embedding from a face image.

        Args:
            face_image: Cropped face image (BGR format)

        Returns:
            Embedding vector (numpy array)
        """
        if self.method == "facenet":
            return self._get_embedding_facenet(face_image)
        elif self.method == "face_recognition":
            return self._get_embedding_dlib(face_image)

    def _get_embedding_facenet(self, face_image):
        """Get embedding using FaceNet."""
        # Preprocess image
        face_rgb = cv2.cvtColor(face_image, cv2.COLOR_BGR2RGB)
        face_resized = cv2.resize(face_rgb, (160, 160))
        face_tensor = torch.from_numpy(face_resized).permute(2, 0, 1).float()
        face_tensor = (face_tensor - 127.5) / 128.0
        face_tensor = face_tensor.unsqueeze(0).to(self.device)

        # Get embedding
        with torch.no_grad():
            embedding = self.model(face_tensor)

        return embedding.cpu().numpy().flatten()

    def _get_embedding_dlib(self, face_image):
        """Get embedding using face_recognition (dlib)."""
        rgb_image = cv2.cvtColor(face_image, cv2.COLOR_BGR2RGB)
        encodings = face_recognition.face_encodings(rgb_image)

        if len(encodings) > 0:
            return encodings[0]
        return None

    def register_person(self, name, face_images):
        """
        Register a new person with one or more face images.

        Args:
            name: Person's name
            face_images: List of cropped face images or single image

        Returns:
            Success status
        """
        if not isinstance(face_images, list):
            face_images = [face_images]

        embeddings = []
        for face_image in face_images:
            embedding = self.get_embedding(face_image)
            if embedding is not None:
                embeddings.append(embedding)

        if not embeddings:
            return False

        # Average embeddings for better representation
        avg_embedding = np.mean(embeddings, axis=0)

        self.known_embeddings.append(avg_embedding)
        self.known_names.append(name)

        # Save embeddings
        self.save_embeddings()

        return True

    def register_from_directory(self, name, directory_path):
        """
        Register a person from a directory of their images.

        Args:
            name: Person's name
            directory_path: Path to directory containing person's images

        Returns:
            Number of images successfully processed
        """
        directory = Path(directory_path)
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}
        face_images = []

        for img_path in directory.iterdir():
            if img_path.suffix.lower() in image_extensions:
                img = cv2.imread(str(img_path))
                if img is not None:
                    face_images.append(img)

        if face_images:
            self.register_person(name, face_images)
            return len(face_images)

        return 0

    def recognize_face(self, face_image, threshold=None):
        """
        Recognize a face from an image.

        Args:
            face_image: Cropped face image
            threshold: Similarity threshold (uses config default if None)

        Returns:
            Tuple of (name, confidence) or ("Unknown", 0.0)
        """
        if not self.known_embeddings:
            return "Unknown", 0.0

        if threshold is None:
            threshold = config.RECOGNITION_THRESHOLD

        # Get embedding for input face
        query_embedding = self.get_embedding(face_image)
        if query_embedding is None:
            return "Unknown", 0.0

        # Compare with known embeddings
        query_embedding = query_embedding.reshape(1, -1)
        known_embeddings = np.array(self.known_embeddings)

        # Calculate similarities
        similarities = cosine_similarity(query_embedding, known_embeddings)[0]

        # Find best match
        max_similarity = np.max(similarities)
        best_match_idx = np.argmax(similarities)

        # Check if similarity exceeds threshold
        if max_similarity >= threshold:
            return self.known_names[best_match_idx], float(max_similarity)

        return "Unknown", float(max_similarity)

    def save_embeddings(self):
        """Save embeddings to disk."""
        data = {
            'embeddings': self.known_embeddings,
            'names': self.known_names
        }
        with open(self.embeddings_file, 'wb') as f:
            pickle.dump(data, f)

    def load_embeddings(self):
        """Load embeddings from disk."""
        if os.path.exists(self.embeddings_file):
            try:
                with open(self.embeddings_file, 'rb') as f:
                    data = pickle.load(f)
                self.known_embeddings = data['embeddings']
                self.known_names = data['names']
                print(f"Loaded {len(self.known_names)} known faces")
            except Exception as e:
                print(f"Error loading embeddings: {e}")

    def remove_person(self, name):
        """
        Remove a person from the known faces.

        Args:
            name: Person's name to remove

        Returns:
            Success status
        """
        if name in self.known_names:
            idx = self.known_names.index(name)
            del self.known_embeddings[idx]
            del self.known_names[idx]
            self.save_embeddings()
            return True
        return False

    def get_registered_names(self):
        """Get list of all registered names."""
        return list(set(self.known_names))

    def clear_all(self):
        """Clear all registered faces."""
        self.known_embeddings = []
        self.known_names = []
        self.save_embeddings()
