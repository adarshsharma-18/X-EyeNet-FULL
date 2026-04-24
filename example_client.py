import requests
import json
from pathlib import Path


class XEyeNetClient:
    """Simple client for X-EyeNet API"""

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url

    def health_check(self):
        """Check API health status"""
        response = requests.get(f"{self.base_url}/health")
        return response.json()

    def predict(self, fundus_image_path: str, external_image_path: str):
        """
        Predict DR stage from images

        Args:
            fundus_image_path: Path to fundus image
            external_image_path: Path to external eye image

        Returns:
            Dictionary with prediction results
        """
        if not Path(fundus_image_path).exists():
            raise FileNotFoundError(f"Fundus image not found: {fundus_image_path}")

        if not Path(external_image_path).exists():
            raise FileNotFoundError(f"External image not found: {external_image_path}")

        files = {
            'fundus_image': open(fundus_image_path, 'rb'),
            'external_eye_image': open(external_image_path, 'rb')
        }

        try:
            response = requests.post(f"{self.base_url}/predict", files=files)
            response.raise_for_status()
            return response.json()
        finally:
            for file in files.values():
                file.close()

    def get_dr_stage_description(self, stage: int) -> str:
        """Get human-readable description of DR stage"""
        descriptions = {
            0: "No Diabetic Retinopathy",
            1: "Mild Non-Proliferative DR",
            2: "Moderate Non-Proliferative DR",
            3: "Severe Non-Proliferative DR",
            4: "Proliferative DR"
        }
        return descriptions.get(stage, "Unknown")


def example_usage():
    """Example usage of the X-EyeNet client"""

    client = XEyeNetClient()

    print("Checking API health...")
    health = client.health_check()
    print(f"Status: {health['status']}")
    print(f"Model: {health['model_status']}")
    print()

    print("Example prediction:")
    print("client.predict('fundus.jpg', 'external.jpg')")
    print()
    print("Expected response format:")
    example_response = {
        "dr_stage": 2,
        "confidence": 0.8567,
        "heatmap_url": "/uploads/20240101_120000_uuid_heatmap.png",
        "fundus_image_url": "/uploads/20240101_120000_uuid_fundus.png",
        "external_image_url": "/uploads/20240101_120000_uuid_external.png",
        "timestamp": "2024-01-01T12:00:00.123456"
    }
    print(json.dumps(example_response, indent=2))


if __name__ == "__main__":
    example_usage()
