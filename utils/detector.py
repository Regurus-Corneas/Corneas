# utils/detector.py
# Secure-Focus Detection Engine — v2.0 (9-Object Whitelist)

from ultralytics import YOLO
import cv2
import numpy as np

# ─────────────────────────────────────────────
# WHITELIST — Add or remove objects here
# This is your "single line scalability" feature
# ─────────────────────────────────────────────
WHITELIST = [
    "person",
    "cell phone",
    "laptop",
    "chair",
    "bottle",
    "backpack",
    "book",
    "handbag",
    "scissors",
]

# Colour map for whitelisted objects (BGR format)
WHITELIST_COLORS = {
    "person":     (0, 255, 0),       # Green
    "cell phone": (255, 165, 0),     # Orange
    "laptop":     (0, 200, 255),     # Yellow
    "chair":      (255, 0, 255),     # Magenta
    "bottle":     (0, 128, 255),     # Light Orange
    "backpack":   (128, 255, 0),     # Lime
    "book":       (255, 255, 0),     # Cyan
    "handbag":    (0, 165, 255),     # Deep Orange
    "scissors":   (180, 105, 255),   # Pink
}

UNKNOWN_COLOR = (0, 0, 255)  # Red for unknown objects


class SecureFocusDetector:
    def __init__(self, model_path="yolov8n.pt", confidence=0.4):
        """
        Initialize the detector.
        model_path  : YOLO model to use (auto-downloads on first run)
        confidence  : Minimum confidence threshold (0.0 - 1.0)
        """
        self.model = YOLO(model_path)
        self.confidence = confidence

    def set_confidence(self, confidence: float):
        """Dynamically update confidence threshold from the UI."""
        self.confidence = confidence

    def process_frame(self, frame, show_unknown: bool = True):
        """
        Run detection on a single frame.
        Returns the annotated frame + a summary dict of detections.
        """
        results = self.model(frame, conf=self.confidence, verbose=False)
        detections_summary = []

        for result in results:
            for box in result.boxes:
                # Extract data from detection
                class_id   = int(box.cls[0])
                class_name = self.model.names[class_id].lower()
                confidence = float(box.conf[0])
                x1, y1, x2, y2 = map(int, box.xyxy[0])

                # ── Whitelist Filter (Zero-Trust Logic) ──
                if class_name in WHITELIST:
                    label = class_name.upper()
                    color = WHITELIST_COLORS.get(class_name, (0, 255, 0))
                    is_unknown = False
                else:
                    if not show_unknown:
                        continue          # Skip if user hid unknowns
                    label = "UNKNOWN OBJECT"
                    color = UNKNOWN_COLOR
                    is_unknown = True

                # Draw bounding box
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

                # Draw label background
                label_text = f"{label}  {confidence:.0%}"
                (w, h), _ = cv2.getTextSize(
                    label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1
                )
                cv2.rectangle(
                    frame,
                    (x1, y1 - h - 8),
                    (x1 + w + 4, y1),
                    color, -1
                )

                # Draw label text
                cv2.putText(
                    frame, label_text,
                    (x1 + 2, y1 - 4),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                    (255, 255, 255), 1, cv2.LINE_AA
                )

                detections_summary.append({
                    "label":      label,
                    "confidence": round(confidence, 2),
                    "unknown":    is_unknown,
                    "bbox":       (x1, y1, x2, y2)
                })

        return frame, detections_summary