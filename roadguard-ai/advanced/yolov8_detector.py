"""
RoadGuard AI Advanced - YOLOv8 Based Detection with GPS Tracking
This is the ADVANCED version for production deployment
"""

import torch
from ultralytics import YOLO
import cv2
import numpy as np
from typing import Dict, List, Tuple
import json
from datetime import datetime


class RoadDamageYOLOv8:
    """
    Advanced road damage detector using YOLOv8.

    Features:
    - Multi-object detection (multiple damages in single image)
    - GPU acceleration
    - Real-time performance (~30 FPS)
    - Confidence filtering
    - Bounding box tracking
    """

    # Damage classes
    DAMAGE_CLASSES = {
        0: "Normal Road",
        1: "Linear Crack",
        2: "Alligator Crack",
        3: "Pothole",
        4: "Bump",
        5: "Severe Damage"
    }

    # Class colors for visualization
    CLASS_COLORS = {
        0: (0, 255, 0),      # Green - Normal
        1: (255, 165, 0),    # Orange - Linear Crack
        2: (255, 100, 0),    # Orange-Red - Alligator Crack
        3: (0, 0, 255),      # Red - Pothole
        4: (255, 0, 0),      # Red - Bump
        5: (128, 0, 128)     # Purple - Severe
    }

    SEVERITY_MAPPING = {
        0: 0,    # Normal
        1: 3,    # Linear Crack
        2: 5,    # Alligator Crack
        3: 8,    # Pothole
        4: 6,    # Bump
        5: 10    # Severe
    }

    def __init__(self, model_path: str = "yolov8_roadguard.pt", confidence: float = 0.5):
        """
        Initialize YOLOv8 detector.

        Args:
            model_path: Path to YOLOv8 weights
            confidence: Confidence threshold (0-1)
        """
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.confidence_threshold = confidence

        try:
            self.model = YOLO(model_path)
            self.model.to(self.device)
            print(f"✓ YOLOv8 model loaded from {model_path}")
        except Exception as e:
            print(f"✗ Failed to load YOLOv8: {e}")
            print("Install: pip install ultralytics")
            self.model = None

    def detect(self, image: np.ndarray) -> Dict:
        """
        Detect road damage in image.

        Args:
            image: Input image (BGR)

        Returns:
            Detection results with bboxes and confidence
        """
        if self.model is None:
            return {"error": "Model not loaded"}

        # Run inference
        results = self.model(image, conf=self.confidence_threshold)[0]

        detections = []
        max_severity = 0

        # Process each detection
        for box in results.boxes:
            class_id = int(box.cls[0])
            confidence = float(box.conf[0])

            # Bounding box coordinates
            x1, y1, x2, y2 = map(int, box.xyxy[0])

            damage_type = self.DAMAGE_CLASSES.get(class_id, "Unknown")
            severity = self.SEVERITY_MAPPING.get(class_id, 5)

            detection = {
                "class": damage_type,
                "confidence": round(confidence, 4),
                "severity": severity,
                "bbox": {
                    "x1": x1, "y1": y1,
                    "x2": x2, "y2": y2,
                    "width": x2 - x1,
                    "height": y2 - y1,
                    "area": (x2 - x1) * (y2 - y1)
                }
            }

            detections.append(detection)
            max_severity = max(max_severity, severity)

        return {
            "image_shape": image.shape,
            "detections_count": len(detections),
            "max_severity": max_severity,
            "detections": detections,
            "overall_damage": self._classify_overall_damage(detections)
        }

    def detect_with_gps(self, image: np.ndarray, latitude: float, longitude: float) -> Dict:
        """
        Detect damage and associate GPS coordinates.

        Args:
            image: Input image
            latitude: GPS latitude
            longitude: GPS longitude

        Returns:
            Detection results with GPS tracking
        """
        detection = self.detect(image)

        # Add GPS data
        detection["location"] = {
            "latitude": latitude,
            "longitude": longitude,
            "timestamp": datetime.now().isoformat()
        }

        # Add geohash for spatial indexing
        detection["geohash"] = self._encode_geohash(latitude, longitude)

        return detection

    def draw_detections(self, image: np.ndarray, detections: List[Dict]) -> np.ndarray:
        """
        Draw bounding boxes on image.

        Args:
            image: Input image
            detections: List of detections

        Returns:
            Annotated image
        """
        annotated = image.copy()

        for det in detections:
            bbox = det["bbox"]
            class_id = self._get_class_id(det["class"])
            color = self.CLASS_COLORS.get(class_id, (255, 255, 255))

            # Draw bounding box
            cv2.rectangle(
                annotated,
                (bbox["x1"], bbox["y1"]),
                (bbox["x2"], bbox["y2"]),
                color, 2
            )

            # Draw label
            label = f"{det['class']} ({det['confidence']:.2%})"
            cv2.putText(
                annotated,
                label,
                (bbox["x1"], bbox["y1"] - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2
            )

        return annotated

    def batch_detect(self, image_paths: List[str]) -> List[Dict]:
        """
        Detect damages in multiple images.

        Args:
            image_paths: List of image file paths

        Returns:
            List of detection results
        """
        results = []

        for path in image_paths:
            try:
                image = cv2.imread(path)
                if image is None:
                    results.append({"path": path, "error": "Failed to read image"})
                    continue

                detection = self.detect(image)
                detection["path"] = path
                results.append(detection)

            except Exception as e:
                results.append({"path": path, "error": str(e)})

        return results

    def _classify_overall_damage(self, detections: List[Dict]) -> str:
        """Classify overall damage level."""
        if not detections:
            return "No Damage"

        max_sev = max(d["severity"] for d in detections)
        count = len(detections)

        if max_sev >= 9:
            return "Critical"
        elif max_sev >= 7 or count > 3:
            return "Severe"
        elif max_sev >= 5 or count > 1:
            return "Moderate"
        else:
            return "Minor"

    def _get_class_id(self, class_name: str) -> int:
        """Get class ID from name."""
        for cid, name in self.DAMAGE_CLASSES.items():
            if name == class_name:
                return cid
        return 0

    def _encode_geohash(self, lat: float, lon: float, precision: int = 7) -> str:
        """Simple geohash encoding for spatial indexing."""
        # Simplified geohash (for production, use pygeohash library)
        return f"gh_{lat:.4f}_{lon:.4f}"


# ============================================================================
# Stream Processing for Real-time Monitoring
# ============================================================================

class RoadMonitoringStream:
    """
    Real-time road monitoring from video streams or camera feeds.
    Useful for continuous infrastructure monitoring.
    """

    def __init__(self, detector: RoadDamageYOLOv8):
        self.detector = detector
        self.frame_count = 0
        self.detections_history = []

    def process_video(self, video_path: str, output_path: str = None,
                      save_detections: bool = False) -> Dict:
        """
        Process video frame by frame.

        Args:
            video_path: Path to video file
            output_path: Path to save annotated video
            save_detections: Whether to save detection data

        Returns:
            Summary of detections in video
        """
        cap = cv2.VideoCapture(video_path)

        if output_path:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

        all_detections = []
        frame_count = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            # Detect damages
            result = self.detector.detect(frame)
            all_detections.extend(result["detections"])

            if result["detections"]:
                # Draw and save frame
                annotated = self.detector.draw_detections(
                    frame, result["detections"]
                )
                if output_path:
                    out.write(annotated)

            frame_count += 1

        cap.release()
        if output_path:
            out.release()

        return {
            "total_frames": frame_count,
            "total_detections": len(all_detections),
            "damage_types": self._summarize_damages(all_detections),
            "output_video": output_path
        }

    def _summarize_damages(self, detections: List[Dict]) -> Dict:
        """Summarize damage types and frequencies."""
        summary = {}
        for det in detections:
            damage_type = det["class"]
            summary[damage_type] = summary.get(damage_type, 0) + 1
        return summary


# ============================================================================
# Export Detection Data
# ============================================================================

def export_geojson(detections_with_gps: List[Dict], output_file: str):
    """
    Export detections as GeoJSON for mapping applications.

    Args:
        detections_with_gps: List of detections with GPS data
        output_file: Output GeoJSON file path
    """
    features = []

    for det in detections_with_gps:
        if "location" not in det:
            continue

        loc = det["location"]
        feature = {
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [loc["longitude"], loc["latitude"]]
            },
            "properties": {
                "damage_type": det.get("class", "Unknown"),
                "severity": det.get("severity", 0),
                "confidence": det.get("confidence", 0),
                "timestamp": loc["timestamp"]
            }
        }
        features.append(feature)

    geojson_data = {
        "type": "FeatureCollection",
        "features": features
    }

    with open(output_file, 'w') as f:
        json.dump(geojson_data, f, indent=2)

    print(f"✓ GeoJSON exported to {output_file}")


if __name__ == "__main__":
    # Example usage
    detector = RoadDamageYOLOv8("yolov8_roadguard.pt")

    # Single image detection
    image = cv2.imread("test_image.jpg")
    result = detector.detect(image)
    print("Detection Result:", result)

    # With GPS tracking
    result_gps = detector.detect_with_gps(image, latitude=40.7128, longitude=-74.0060)
    print("GPS Result:", result_gps)
