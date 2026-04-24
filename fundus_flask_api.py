import os
from datetime import datetime

import cv2
import numpy as np
import torch
import torch.nn as nn
import timm
from flask import Flask, jsonify, request
from flask_cors import CORS


# ===============================
# CONFIGURATION
# ===============================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.getenv(
    "FUNDUS_MODEL_PATH",
    os.path.join(BASE_DIR, "FINAL_EfficientNetB3_CORAL.pth"),
)
THRESHOLD_PATH = os.getenv(
    "FUNDUS_THRESHOLD_PATH",
    os.path.join(BASE_DIR, "FINAL_CORAL_thresholds.npy"),
)

IMG_SIZE = 384
NUM_CLASSES = 5


# ===============================
# DEVICE
# ===============================

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


# ===============================
# MODEL DEFINITION (CORAL)
# ===============================


class EfficientNetB3_CORAL(nn.Module):
    def __init__(self, num_classes: int = NUM_CLASSES) -> None:
        super().__init__()
        self.backbone = timm.create_model(
            "efficientnet_b3",
            pretrained=False,
            num_classes=0,
        )
        self.fc = nn.Linear(self.backbone.num_features, num_classes - 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        features = self.backbone(x)
        logits = self.fc(features)
        return logits


# ===============================
# LOAD MODEL + THRESHOLDS
# ===============================


def load_model_and_thresholds() -> tuple[EfficientNetB3_CORAL, np.ndarray]:
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model file not found at {MODEL_PATH}")
    if not os.path.exists(THRESHOLD_PATH):
        raise FileNotFoundError(f"Threshold file not found at {THRESHOLD_PATH}")

    model = EfficientNetB3_CORAL(num_classes=NUM_CLASSES).to(device)
    checkpoint = torch.load(MODEL_PATH, map_location=device)
    model.load_state_dict(checkpoint)
    model.eval()

    thresholds = np.load(THRESHOLD_PATH)

    return model, thresholds


_model: EfficientNetB3_CORAL | None = None
_thresholds: np.ndarray | None = None
_model_load_error: str | None = None


def get_model_and_thresholds() -> tuple[EfficientNetB3_CORAL, np.ndarray]:
    global _model, _thresholds, _model_load_error

    if _model is not None and _thresholds is not None:
        return _model, _thresholds

    try:
        _model, _thresholds = load_model_and_thresholds()
        _model_load_error = None
        return _model, _thresholds
    except Exception as exc:
        _model = None
        _thresholds = None
        _model_load_error = str(exc)
        raise


# ===============================
# IMAGE PREPROCESSING
# ===============================


def preprocess_image_array(img_bgr: np.ndarray) -> torch.Tensor:
    if img_bgr is None:
        raise ValueError("Invalid image data.")

    img = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))

    img = img.astype(np.float32) / 255.0
    img = np.transpose(img, (2, 0, 1))  # HWC → CHW

    img_tensor = torch.from_numpy(img).unsqueeze(0).to(device)
    return img_tensor


# ===============================
# CORAL PREDICTION LOGIC
# ===============================


def coral_predict(logits: torch.Tensor, thresholds_arr: np.ndarray) -> tuple[int, np.ndarray]:
    probs = torch.sigmoid(logits).cpu().numpy()[0]
    pred_class = sum(probs[i] > thresholds_arr[i] for i in range(len(thresholds_arr)))
    return int(pred_class), probs


STAGE_MEANINGS = {
    0: "No Diabetic Retinopathy",
    1: "Mild Non-Proliferative DR",
    2: "Moderate Non-Proliferative DR",
    3: "Severe Non-Proliferative DR",
    4: "Proliferative DR",
}


# ===============================
# FLASK APP
# ===============================

app = Flask(__name__)
CORS(app)


@app.get("/health")
def health() -> tuple[dict, int]:
    model_status = "loaded"
    detail = None

    try:
        get_model_and_thresholds()
    except Exception:
        model_status = "not_loaded"
        detail = _model_load_error

    return (
        {
            "status": "healthy",
            "model_status": model_status,
            "model_path": MODEL_PATH,
            "threshold_path": THRESHOLD_PATH,
            "detail": detail,
            "device": str(device),
            "timestamp": datetime.utcnow().isoformat(),
        },
        200,
    )


@app.post("/predict_fundus")
def predict_fundus():
    if "fundus_image" not in request.files:
        return jsonify({"detail": "fundus_image file is required"}), 400

    file_storage = request.files["fundus_image"]
    if file_storage.filename == "":
        return jsonify({"detail": "Empty filename for fundus_image"}), 400

    file_bytes = np.frombuffer(file_storage.read(), np.uint8)
    img_bgr = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    try:
        try:
            model, thresholds = get_model_and_thresholds()
        except Exception as exc:
            return jsonify({"detail": str(exc)}), 503

        img_tensor = preprocess_image_array(img_bgr)

        with torch.no_grad():
            logits = model(img_tensor)
            pred_class, probs = coral_predict(logits, thresholds)

        # Map CORAL thresholds to a stage-aligned confidence:
        # - For stage k>0, use the probability at threshold index k-1
        # - For stage 0 (no DR), use 1 - prob at first threshold
        if pred_class <= 0:
            confidence = float(1.0 - probs[0])
        elif pred_class >= len(probs):
            confidence = float(probs[-1])
        else:
            confidence = float(probs[pred_class - 1])

        return (
            jsonify(
                {
                    "dr_stage": int(pred_class),
                    "confidence": confidence,
                    "probabilities": probs.tolist(),
                    "stage_meaning": STAGE_MEANINGS.get(pred_class, "Unknown"),
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ),
            200,
        )
    except Exception as exc:
        return jsonify({"detail": str(exc)}), 500


if __name__ == "__main__":
    # Example: python fundus_flask_api.py
    app.run(host="0.0.0.0", port=8001, debug=False)

