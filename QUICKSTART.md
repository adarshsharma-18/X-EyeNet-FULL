# Quick Start Guide

Get X-EyeNet up and running in 5 minutes.

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Add Your Model

### Option A: Use Your Trained Model

Place your trained model file at:
```bash
model/x_eyenet.pth
```

### Option B: Create a Mock Model for Testing

```bash
python create_mock_model.py
```

Note: The mock model will produce random predictions. Use your trained model for actual screening.

## Step 3: Start the Server

```bash
./start.sh
```

Or manually:
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

## Step 4: Test the API

### Check Health Status

```bash
curl http://localhost:8000/health
```

### Test Prediction

```bash
curl -X POST "http://localhost:8000/predict" \
  -F "fundus_image=@/path/to/fundus_image.jpg" \
  -F "external_eye_image=@/path/to/external_image.jpg"
```

Or use the test script:
```bash
python test_api.py /path/to/fundus.jpg /path/to/external.jpg
```

## Step 5: Explore the API

Visit the interactive documentation at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Expected Response

```json
{
  "dr_stage": 2,
  "confidence": 0.8567,
  "heatmap_url": "/uploads/20240101_120000_uuid_heatmap.png",
  "fundus_image_url": "/uploads/20240101_120000_uuid_fundus.png",
  "external_image_url": "/uploads/20240101_120000_uuid_external.png",
  "timestamp": "2024-01-01T12:00:00.123456"
}
```

## Troubleshooting

### Port Already in Use

```bash
uvicorn main:app --reload --port 8001
```

### Model Not Found

Make sure your model file exists at `model/x_eyenet.pth`

### Module Not Found

Ensure you're in the correct directory and have activated your virtual environment

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Integrate the API with your frontend application
- Set up authentication for production use
- Configure HTTPS for secure communication
