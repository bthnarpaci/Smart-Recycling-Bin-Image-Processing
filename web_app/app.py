"""
Smart Recycling Bin Web Interface & Hardware Telemetry Server
Istanbul Okan University - Engineering Design Course Project (P02)
Faculty of Engineering and Natural Sciences
"""

import os
import sys
import io
import base64
import time
from flask import Flask, render_template, request, jsonify, send_from_directory
from PIL import Image

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.inference import SmartBinPipeline
from src.model import CLASSES, CLASS_LABELS_TR
from src.bin_controller import BinController

app = Flask(__name__)

# Initialize AI inference pipeline
MODEL_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "models", "smart_bin_classifier.pth"))
pipeline = SmartBinPipeline(model_weights=MODEL_PATH if os.path.isfile(MODEL_PATH) else None)

SAMPLE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "processed", "classification_crops", "test"))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/samples")
def get_samples():
    """Returns a list of sample images from test categories for 1-click evaluation."""
    samples = []
    if os.path.exists(SAMPLE_DIR):
        for category in ["PLASTIC", "PAPER", "METAL", "GLASS", "OTHER"]:
            cat_dir = os.path.join(SAMPLE_DIR, category)
            if os.path.isdir(cat_dir):
                files = [f for f in os.listdir(cat_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
                for f in files[:4]:  # Top 4 samples per category
                    samples.append({
                        "category": category,
                        "label_tr": CLASS_LABELS_TR.get(category, category),
                        "filename": f,
                        "url": f"/sample/{category}/{f}"
                    })
    return jsonify(samples)


@app.route("/sample/<category>/<filename>")
def serve_sample(category, filename):
    return send_from_directory(os.path.join(SAMPLE_DIR, category), filename)


@app.route("/api/classify", methods=["POST"])
def classify():
    """
    Accepts an uploaded image file or base64 data URL, runs inference and simulated sorting.
    """
    try:
        pil_img = None
        
        # Case 1: Form file upload
        if "file" in request.files:
            file = request.files["file"]
            if file.filename != "":
                pil_img = Image.open(file.stream).convert("RGB")

        # Case 2: JSON base64 webcam frame or sample image path
        elif request.is_json:
            data = request.get_json()
            if "image_data" in data and data["image_data"]:
                image_b64 = data["image_data"]
                if "," in image_b64:
                    image_b64 = image_b64.split(",")[1]
                image_bytes = base64.b64decode(image_b64)
                pil_img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
            elif "sample_url" in data and data["sample_url"]:
                # Path relative to sample dir
                rel = data["sample_url"].replace("/sample/", "")
                full_path = os.path.join(SAMPLE_DIR, rel)
                if os.path.exists(full_path):
                    pil_img = Image.open(full_path).convert("RGB")

        if pil_img is None:
            return jsonify({"error": "No valid image provided"}), 400

        # Run pipeline
        res = pipeline.process_image(pil_img)

        # Convert annotated frame to base64 for frontend display
        annotated_pil = Image.fromarray(res["annotated_frame_rgb"])
        buffered = io.BytesIO()
        annotated_pil.save(buffered, format="JPEG", quality=85)
        annotated_b64 = base64.b64encode(buffered.getvalue()).decode("utf-8")

        summary = pipeline.controller.get_summary()

        return jsonify({
            "success": True,
            "prediction": res["prediction"],
            "sorting_event": res["sorting_event"],
            "annotated_image": f"data:image/jpeg;base64,{annotated_b64}",
            "telemetry": summary
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/telemetry")
def telemetry():
    """Returns current sorting metrics and telemetry history."""
    return jsonify(pipeline.controller.get_summary())


if __name__ == "__main__":
    print("Starting Smart Recycling Bin Web Application on http://127.0.0.1:5000 ...")
    app.run(host="0.0.0.0", port=5000, debug=False)
