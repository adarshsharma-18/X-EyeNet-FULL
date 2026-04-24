# X-EyeNet: AI-Based Diabetic Retinopathy Screening System

FastAPI backend for automated Diabetic Retinopathy detection using dual-input deep learning model.

## Features

- Dual-input CNN architecture (fundus + external eye images)
- Real-time DR stage prediction (0-4)
- GradCAM heatmap visualization
- RESTful API with automatic documentation
- CORS enabled for frontend integration
- Health monitoring endpoint

## DR Stages

- **Stage 0**: No Diabetic Retinopathy
- **Stage 1**: Mild Non-Proliferative DR
- **Stage 2**: Moderate Non-Proliferative DR
- **Stage 3**: Severe Non-Proliferative DR
- **Stage 4**: Proliferative DR

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Place your trained model:

```bash
# Copy your trained model to the model directory
cp /path/to/your/trained_model.pth model/x_eyenet.pth
```

3. Verify directory structure:

```
project/
├── main.py
├── requirements.txt
├── utils/
│   ├── __init__.py
│   ├── model_loader.py
│   ├── preprocessing.py
│   └── gradcam.py
├── model/
│   └── x_eyenet.pth
└── uploads/
```

## Running the Server

### Development Mode

```bash
uvicorn main:app --reload
```

### Production Mode

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## API Endpoints

### 1. Health Check

**GET** `/health`

Check API status and model availability.

**Response:**
```json
{
  "status": "healthy",
  "model_status": "loaded",
  "device": "cuda",
  "timestamp": "2024-01-01T12:00:00"
}
```

### 2. Predict DR Stage

**POST** `/predict`

Upload fundus and external eye images for DR prediction.

**Request:**
- Content-Type: `multipart/form-data`
- Parameters:
  - `fundus_image`: Image file (JPEG, PNG)
  - `external_eye_image`: Image file (JPEG, PNG)

**Response:**
```json
{
  "dr_stage": 2,
  "confidence": 0.9234,
  "heatmap_url": "/uploads/20240101_120000_uuid_heatmap.png",
  "fundus_image_url": "/uploads/20240101_120000_uuid_fundus.png",
  "external_image_url": "/uploads/20240101_120000_uuid_external.png",
  "timestamp": "2024-01-01T12:00:00"
}
```

### 3. API Documentation

**GET** `/docs`

Interactive Swagger UI documentation.

**GET** `/redoc`

Alternative ReDoc documentation.

## Usage Examples

### cURL

```bash
curl -X POST "http://localhost:8000/predict" \
  -F "fundus_image=@/path/to/fundus.jpg" \
  -F "external_eye_image=@/path/to/external.jpg"
```

### Python

```python
import requests

url = "http://localhost:8000/predict"

files = {
    'fundus_image': open('fundus.jpg', 'rb'),
    'external_eye_image': open('external.jpg', 'rb')
}

response = requests.post(url, files=files)
result = response.json()

print(f"DR Stage: {result['dr_stage']}")
print(f"Confidence: {result['confidence']}")
print(f"Heatmap: {result['heatmap_url']}")
```

### JavaScript (Fetch API)

```javascript
const formData = new FormData();
formData.append('fundus_image', fundusFile);
formData.append('external_eye_image', externalFile);

const response = await fetch('http://localhost:8000/predict', {
  method: 'POST',
  body: formData
});

const result = await response.json();
console.log('DR Stage:', result.dr_stage);
console.log('Confidence:', result.confidence);
```

## Model Architecture

The X-EyeNet model uses a dual-input CNN architecture:

1. **Fundus Branch**: Extracts features from retinal fundus images
2. **External Branch**: Extracts features from external eye images
3. **Fusion Layer**: Combines features from both branches
4. **Classifier**: Outputs DR stage probabilities (5 classes)

**Input Size**: 384x384 pixels (both images)
**Normalization**: ImageNet statistics (mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])

## Image Preprocessing

All images undergo the following preprocessing:

1. Resize to 384x384 pixels
2. Convert to RGB tensor
3. Normalize using ImageNet statistics

## GradCAM Visualization

GradCAM (Gradient-weighted Class Activation Mapping) generates heatmaps showing which regions of the fundus image influenced the model's decision. The heatmap is overlaid on the original image with 60% original and 40% heatmap opacity.

## Error Handling

The API includes comprehensive error handling:

- **503 Service Unavailable**: Model not loaded
- **500 Internal Server Error**: Prediction or processing failure
- **422 Unprocessable Entity**: Invalid input format

## Performance

- **CPU Mode**: ~2-5 seconds per prediction
- **GPU Mode**: ~0.5-1 second per prediction

## Security Considerations

- Implement authentication for production use
- Set up rate limiting
- Validate file types and sizes
- Regularly update dependencies
- Use HTTPS in production

## Troubleshooting

### Model not loading

Ensure the model file exists at `model/x_eyenet.pth` and matches the expected architecture.

### CUDA out of memory

Reduce batch size or switch to CPU mode by modifying the device selection in `main.py`.

### Port already in use

Change the port number:
```bash
uvicorn main:app --port 8001 --reload
```

## License

MIT

## Contact

For issues and questions, please open an issue on the repository.
