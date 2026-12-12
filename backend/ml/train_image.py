"""Train a PyTorch ResNet18 transfer-learning image classifier on the labeled Iris photo dataset."""

from __future__ import annotations

import copy
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from PIL import Image
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms

matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.config import (
    ARTIFACTS_DIR,
    IMAGE_MANIFEST_PATH,
    IMAGE_METRICS_PATH,
    IMAGE_MODEL_PATH,
    PLOTS_DIR,
    RAW_IMAGES_DIR,
    SPECIES_KEYS,
)

IMAGE_SIZE = 224
BATCH_SIZE = 16
EPOCHS = 14
SEED = 42


def set_seed(seed: int = SEED) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)


class IrisImageDataset(Dataset):
    def __init__(self, frame: pd.DataFrame, transform: transforms.Compose) -> None:
        self.frame = frame.reset_index(drop=True)
        self.transform = transform
        self.class_to_idx = {sp: i for i, sp in enumerate(SPECIES_KEYS)}

    def __len__(self) -> int:
        return len(self.frame)

    def __getitem__(self, idx: int) -> tuple[torch.Tensor, int]:
        row = self.frame.iloc[idx]
        img_path = RAW_IMAGES_DIR / row["relative_path"]
        with Image.open(img_path) as im:
            rgb = im.convert("RGB")
        tensor = self.transform(rgb)
        label = self.class_to_idx[row["species"]]
        return tensor, label


def build_model(num_classes: int = 3) -> nn.Module:
    weights = models.ResNet18_Weights.DEFAULT
    model = models.resnet18(weights=weights)
    # Freeze stem through layer3 to prevent overfitting on a medium botanical dataset
    for name, param in model.named_parameters():
        if not (name.startswith("layer4") or name.startswith("fc")):
            param.requires_grad = False
    in_features = model.fc.in_features
    model.fc = nn.Sequential(
        nn.Dropout(p=0.45),
        nn.Linear(in_features, num_classes),
    )
    return model


def evaluate_loader(model: nn.Module, loader: DataLoader, criterion: nn.Module, device: torch.device):
    model.eval()
    total_loss = 0.0
    all_preds: list[int] = []
    all_targets: list[int] = []
    with torch.no_grad():
        for x, y in loader:
            x, y = x.to(device), y.to(device)
            logits = model(x)
            loss = criterion(logits, y)
            total_loss += float(loss.item()) * x.size(0)
            preds = logits.argmax(dim=1).cpu().tolist()
            all_preds.extend(preds)
            all_targets.extend(y.cpu().tolist())
    avg_loss = total_loss / max(len(all_targets), 1)
    acc = float(accuracy_score(all_targets, all_preds))
    return avg_loss, acc, np.array(all_targets), np.array(all_preds)


