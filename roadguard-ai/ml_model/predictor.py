import cv2
import numpy as np
from PIL import Image
import os

# Try to import PyTorch, but provide fallback if not available
try:
    import torch
    from torchvision import transforms
    PYTORCH_AVAILABLE = True
except ImportError:
    PYTORCH_AVAILABLE = False
    print("Warning: PyTorch not available. Using mock predictions.")


class RoadDamagePredictor:
    """
    Predictor class for road damage detection.

    Loads pre-trained model and provides inference on images.
    """

    DAMAGE_CLASSES = [
        "Normal Road",
        "Crack",
        "Pothole",
        "Severe Damage"
    ]

    SEVERITY_SCORES = {
        "Normal Road": 0,
        "Crack": 2,
        "Pothole": 7,
        "Severe Damage": 10
    }

    def __init__(self, model_path="road_damage_model.pth"):
        """
        Initialize the predictor.

        Args:
            model_path: Path to saved model weights
        """
        if PYTORCH_AVAILABLE:
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            # Import here to avoid error if PyTorch not available
            from road_damage_cnn import RoadDamageCNN
            self.model = RoadDamageCNN().to(self.device)

            if os.path.exists(model_path):
                self.model.load_state_dict(torch.load(model_path, map_location=self.device))
                print(f"Model loaded from {model_path}")
            else:
                print(f"Warning: Model file {model_path} not found. Using untrained model.")

            self.model.eval()
            self.transform = transforms.Compose([
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(
                    mean=[0.485, 0.456, 0.406],
                    std=[0.229, 0.224, 0.225]
                )
            ])
        else:
            print("Using mock predictor (PyTorch not available)")
            self.model = None

    def predict_from_file(self, image_path):
        """
        Predict damage type from image file.

        Args:
            image_path: Path to image file

        Returns:
            Dictionary with prediction results
        """
        image = Image.open(image_path).convert('RGB')
        return self.predict_from_PIL(image)

    def predict_from_opencv(self, cv_image):
        """
        Predict damage type from OpenCV image.

        Args:
            cv_image: OpenCV image (BGR format)

        Returns:
            Dictionary with prediction results
        """
        # Convert BGR to RGB
        rgb_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
        image = Image.fromarray(rgb_image)
        return self.predict_from_PIL(image)

    def predict_from_PIL(self, image):
        """
        Predict damage type from PIL Image.

        Args:
            image: PIL Image object

        Returns:
            Dictionary with prediction results
        """
        if PYTORCH_AVAILABLE and self.model is not None:
            # Preprocess
            image_tensor = self.transform(image).unsqueeze(0).to(self.device)

            # Predict
            with torch.no_grad():
                outputs = self.model(image_tensor)
                probabilities = torch.softmax(outputs, dim=1)
                confidence, predicted_idx = torch.max(probabilities, 1)

            damage_type = self.DAMAGE_CLASSES[predicted_idx.item()]
            confidence_score = confidence.item()
            severity = self.SEVERITY_SCORES[damage_type]

            return {
                "damage_type": damage_type,
                "confidence": round(confidence_score, 4),
                "severity_score": severity,
                "probabilities": {
                    self.DAMAGE_CLASSES[i]: round(prob.item(), 4)
                    for i, prob in enumerate(probabilities[0])
                }
            }
        else:
            # Mock prediction for demo purposes
            import random
            damage_type = random.choice(self.DAMAGE_CLASSES)
            confidence = random.uniform(0.7, 0.95)
            severity = self.SEVERITY_SCORES[damage_type]

            # Generate mock probabilities
            probs = [random.uniform(0.01, 0.3) for _ in self.DAMAGE_CLASSES]
            total = sum(probs)
            probs = [p/total for p in probs]
            max_idx = self.DAMAGE_CLASSES.index(damage_type)
            probs[max_idx] = confidence
            remaining = 1 - confidence
            other_probs = [remaining / (len(probs) - 1) for _ in probs]
            other_probs[max_idx] = confidence
            probs = other_probs

            return {
                "damage_type": damage_type,
                "confidence": round(confidence, 4),
                "severity_score": severity,
                "probabilities": {
                    self.DAMAGE_CLASSES[i]: round(probs[i], 4)
                    for i in range(len(self.DAMAGE_CLASSES))
                }
            }


if __name__ == "__main__":
    # Test predictor
    predictor = RoadDamagePredictor()

    # Create a dummy test image
    test_image = Image.new('RGB', (224, 224), color='gray')
    result = predictor.predict_from_PIL(test_image)

    print("Prediction result:")
    print(f"  Damage Type: {result['damage_type']}")
    print(f"  Confidence: {result['confidence']}")
    print(f"  Severity Score: {result['severity_score']}/10")
    print(f"  All Probabilities: {result['probabilities']}")
