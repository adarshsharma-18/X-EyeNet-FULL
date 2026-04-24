import torch
import torch.nn.functional as F
import numpy as np
import cv2
from PIL import Image
from pathlib import Path


class GradCAM:
    """Gradient-weighted Class Activation Mapping"""

    def __init__(self, model, target_layer):
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None

        self.target_layer.register_forward_hook(self.save_activation)
        self.target_layer.register_full_backward_hook(self.save_gradient)

    def save_activation(self, module, input, output):
        self.activations = output.detach()

    def save_gradient(self, module, grad_input, grad_output):
        self.gradients = grad_output[0].detach()

    def generate_cam(self, class_idx):
        """Generate class activation map"""
        if self.gradients is None or self.activations is None:
            return None

        weights = torch.mean(self.gradients, dim=(2, 3), keepdim=True)
        cam = torch.sum(weights * self.activations, dim=1, keepdim=True)
        cam = F.relu(cam)

        cam = cam.squeeze().cpu().numpy()
        cam = cv2.resize(cam, (384, 384))

        cam = cam - cam.min()
        if cam.max() > 0:
            cam = cam / cam.max()

        return cam


def generate_gradcam(
    model,
    fundus_tensor: torch.Tensor,
    external_tensor: torch.Tensor,
    original_image: Image.Image,
    output_path: Path,
    target_class: int
):
    """
    Generate GradCAM heatmap for the prediction

    Args:
        model: Trained model
        fundus_tensor: Preprocessed fundus image tensor
        external_tensor: Preprocessed external eye image tensor
        original_image: Original PIL image for overlay
        output_path: Path to save the heatmap
        target_class: Predicted class index
    """
    model.eval()

    try:
        target_layer = model.fundus_features[-4]
    except:
        target_layer = list(model.fundus_features.children())[-4]

    gradcam = GradCAM(model, target_layer)

    fundus_tensor.requires_grad = True

    output = model(fundus_tensor, external_tensor)

    model.zero_grad()
    class_loss = output[0, target_class]
    class_loss.backward()

    cam = gradcam.generate_cam(target_class)

    if cam is None:
        original_image.save(output_path)
        return

    heatmap = cv2.applyColorMap(np.uint8(255 * cam), cv2.COLORMAP_JET)
    heatmap = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)

    original_np = np.array(original_image.resize((384, 384)))

    overlay = cv2.addWeighted(original_np, 0.6, heatmap, 0.4, 0)

    overlay_image = Image.fromarray(overlay)
    overlay_image.save(output_path)
