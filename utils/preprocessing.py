import torch
from torchvision import transforms
from PIL import Image
import numpy as np


def preprocess_image(image: Image.Image, target_size: tuple = (384, 384)) -> torch.Tensor:
    """
    Preprocess image for model inference

    Steps:
    1. Resize to target size (384x384)
    2. Convert to tensor
    3. Normalize using ImageNet statistics

    Args:
        image: PIL Image object
        target_size: Target size for resizing (width, height)

    Returns:
        Preprocessed image tensor
    """
    transform = transforms.Compose([
        transforms.Resize(target_size),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])

    tensor = transform(image)
    return tensor


def denormalize_image(tensor: torch.Tensor) -> np.ndarray:
    """
    Denormalize tensor back to image for visualization

    Args:
        tensor: Normalized image tensor

    Returns:
        Denormalized numpy array
    """
    mean = torch.tensor([0.485, 0.456, 0.406]).view(3, 1, 1)
    std = torch.tensor([0.229, 0.224, 0.225]).view(3, 1, 1)

    tensor = tensor.cpu().clone()
    tensor = tensor * std + mean
    tensor = torch.clamp(tensor, 0, 1)

    image = tensor.numpy().transpose(1, 2, 0)
    image = (image * 255).astype(np.uint8)

    return image
