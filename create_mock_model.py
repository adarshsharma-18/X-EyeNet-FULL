import torch
from pathlib import Path
from utils.model_loader import XEyeNet


def create_mock_model():
    """
    Create a mock X-EyeNet model for testing purposes
    This is useful when you don't have a trained model yet
    """
    print("Creating mock X-EyeNet model...")

    model = XEyeNet(num_classes=5)

    model_path = Path("model/x_eyenet.pth")
    model_path.parent.mkdir(exist_ok=True)

    torch.save({
        'model_state_dict': model.state_dict(),
        'num_classes': 5,
        'input_size': 384,
        'description': 'Mock X-EyeNet model for testing'
    }, model_path)

    print(f"✓ Mock model created at: {model_path}")
    print("\nNote: This is an untrained model and will produce random predictions.")
    print("Replace it with your trained model for actual DR screening.")


if __name__ == "__main__":
    create_mock_model()
