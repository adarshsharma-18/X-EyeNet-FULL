import os
from datetime import datetime

import cv2
import numpy as np
import tensorflow as tf
from flask import Flask, jsonify, request
from flask_cors import CORS


# ===============================
# CONFIGURATION
# ===============================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.getenv(
    "EXTERNAL_EYE_MODEL_PATH",
    r"C:\Users\Adarsh Sharma\OneDrive\Desktop\major projetc\X-EyeNet\External_eye\external_eye_resnet_model.h5",
)

IMG_SIZE = 224


# ===============================
# LOAD MODEL
# ===============================

model: tf.keras.Model | None = None
model_load_error: str | None = None

print("TensorFlow version:", tf.__version__)
print("Loading external eye model from:", MODEL_PATH)

try:
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model file not found at {MODEL_PATH}")

    model = tf.keras.models.load_model(MODEL_PATH, compile=False)
    print("External eye model loaded successfully!")
except Exception as exc:
    model = None
    model_load_error = str(exc)
    print("External eye model loading failed:", model_load_error)


# ===============================
# IMAGE PREPROCESSING
# ===============================


def preprocess_image_array(img_bgr: np.ndarray) -> np.ndarray:
    if img_bgr is None:
        raise ValueError("Invalid image data.")

    img = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
    img = img.astype("float32") / 255.0
    img = np.expand_dims(img, axis=0)
    return img


def classify_external_eye(img_bgr: np.ndarray) -> dict:
    if model is None:
        raise RuntimeError(
            f"External eye model is not loaded. Error: {model_load_error}"
        )

    img = preprocess_image_array(img_bgr)
    prediction = model.predict(img, verbose=0)

    # CASE 1 → Sigmoid output (shape [1, 1])
    if prediction.shape[-1] == 1:
        prob_abnormal = float(prediction[0][0])
        output_type = "sigmoid"

        if prob_abnormal > 0.5:
            label = "abnormal"
            confidence = prob_abnormal
        else:
            label = "normal"
            confidence = 1.0 - prob_abnormal

        probabilities = [1.0 - prob_abnormal, prob_abnormal]

    # CASE 2 → Softmax output (shape [1, num_classes])
    else:
        output_type = "softmax"
        probs = prediction[0]
        pred_class = int(np.argmax(probs))
        confidence = float(np.max(probs))

        # Assume class 0 = NORMAL, others = ABNORMAL
        label = "normal" if pred_class == 0 else "abnormal"
        probabilities = probs.tolist()

    return {
        "label": label,
        "confidence": confidence,
        "probabilities": probabilities,
        "output_type": output_type,
        "raw_output": prediction.tolist(),
    }


# ===============================
# FLASK APP
# ===============================

app = Flask(__name__)
CORS(app)


@app.get("/health")
def health() -> tuple[dict, int]:
    status = "healthy"
    if model is None:
        model_status = "not_loaded"
        detail = model_load_error
    else:
        model_status = "loaded"
        detail = None

    return (
        {
            "status": status,
            "model_status": model_status,
            "model_path": MODEL_PATH,
            "detail": detail,
            "timestamp": datetime.utcnow().isoformat(),
        },
        200,
    )


@app.post("/predict_external_eye")
def predict_external_eye():
    if "external_eye_image" not in request.files:
        return jsonify({"detail": "external_eye_image file is required"}), 400

    file_storage = request.files["external_eye_image"]
    if file_storage.filename == "":
        return jsonify({"detail": "Empty filename for external_eye_image"}), 400

    file_bytes = np.frombuffer(file_storage.read(), np.uint8)
    img_bgr = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    try:
        result = classify_external_eye(img_bgr)
        result["timestamp"] = datetime.utcnow().isoformat()
        return jsonify(result), 200
    except Exception as exc:
        return jsonify({"detail": str(exc)}), 500


if __name__ == "__main__":
    # Example: python external_eye_flask_api.py
    app.run(host="0.0.0.0", port=8002, debug=False)

