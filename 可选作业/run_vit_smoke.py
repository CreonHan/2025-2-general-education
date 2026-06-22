import sys
import time
from pathlib import Path

import torch


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "MLLM_from_scratch_with_extension"
sys.path.insert(0, str(PROJECT))

from vision_transformer.vit import ViT


def main():
    torch.manual_seed(2026)
    device = torch.device("cpu")

    model = ViT(
        img_size=32,
        patch_size=4,
        in_channels=3,
        d_model=128,
        num_layers=2,
        n_heads=4,
        d_ff=256,
        num_classes=10,
        dropout=0.1,
    ).to(device)

    images = torch.randn(4, 3, 32, 32, device=device)
    labels = torch.tensor([0, 1, 2, 3], device=device)

    started = time.perf_counter()
    logits = model(images)
    loss = torch.nn.functional.cross_entropy(logits, labels)
    loss.backward()
    elapsed = time.perf_counter() - started

    probabilities = torch.softmax(logits.detach(), dim=-1)
    predictions = probabilities.argmax(dim=-1)
    parameter_count = sum(p.numel() for p in model.parameters())
    gradient_ok = model.patch_embedding.projection.weight.grad is not None

    print("MLLM_from_scratch_with_extension: ViT CPU smoke run")
    print(f"PyTorch version: {torch.__version__}")
    print(f"Device: {device}")
    print(f"Input shape: {tuple(images.shape)}")
    print("Patch grid: 8 x 8, token sequence: 64 patches + 1 CLS")
    print(f"Logits shape: {tuple(logits.shape)}")
    print(f"Predicted class indices: {predictions.tolist()}")
    print(f"Cross-entropy loss: {loss.item():.6f}")
    print(f"Trainable parameters: {parameter_count:,}")
    print(f"Patch projection gradient available: {gradient_ok}")
    print(f"Forward + backward elapsed: {elapsed:.3f} s")
    print("RESULT: PASS")


if __name__ == "__main__":
    main()
