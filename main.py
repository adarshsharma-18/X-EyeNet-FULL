from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import torch
import torch.nn.functional as F
from PIL import Image
import numpy as np
import io
import os
from datetime import datetime
import uuid
from pathlib import Path

from utils.preprocessing import preprocess_image
from utils.model_loader import load_model
from utils.gradcam import generate_gradcam

app = FastAPI(title="X-EyeNet Diabetic Retinopathy Screening API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path("uploads")
MODEL_PATH = Path("model/x_eyenet.pth")
UPLOAD_DIR.mkdir(exist_ok=True)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

model = None
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


@app.on_event("startup")
async def startup_event():
    """Load model on startup"""
    global model
    try:
        model = load_model(MODEL_PATH, device)
        print(f"Model loaded successfully on {device}")
    except Exception as e:
        print(f"Warning: Could not load model: {e}")
        print("API will run but predictions will fail until model is available")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    model_status = "loaded" if model is not None else "not_loaded"
    return {
        "status": "healthy",
        "model_status": model_status,
        "device": str(device),
        "timestamp": datetime.utcnow().isoformat()
    }


@app.post("/predict_external_eye")
async def predict_external_eye(
    external_eye_image: UploadFile = File(...),
):
    """
    Classify external eye image as NORMAL or ABNORMAL.

    This is a lightweight heuristic classifier placeholder until a dedicated
    external-eye model is integrated.
    """
    try:
      content = await external_eye_image.read()
      pil_img = Image.open(io.BytesIO(content)).convert("L")

      arr = np.array(pil_img, dtype=np.float32) / 255.0
      mean_intensity = float(arr.mean())

      # Simple heuristic:
      # - brighter / more uniform images -> "normal"
      # - darker / lower mean -> "abnormal"
      threshold = 0.4
      if mean_intensity >= threshold:
          label = "normal"
          confidence = min(1.0, (mean_intensity - threshold) / (1.0 - threshold))
      else:
          label = "abnormal"
          confidence = min(1.0, (threshold - mean_intensity) / threshold)

      return {
          "label": label,
          "confidence": round(confidence, 4),
          "mean_intensity": mean_intensity,
          "timestamp": datetime.utcnow().isoformat(),
      }
    except Exception as e:
      raise HTTPException(status_code=500, detail=f"External eye prediction failed: {str(e)}")


@app.post("/predict")
async def predict(
    fundus_image: UploadFile = File(...),
    external_eye_image: UploadFile = File(...)
):
    """
    Predict Diabetic Retinopathy stage from fundus and external eye images

    Args:
        fundus_image: Fundus image of the retina
        external_eye_image: External eye image

    Returns:
        JSON with DR stage, confidence, and heatmap URL
    """
    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Model not loaded. Please ensure model file exists at model/x_eyenet.pth"
        )

    try:
        fundus_content = await fundus_image.read()
        external_content = await external_eye_image.read()

        fundus_pil = Image.open(io.BytesIO(fundus_content)).convert("RGB")
        external_pil = Image.open(io.BytesIO(external_content)).convert("RGB")

        unique_id = str(uuid.uuid4())
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        fundus_filename = f"{timestamp}_{unique_id}_fundus.png"
        external_filename = f"{timestamp}_{unique_id}_external.png"

        fundus_path = UPLOAD_DIR / fundus_filename
        external_path = UPLOAD_DIR / external_filename

        fundus_pil.save(fundus_path)
        external_pil.save(external_path)

        fundus_tensor = preprocess_image(fundus_pil).unsqueeze(0).to(device)
        external_tensor = preprocess_image(external_pil).unsqueeze(0).to(device)

        with torch.no_grad():
            outputs = model(fundus_tensor, external_tensor)
            probabilities = F.softmax(outputs, dim=1)
            confidence, predicted = torch.max(probabilities, 1)

            dr_stage = predicted.item()
            confidence_score = confidence.item()

        heatmap_filename = f"{timestamp}_{unique_id}_heatmap.png"
        heatmap_path = UPLOAD_DIR / heatmap_filename

        try:
            generate_gradcam(
                model,
                fundus_tensor,
                external_tensor,
                fundus_pil,
                heatmap_path,
                dr_stage
            )
            heatmap_url = f"/uploads/{heatmap_filename}"
        except Exception as e:
            print(f"Warning: Could not generate GradCAM: {e}")
            heatmap_url = None

        return JSONResponse({
            "dr_stage": dr_stage,
            "confidence": round(confidence_score, 4),
            "heatmap_url": heatmap_url,
            "fundus_image_url": f"/uploads/{fundus_filename}",
            "external_image_url": f"/uploads/{external_filename}",
            "timestamp": datetime.utcnow().isoformat()
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "X-EyeNet API",
        "version": "1.0.0",
        "description": "AI-based Diabetic Retinopathy Screening System",
        "endpoints": {
            "/health": "Health check",
            "/predict": "DR prediction (POST with fundus_image and external_eye_image)",
            "/docs": "Interactive API documentation"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