def save_plots(history: list[dict], cm: np.ndarray) -> dict[str, str]:
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Training curves
    epochs = [h["epoch"] for h in history]
    train_acc = [h["train_accuracy"] * 100 for h in history]
    val_acc = [h["val_accuracy"] * 100 for h in history]
    train_loss = [h["train_loss"] for h in history]
    val_loss = [h["val_loss"] for h in history]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 4.0), dpi=160)
    ax1.plot(epochs, train_acc, marker="o", label="Train Acc (%)", color="#7C3AED")
    ax1.plot(epochs, val_acc, marker="s", label="Val Acc (%)", color="#2563EB")
    ax1.set_title("CNN Training & Validation Accuracy", fontsize=10, fontweight="bold", color="#1E1B4B")
    ax1.set_xlabel("Epoch")
    ax1.set_ylabel("Accuracy (%)")
    ax1.legend(frameon=False, fontsize=8.5)
    ax1.grid(linestyle="--", alpha=0.35)

    ax2.plot(epochs, train_loss, marker="o", label="Train Loss", color="#7C3AED")
    ax2.plot(epochs, val_loss, marker="s", label="Val Loss", color="#2563EB")
    ax2.set_title("CNN Training & Validation Loss", fontsize=10, fontweight="bold", color="#1E1B4B")
    ax2.set_xlabel("Epoch")
    ax2.set_ylabel("Cross-Entropy Loss")
    ax2.legend(frameon=False, fontsize=8.5)
    ax2.grid(linestyle="--", alpha=0.35)

    fig.tight_layout()
    curves_path = PLOTS_DIR / "image_training_curves.png"
    fig.savefig(curves_path)
    plt.close(fig)

    # 2. Confusion matrix
    fig, ax = plt.subplots(figsize=(5.6, 4.6), dpi=160)
    im = ax.imshow(cm, cmap="Purples")
    labels = ["Setosa", "Versicolor", "Virginica"]
    ax.set_xticks(range(3))
    ax.set_yticks(range(3))
    ax.set_xticklabels(labels, fontsize=10)
    ax.set_yticklabels(labels, fontsize=10)
    ax.set_xlabel("Predicted Species", fontsize=10, color="#312E81")
    ax.set_ylabel("True Species", fontsize=10, color="#312E81")
    ax.set_title("Image Test Confusion Matrix (ResNet18)", fontsize=11, fontweight="bold", color="#1E1B4B")
    thresh = cm.max() / 2.0 if cm.max() > 0 else 0.5
    for i in range(3):
        for j in range(3):
            ax.text(
                j,
                i,
                str(cm[i, j]),
                ha="center",
                va="center",
                color="white" if cm[i, j] > thresh else "#1E1B4B",
                fontsize=12,
                fontweight="bold",
            )
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    cm_path = PLOTS_DIR / "image_confusion_matrix.png"
    fig.savefig(cm_path)
    plt.close(fig)

    return {
        "training_curves": "/static/plots/image_training_curves.png",
        "confusion_matrix": "/static/plots/image_confusion_matrix.png",
    }


