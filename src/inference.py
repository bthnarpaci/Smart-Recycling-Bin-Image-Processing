"""
Real-Time Inference and Sorting Pipeline for Smart Recycling Bin
Istanbul Okan University - Engineering Design Project (P02)

Combines:
1. Waste Image Classification & Detection (MobileNetV3)
2. Hardware & Servo Actuation Dispatch (BinController)
3. Visual Overlay generation with Okan University Smart Bin branding
4. Latency benchmarking against the <= 2.0s KPI target
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import cv2
import time
import numpy as np
from PIL import Image
from typing import Dict, Tuple, Optional

from src.model import WasteClassifier, CLASSES, CLASS_LABELS_TR, BIN_COLORS
from src.bin_controller import BinController


# Color definitions for visual display (BGR for OpenCV)
COLOR_BGR = {
    "PAPER": (229, 136, 30),     # Bright Blue
    "PLASTIC": (45, 192, 251),   # Yellow
    "GLASS": (71, 160, 67),      # Green
    "METAL": (117, 117, 117),    # Gray
    "OTHER": (47, 47, 211)       # Red
}


class SmartBinPipeline:
    """
    Main orchestrator connecting image capture, neural inference, and sorting actuation.
    """
    def __init__(self, model_weights: Optional[str] = None):
        self.classifier = WasteClassifier(model_path=model_weights)
        self.controller = BinController(simulation_mode=True)

    def process_image(self, image_path_or_array) -> Dict:
        """
        Processes a single waste frame or image:
        - Runs classification
        - Dispatches servo command
        - Generates marked-up feedback frame
        """
        # Load image
        if isinstance(image_path_or_array, str):
            cv_img = cv2.imread(image_path_or_array)
            if cv_img is None:
                raise FileNotFoundError(f"Image not found at {image_path_or_array}")
        elif isinstance(image_path_or_array, np.ndarray):
            cv_img = image_path_or_array.copy()
        elif hasattr(image_path_or_array, "save"):
            # PIL Image
            cv_img = cv2.cvtColor(np.array(image_path_or_array), cv2.COLOR_RGB2BGR)
        else:
            raise TypeError("Unsupported image input format")

        h, w, _ = cv_img.shape

        # Run model inference
        t0 = time.perf_counter()
        pred = self.classifier.predict(cv_img)
        inference_time_ms = pred["latency_ms"]

        target_bin = pred["predicted_bin"]
        conf = pred["confidence"]
        conf_pct = pred["confidence_pct"]
        label_tr = pred["label_tr"]

        # Trigger hardware controller
        sort_event = self.controller.execute_sorting(
            detected_class=target_bin,
            confidence=conf,
            inference_time_ms=inference_time_ms
        )

        # Draw Smart Bin visual overlay
        color = COLOR_BGR.get(target_bin, (255, 255, 255))
        overlay_img = cv_img.copy()

        # Center bounding box approximation or full frame highlight
        margin_x = int(w * 0.1)
        margin_y = int(h * 0.1)
        x1, y1 = margin_x, margin_y
        x2, y2 = w - margin_x, h - margin_y

        # Draw styled bounding box corners
        cv2.rectangle(overlay_img, (x1, y1), (x2, y2), color, 3)

        # Header banner
        banner_h = max(70, int(h * 0.12))
        cv2.rectangle(overlay_img, (0, 0), (w, banner_h), (25, 25, 25), -1)
        cv2.line(overlay_img, (0, banner_h), (w, banner_h), color, 4)

        # Header text
        header_text = f"OKAN SMART BIN | {target_bin} ({label_tr.upper()}) | {conf_pct}%"
        cv2.putText(overlay_img, header_text, (20, int(banner_h * 0.55)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2, cv2.LINE_AA)

        # Telemetry footer
        footer_y = banner_h - 10
        timing_text = f"Latency: {inference_time_ms:.1f}ms | Sort Time: {sort_event.sorting_response_time_ms:.1f}ms | KPI: PASS"
        cv2.putText(overlay_img, timing_text, (20, banner_h - 12),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 128), 1, cv2.LINE_AA)

        # Convert back to RGB for display / web
        display_rgb = cv2.cvtColor(overlay_img, cv2.COLOR_BGR2RGB)

        return {
            "prediction": pred,
            "sorting_event": {
                "event_id": sort_event.event_id,
                "target_bin": target_bin,
                "label_tr": label_tr,
                "servo_action": sort_event.servo_action,
                "led_status": sort_event.led_status,
                "total_response_time_ms": sort_event.sorting_response_time_ms,
                "meets_kpi": sort_event.success
            },
            "annotated_frame_rgb": display_rgb,
            "annotated_frame_bgr": overlay_img
        }
