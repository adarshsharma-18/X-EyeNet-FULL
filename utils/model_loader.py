import torch
import torch.nn as nn
from pathlib import Path


class XEyeNet(nn.Module):
    """
    Dual-input CNN for Diabetic Retinopathy classification
    Accepts fundus image and external eye image
    """

    def __init__(self, num_classes=5):
        super(XEyeNet, self).__init__()

        self.fundus_features = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),

            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),

            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),

            nn.Conv2d(128, 256, kernel_size=3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
        )

        self.external_features = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),

            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),

            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
        )

        self.classifier = nn.Sequential(
            nn.AdaptiveAvgPool2d((1, 1)),
            nn.Flatten(),
            nn.Linear(256 + 128, 512),
            nn.ReLU(inplace=True),
            nn.Dropout(0.5),
            nn.Linear(512, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(256, num_classes)
        )

    def forward(self, fundus_img, external_img):
        fundus_feat = self.fundus_features(fundus_img)
        external_feat = self.external_features(external_img)

        fundus_pooled = nn.AdaptiveAvgPool2d((1, 1))(fundus_feat)
        external_pooled = nn.AdaptiveAvgPool2d((1, 1))(external_feat)

        fundus_flat = fundus_pooled.view(fundus_pooled.size(0), -1)
        external_flat = external_pooled.view(external_pooled.size(0), -1)

        combined = torch.cat([fundus_flat, external_flat], dim=1)

        output = nn.Sequential(
            nn.Linear(256 + 128, 512),
            nn.ReLU(inplace=True),
            nn.Dropout(0.5),
            nn.Linear(512, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(256, 5)
        ).to(fundus_img.device)(combined)

        return output


def load_model(model_path: Path, device: torch.device):
    """
    Load the X-EyeNet model from checkpoint

    Args:
        model_path: Path to the model checkpoint (.pth file)
        device: Device to load the model on (cpu or cuda)

    Returns:
        Loaded model in evaluation mode
    """
    if not model_path.exists():
        raise FileNotFoundError(
            f"Model file not found at {model_path}. "
            f"Please place your trained model at this location."
        )

    model = XEyeNet(num_classes=5)

    try:
        checkpoint = torch.load(model_path, map_location=device)

        if isinstance(checkpoint, dict) and 'model_state_dict' in checkpoint:
            model.load_state_dict(checkpoint['model_state_dict'])
        elif isinstance(checkpoint, dict) and 'state_dict' in checkpoint:
            model.load_state_dict(checkpoint['state_dict'])
        else:
            model.load_state_dict(checkpoint)

    except Exception as e:
        raise RuntimeError(f"Failed to load model weights: {e}")

    model.to(device)
    model.eval()

    return model