def main() -> None:
    set_seed()
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    if not IMAGE_MANIFEST_PATH.exists():
        raise FileNotFoundError(f"Missing image manifest at {IMAGE_MANIFEST_PATH}. Run download_images.py first.")

    df = pd.read_csv(IMAGE_MANIFEST_PATH)
    train_df = df[df["split"] == "train"]
    val_df = df[df["split"] == "val"]
    test_df = df[df["split"] == "test"]

    print(f"Image dataset splits -> train: {len(train_df)}, val: {len(val_df)}, test: {len(test_df)}")

    imagenet_mean = [0.485, 0.456, 0.406]
    imagenet_std = [0.229, 0.224, 0.225]

    train_tf = transforms.Compose(
        [
            transforms.RandomResizedCrop(IMAGE_SIZE, scale=(0.75, 1.0)),
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.RandomRotation(degrees=18),
            transforms.ColorJitter(brightness=0.15, contrast=0.15, saturation=0.15, hue=0.03),
            transforms.ToTensor(),
            transforms.Normalize(mean=imagenet_mean, std=imagenet_std),
        ]
    )
    eval_tf = transforms.Compose(
        [
            transforms.Resize(256),
            transforms.CenterCrop(IMAGE_SIZE),
            transforms.ToTensor(),
            transforms.Normalize(mean=imagenet_mean, std=imagenet_std),
        ]
    )

    train_loader = DataLoader(IrisImageDataset(train_df, train_tf), batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(IrisImageDataset(val_df, eval_tf), batch_size=BATCH_SIZE, shuffle=False)
    test_loader = DataLoader(IrisImageDataset(test_df, eval_tf), batch_size=BATCH_SIZE, shuffle=False)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Training ResNet18 image classifier on device: {device}")

    model = build_model(num_classes=len(SPECIES_KEYS)).to(device)
    criterion = nn.CrossEntropyLoss(label_smoothing=0.05)
    optimizer = torch.optim.AdamW(
        [
            {"params": model.layer4.parameters(), "lr": 1e-4},
            {"params": model.fc.parameters(), "lr": 5e-4},
        ],
        weight_decay=3e-2,
    )
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=EPOCHS)

    best_val_acc = -1.0
    best_val_loss = float("inf")
    best_weights = copy.deepcopy(model.state_dict())
    history: list[dict] = []

    for epoch in range(1, EPOCHS + 1):
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0
        for x, y in train_loader:
            x, y = x.to(device), y.to(device)
            optimizer.zero_grad()
            logits = model(x)
            loss = criterion(logits, y)
            loss.backward()
            optimizer.step()

            running_loss += float(loss.item()) * x.size(0)
            correct += int((logits.argmax(dim=1) == y).sum().item())
            total += x.size(0)

        scheduler.step()
        train_loss = running_loss / max(total, 1)
        train_acc = correct / max(total, 1)
        val_loss, val_acc, _, _ = evaluate_loader(model, val_loader, criterion, device)

        history.append(
            {
                "epoch": epoch,
                "train_loss": round(train_loss, 4),
                "train_accuracy": round(train_acc, 4),
                "val_loss": round(val_loss, 4),
                "val_accuracy": round(val_acc, 4),
            }
        )
        print(
            f"Epoch {epoch:02d}/{EPOCHS} | "
            f"train_loss={train_loss:.4f} train_acc={train_acc:.4f} | "
            f"val_loss={val_loss:.4f} val_acc={val_acc:.4f}"
        )

        if val_acc > best_val_acc or (val_acc == best_val_acc and val_loss < best_val_loss):
            best_val_acc = val_acc
            best_val_loss = val_loss
            best_weights = copy.deepcopy(model.state_dict())

    model.load_state_dict(best_weights)
    test_loss, test_acc, y_true, y_pred = evaluate_loader(model, test_loader, criterion, device)

    cm = confusion_matrix(y_true, y_pred)
    report = classification_report(y_true, y_pred, target_names=SPECIES_KEYS, output_dict=True)
    plots = save_plots(history, cm)

    torch.save(
        {
            "architecture": "resnet18",
            "state_dict": best_weights,
            "species_keys": SPECIES_KEYS,
            "image_size": IMAGE_SIZE,
            "imagenet_mean": imagenet_mean,
            "imagenet_std": imagenet_std,
        },
        IMAGE_MODEL_PATH,
    )

    species_counts = {
        sp: {
            "total": int((df["species"] == sp).sum()),
            "train": int((train_df["species"] == sp).sum()),
            "val": int((val_df["species"] == sp).sum()),
            "test": int((test_df["species"] == sp).sum()),
        }
        for sp in SPECIES_KEYS
    }

    metrics_payload = {
        "architecture": "ResNet18 (ImageNet Transfer Learning, Layer3+Layer4+FC Fine-Tuned)",
        "dataset": {
            "name": "iNaturalist Research-Grade Iris Flower Image Dataset",
            "source": "iNaturalist API (quality_grade=research)",
            "total_images": int(len(df)),
            "train_images": int(len(train_df)),
            "val_images": int(len(val_df)),
            "test_images": int(len(test_df)),
            "species_counts": species_counts,
            "note": "Completely separate photographic dataset from Fisher's 150-record numerical Iris dataset.",
        },
        "best_val_accuracy": round(float(best_val_acc), 4),
        "test_loss": round(float(test_loss), 4),
        "test_accuracy": round(float(test_acc), 4),
        "test_precision_macro": round(float(precision_score(y_true, y_pred, average="macro")), 4),
        "test_recall_macro": round(float(recall_score(y_true, y_pred, average="macro")), 4),
        "test_f1_macro": round(float(f1_score(y_true, y_pred, average="macro")), 4),
        "confusion_matrix": cm.tolist(),
        "per_class_report": {
            sp: {
                "precision": round(float(report[sp]["precision"]), 4),
                "recall": round(float(report[sp]["recall"]), 4),
                "f1_score": round(float(report[sp]["f1-score"]), 4),
                "support": int(report[sp]["support"]),
            }
            for sp in SPECIES_KEYS
        },
        "training_history": history,
        "plots": plots,
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }
    with open(IMAGE_METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(metrics_payload, f, indent=2)

    print(f"Held-out image test accuracy: {test_acc:.4f}")
    print(f"Saved PyTorch model -> {IMAGE_MODEL_PATH}")
    print(f"Saved image metrics -> {IMAGE_METRICS_PATH}")


if __name__ == "__main__":
    main()
