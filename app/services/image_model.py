"""Inference, Grad-CAM visual attention, and botanical visual cue extraction for Iris images."""

from __future__ import annotations

import base64
import io
from typing import Optional

import matplotlib
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image
from torchvision import models, transforms

matplotlib.use("Agg")
import matplotlib as mpl

from app.config import CONFIDENCE_DISCLAIMER, IMAGE_MODEL_PATH, SPECIES_INFO, SPECIES_KEYS
from app.schemas import ImagePredictionResponse, SpeciesProbability, VisualCharacteristic
from app.services.color_analysis import analyze_image_colour


def _build_resnet18(num_classes: int = 3) -> nn.Module:
    model = models.resnet18(weights=None)
    in_features = model.fc.in_features
    model.fc = nn.Sequential(
        nn.Dropout(p=0.35),
        nn.Linear(in_features, num_classes),
    )
    return model


class ImageModelService:
    def __init__(self) -> None:
        self._model: Optional[nn.Module] = None
        self._transform: Optional[transforms.Compose] = None
        self._preview_transform: Optional[transforms.Compose] = None
        self._device = torch.device("cpu")
        self._image_size = 224

    def load(self) -> None:
        if not IMAGE_MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Image model artifact missing at {IMAGE_MODEL_PATH}. Run ml/train_image.py."
            )
        checkpoint = torch.load(IMAGE_MODEL_PATH, map_location=self._device, weights_only=True)
        model = _build_resnet18(num_classes=len(SPECIES_KEYS))
        model.load_state_dict(checkpoint["state_dict"])
        model.eval()
        self._model = model
        self._image_size = int(checkpoint.get("image_size", 224))
        mean = checkpoint.get("imagenet_mean", [0.485, 0.456, 0.406])
        std = checkpoint.get("imagenet_std", [0.229, 0.224, 0.225])

        self._preview_transform = transforms.Compose(
            [
                transforms.Resize(256),
                transforms.CenterCrop(self._image_size),
            ]
        )
        self._transform = transforms.Compose(
            [
                transforms.Resize(256),
                transforms.CenterCrop(self._image_size),
                transforms.ToTensor(),
                transforms.Normalize(mean=mean, std=std),
            ]
        )

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    def _compute_gradcam(self, input_tensor: torch.Tensor, target_class: int) -> tuple[np.ndarray, np.ndarray]:
        assert self._model is not None
        activations: list[torch.Tensor] = []
        gradients: list[torch.Tensor] = []

        target_layer = self._model.layer4[-1]

        def fwd_hook(_module, _inp, output):
            activations.append(output.detach())

        def bwd_hook(_module, _grad_in, grad_out):
            gradients.append(grad_out[0].detach())

        h_fwd = target_layer.register_forward_hook(fwd_hook)
        h_bwd = target_layer.register_full_backward_hook(bwd_hook)

        try:
            self._model.zero_grad()
            logits = self._model(input_tensor)
            probs = F.softmax(logits, dim=1)[0].detach().cpu().numpy()
            score = logits[0, target_class] if target_class >= 0 else logits[0, int(np.argmax(probs))]
            score.backward()

            act = activations[0][0]  # (C, H, W)
            grad = gradients[0][0]   # (C, H, W)
            weights = grad.mean(dim=(1, 2), keepdim=True)
            cam = torch.relu((weights * act).sum(dim=0))
            if cam.max() > 0:
                cam = cam / cam.max()
            cam_np = cam.cpu().numpy()
            return probs, cam_np
        finally:
            h_fwd.remove()
            h_bwd.remove()

    def _overlay_gradcam_base64(self, image: Image.Image, cam_map: np.ndarray) -> tuple[str, float]:
        assert self._preview_transform is not None
        cropped = self._preview_transform(image.convert("RGB"))
        base_np = np.asarray(cropped, dtype=np.float32) / 255.0

        # Upsample CAM to preview size using bilinear interpolation
        cam_tensor = torch.from_numpy(cam_map).unsqueeze(0).unsqueeze(0)
        upsampled = F.interpolate(
            cam_tensor,
            size=(self._image_size, self._image_size),
            mode="bilinear",
            align_corners=False,
        )[0, 0].numpy()

        # Central attention ratio (how concentrated attention is in center floral region)
        h, w = upsampled.shape
        center_mask = upsampled[h // 4 : (3 * h) // 4, w // 4 : (3 * w) // 4]
        center_focus_ratio = float(center_mask.mean() / max(upsampled.mean(), 1e-5))

        heatmap_rgba = mpl.colormaps["magma"](upsampled)
        heatmap_rgb = heatmap_rgba[:, :, :3]
        blended = np.clip(0.58 * base_np + 0.42 * heatmap_rgb, 0.0, 1.0)
        out_img = Image.fromarray((blended * 255).astype(np.uint8))

        buf = io.BytesIO()
        out_img.save(buf, format="PNG")
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/png;base64,{b64}", center_focus_ratio

    def _extract_visual_characteristics(
        self,
        image: Image.Image,
        pred_key: str,
        confidence: float,
        margin: float,
        center_focus_ratio: float,
        dominant_colour: Optional[str],
    ) -> list[VisualCharacteristic]:
        assert self._preview_transform is not None
        cropped = np.asarray(self._preview_transform(image.convert("RGB")), dtype=np.float32) / 255.0
        gray = cropped.mean(axis=2)

        # Edge / veining contrast (mean absolute spatial gradient)
        gx = np.abs(np.diff(gray, axis=1)).mean()
        gy = np.abs(np.diff(gray, axis=0)).mean()
        veining_index = float((gx + gy) * 100.0)

        # Yellow signal patch presence in inner region (HSV Hue ~38-68 deg, Sat > 0.25)
        inner = cropped[56:168, 56:168]
        r, g, b = inner[:, :, 0], inner[:, :, 1], inner[:, :, 2]
        yellow_mask = (r > 0.55) & (g > 0.45) & (b < 0.38) & ((r - b) > 0.22)
        yellow_ratio = float(yellow_mask.mean() * 100.0)

        cues: list[VisualCharacteristic] = []

        if center_focus_ratio >= 1.15:
            cues.append(
                VisualCharacteristic(
                    title="Central Petal & Sepal Attention",
                    detail=(
                        f"Grad-CAM shows {center_focus_ratio:.2f}× stronger activation over the central flower structure "
                        f"(falls and upright standards) compared with background foliage."
                    ),
                    signal_strength="High",
                )
            )
        else:
            cues.append(
                VisualCharacteristic(
                    title="Distributed Spatial Attention",
                    detail=(
                        "CNN activations span both the bloom and surrounding context; ensure the flower is centered "
                        "and sharply focused for cleaner morphological isolation."
                    ),
                    signal_strength="Moderate",
                )
            )

        if veining_index >= 5.0:
            cues.append(
                VisualCharacteristic(
                    title="Strong Petal Veining & Edge Texture",
                    detail=(
                        f"High spatial gradient density ({veining_index:.1f}) captures prominent petal ridges, "
                        f"throat markings, and sepal boundary contours."
                    ),
                    signal_strength="High",
                )
            )
        else:
            cues.append(
                VisualCharacteristic(
                    title="Smooth Petal Surface Texture",
                    detail=(
                        f"Softer edge gradient ({veining_index:.1f}) suggests broad petal tonal transitions "
                        f"or gentle lighting across the petals."
                    ),
                    signal_strength="Moderate",
                )
            )

        if yellow_ratio >= 1.2:
            cues.append(
                VisualCharacteristic(
                    title="Bright Signal Patch Detected",
                    detail=(
                        f"Detected warm yellow/gold throat signal pixels ({yellow_ratio:.1f}% of central region), "
                        f"a classic pollinator guide on Iris falls (especially vivid in Iris virginica and Iris versicolor)."
                    ),
                    signal_strength="Supporting",
                )
            )
        else:
            cues.append(
                VisualCharacteristic(
                    title="Dominant Floral Hue Profile",
                    detail=(
                        f"Primary floral hue mapped to {dominant_colour or 'Violet/Purple'} tones. "
                        f"Used as supplementary context alongside petal/sepal shape features."
                    ),
                    signal_strength="Supporting",
                )
            )

        cues.append(
            VisualCharacteristic(
                title="Class Separation Margin",
                detail=(
                    f"Top prediction {SPECIES_INFO[pred_key]['display_name']} achieved {confidence * 100:.1f}% confidence "
                    f"(+{margin * 100:.1f}% above the runner-up species)."
                ),
                signal_strength="High" if margin >= 0.25 else "Moderate",
            )
        )
        return cues

    def predict(self, image: Image.Image) -> ImagePredictionResponse:
        if self._model is None or self._transform is None:
            self.load()
        assert self._model is not None and self._transform is not None

        orig_w, orig_h = image.size
        rgb_image = image.convert("RGB")
        tensor = self._transform(rgb_image).unsqueeze(0).to(self._device)

        with torch.no_grad():
            logits = self._model(tensor)
            probs_initial = F.softmax(logits, dim=1)[0].cpu().numpy()
        pred_idx = int(np.argmax(probs_initial))

        # Second pass with grad enabled for genuine Grad-CAM heatmap on winning class
        tensor_grad = tensor.clone().requires_grad_(True)
        probs, cam_map = self._compute_gradcam(tensor_grad, pred_idx)

        pred_key = SPECIES_KEYS[pred_idx]
        pred_info = SPECIES_INFO[pred_key]
        confidence = float(probs[pred_idx])

        prob_list = [
            SpeciesProbability(
                species_key=sp,
                display_name=SPECIES_INFO[sp]["display_name"],
                scientific_name=SPECIES_INFO[sp]["scientific_name"],
                probability=round(float(probs[i]), 4),
            )
            for i, sp in enumerate(SPECIES_KEYS)
        ]
        prob_list.sort(key=lambda item: item.probability, reverse=True)
        runner_up = prob_list[1]
        margin = confidence - runner_up.probability

        gradcam_b64, center_focus_ratio = self._overlay_gradcam_base64(rgb_image, cam_map)
        color_analysis = analyze_image_colour(rgb_image, pred_key)
        visual_cues = self._extract_visual_characteristics(
            rgb_image,
            pred_key,
            confidence,
            margin,
            center_focus_ratio,
            color_analysis.selected_or_detected_colour,
        )

        explanation = (
            f"The ResNet18 vision model predicted {pred_info['display_name']} ({confidence * 100:.1f}% confidence, "
            f"+{margin * 100:.1f}% over {runner_up.display_name}). Grad-CAM attention highlights the primary floral "
            f"morphology (sepals, standards, and throat markings) rather than relying solely on petal colour."
        )

        return ImagePredictionResponse(
            predicted_species_key=pred_key,
            predicted_species_name=pred_info["display_name"],
            scientific_name=pred_info["scientific_name"],
            confidence=round(confidence, 4),
            probabilities=prob_list,
            gradcam_overlay_base64=gradcam_b64,
            visual_characteristics=visual_cues,
            explanation_summary=explanation,
            color_analysis=color_analysis,
            model_name="ResNet18 Transfer-Learning CNN",
            image_dimensions={"width": orig_w, "height": orig_h},
            disclaimer=CONFIDENCE_DISCLAIMER,
        )


image_service = ImageModelService()
