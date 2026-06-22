from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "data" / "experiment_config.json"
RESULTS_DIR = ROOT / "results"
LOGS_DIR = ROOT / "logs"


def load_config() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def sign_bits(values: np.ndarray) -> np.ndarray:
    return values >= 0


def orthonormal_basis(matrix: np.ndarray, columns: int) -> np.ndarray:
    q, _ = np.linalg.qr(matrix)
    return q[:, :columns]


def make_stream(seed: int, cfg: dict) -> list[dict[str, np.ndarray]]:
    rng = np.random.default_rng(seed)
    dims = cfg["ambient_dimensions"]
    latent = cfg["latent_dimensions"]
    classes = cfg["classes"]
    phases = cfg["phases"]
    noise_std = cfg["noise_std"]
    drift_strength = cfg["drift_strength"]

    base_basis = orthonormal_basis(rng.normal(size=(dims, latent)), latent)
    target_basis = orthonormal_basis(rng.normal(size=(dims, latent)), latent)
    class_centers = rng.normal(size=(classes, latent)) * 2.4

    def sample_set(basis: np.ndarray, count_per_class: int) -> tuple[np.ndarray, np.ndarray]:
        features = []
        labels = []
        for label in range(classes):
            latent_points = class_centers[label] + rng.normal(
                scale=noise_std, size=(count_per_class, latent)
            )
            observed = latent_points @ basis.T
            observed += rng.normal(scale=0.12, size=observed.shape)
            features.append(observed)
            labels.extend([label] * count_per_class)
        x = np.vstack(features)
        y = np.asarray(labels, dtype=np.int16)
        order = rng.permutation(len(y))
        return x[order].astype(np.float64), y[order]

    stream = []
    for phase in range(phases):
        alpha = min(1.0, phase * drift_strength)
        mixed = (1.0 - alpha) * base_basis + alpha * target_basis
        basis = orthonormal_basis(mixed, latent)
        adapt_x, adapt_y = sample_set(basis, cfg["adaptation_samples_per_class"])
        db_x, db_y = sample_set(basis, cfg["database_samples_per_class"])
        query_x, query_y = sample_set(basis, cfg["query_samples_per_class"])
        stream.append(
            {
                "adapt_x": adapt_x,
                "adapt_y": adapt_y,
                "db_x": db_x,
                "db_y": db_y,
                "query_x": query_x,
                "query_y": query_y,
            }
        )
    return stream


@dataclass
class HashModel:
    mean: np.ndarray
    projection: np.ndarray
    rotation: np.ndarray

    def encode(self, x: np.ndarray) -> np.ndarray:
        return sign_bits((x - self.mean) @ self.projection @ self.rotation)

    @property
    def memory_kb(self) -> float:
        return (self.mean.nbytes + self.projection.nbytes + self.rotation.nbytes) / 1024.0


def fit_itq(x: np.ndarray, bits: int, iterations: int, seed: int) -> HashModel:
    mean = x.mean(axis=0, keepdims=True)
    centered = x - mean
    covariance = centered.T @ centered / max(1, len(centered) - 1)
    eigenvalues, eigenvectors = np.linalg.eigh(covariance)
    projection = eigenvectors[:, np.argsort(eigenvalues)[::-1][:bits]]
    reduced = centered @ projection

    rng = np.random.default_rng(seed)
    rotation = orthonormal_basis(rng.normal(size=(bits, bits)), bits)
    for _ in range(iterations):
        binary = np.where(reduced @ rotation >= 0, 1.0, -1.0)
        u, _, vt = np.linalg.svd(reduced.T @ binary, full_matrices=False)
        rotation = u @ vt
    return HashModel(mean, projection, rotation)


def make_lsh(dims: int, bits: int, seed: int) -> HashModel:
    rng = np.random.default_rng(seed)
    projection = rng.normal(size=(dims, bits))
    projection /= np.linalg.norm(projection, axis=0, keepdims=True) + 1e-12
    return HashModel(
        mean=np.zeros((1, dims), dtype=np.float64),
        projection=projection.astype(np.float64),
        rotation=np.eye(bits, dtype=np.float64),
    )


def mean_average_precision_at_k(
    query_codes: np.ndarray,
    query_labels: np.ndarray,
    db_codes: np.ndarray,
    db_labels: np.ndarray,
    k: int,
) -> float:
    scores = []
    for code, label in zip(query_codes, query_labels):
        distances = np.count_nonzero(db_codes != code, axis=1)
        order = np.argsort(distances, kind="stable")[:k]
        relevant = db_labels[order] == label
        total_relevant = int(np.count_nonzero(db_labels == label))
        denominator = min(total_relevant, k)
        if denominator == 0:
            scores.append(0.0)
            continue
        precision = np.cumsum(relevant) / np.arange(1, len(relevant) + 1)
        scores.append(float(np.sum(precision * relevant) / denominator))
    return float(np.mean(scores))


def evaluate(model: HashModel, phase_data: dict, cutoff: int) -> float:
    db_codes = model.encode(phase_data["db_x"])
    query_codes = model.encode(phase_data["query_x"])
    return mean_average_precision_at_k(
        query_codes,
        phase_data["query_y"],
        db_codes,
        phase_data["db_y"],
        cutoff,
    )


def run_experiment(cfg: dict) -> pd.DataFrame:
    rows: list[dict] = []
    log_lines = []
    for seed in cfg["seeds"]:
        stream = make_stream(seed, cfg)
        for bits in cfg["code_lengths"]:
            phase0_x = stream[0]["adapt_x"]

            start = time.perf_counter()
            static_model = fit_itq(
                phase0_x, bits, cfg["itq_iterations"], seed + bits * 100
            )
            static_fit_ms = (time.perf_counter() - start) * 1000
            lsh_model = make_lsh(cfg["ambient_dimensions"], bits, seed + bits)

            previous_adapt = None
            for phase, phase_data in enumerate(stream):
                if previous_adapt is None:
                    window = phase_data["adapt_x"]
                else:
                    window = np.vstack([previous_adapt, phase_data["adapt_x"]])

                start = time.perf_counter()
                adaptive_model = fit_itq(
                    window,
                    bits,
                    cfg["itq_iterations"],
                    seed + bits * 1000 + phase,
                )
                adaptive_fit_ms = (time.perf_counter() - start) * 1000
                previous_adapt = phase_data["adapt_x"]

                models = [
                    ("LSH-Fixed", lsh_model, 0.0),
                    (
                        "ITQ-Static",
                        static_model,
                        static_fit_ms if phase == 0 else 0.0,
                    ),
                    ("ITQ-Adaptive", adaptive_model, adaptive_fit_ms),
                ]
                for method, model, update_ms in models:
                    map_score = evaluate(model, phase_data, cfg["map_cutoff"])
                    rows.append(
                        {
                            "seed": seed,
                            "bits": bits,
                            "phase": phase,
                            "drift_level": min(1.0, phase * cfg["drift_strength"]),
                            "method": method,
                            "map_at_50": map_score,
                            "update_time_ms": update_ms,
                            "model_memory_kb": model.memory_kb,
                        }
                    )
                    log_lines.append(
                        f"seed={seed} bits={bits} phase={phase} method={method} "
                        f"mAP@50={map_score:.4f} update_ms={update_ms:.3f}"
                    )

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    (LOGS_DIR / "experiment_execution.log").write_text(
        "\n".join(log_lines) + "\n", encoding="utf-8"
    )
    return pd.DataFrame(rows)


def aggregate_results(raw: pd.DataFrame) -> pd.DataFrame:
    return (
        raw.groupby(["bits", "phase", "drift_level", "method"], as_index=False)
        .agg(
            map_mean=("map_at_50", "mean"),
            map_std=("map_at_50", "std"),
            update_time_ms_mean=("update_time_ms", "mean"),
            update_time_ms_std=("update_time_ms", "std"),
            model_memory_kb_mean=("model_memory_kb", "mean"),
        )
        .sort_values(["bits", "phase", "method"])
    )


def load_font(size: int, bold: bool = False):
    candidates = [
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        Path("C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def draw_line_chart(summary: pd.DataFrame, bits: int, output: Path) -> None:
    width, height = 1400, 820
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    title_font = load_font(36, bold=True)
    label_font = load_font(24)
    small_font = load_font(20)
    colors = {
        "LSH-Fixed": "#6B7280",
        "ITQ-Static": "#DC2626",
        "ITQ-Adaptive": "#2563EB",
    }
    left, top, right, bottom = 120, 110, 1320, 700
    draw.text((width / 2, 42), f"Retrieval Accuracy under Drift ({bits}-bit)", fill="#111827", font=title_font, anchor="mm")
    draw.line((left, top, left, bottom), fill="#111827", width=3)
    draw.line((left, bottom, right, bottom), fill="#111827", width=3)

    y_min, y_max = 0.0, 1.0
    for tick in range(0, 11, 2):
        value = tick / 10
        y = bottom - (value - y_min) / (y_max - y_min) * (bottom - top)
        draw.line((left, y, right, y), fill="#E5E7EB", width=1)
        draw.text((left - 18, y), f"{value:.1f}", fill="#374151", font=small_font, anchor="rm")
    phases = sorted(summary["phase"].unique())
    for phase in phases:
        x = left + phase / max(phases) * (right - left)
        draw.text((x, bottom + 18), str(phase), fill="#374151", font=small_font, anchor="ma")

    subset = summary[summary["bits"] == bits]
    for method, color in colors.items():
        method_rows = subset[subset["method"] == method].sort_values("phase")
        points = []
        for _, row in method_rows.iterrows():
            x = left + row["phase"] / max(phases) * (right - left)
            y = bottom - row["map_mean"] * (bottom - top)
            points.append((x, y))
        if len(points) > 1:
            draw.line(points, fill=color, width=6)
        for point in points:
            x, y = point
            draw.ellipse((x - 7, y - 7, x + 7, y + 7), fill=color)

    draw.text(((left + right) / 2, height - 45), "Drift phase", fill="#111827", font=label_font, anchor="mm")
    draw.text((18, (top + bottom) / 2), "mAP@50", fill="#111827", font=label_font, anchor="lm")
    legend_y = 88
    legend_x = 790
    for idx, (method, color) in enumerate(colors.items()):
        x = legend_x + idx * 195
        draw.line((x, legend_y, x + 40, legend_y), fill=color, width=6)
        draw.text((x + 48, legend_y), method, fill="#111827", font=small_font, anchor="lm")
    image.save(output, quality=95)


def draw_summary_chart(summary: pd.DataFrame, output: Path) -> None:
    final = summary[summary["phase"] >= 3].groupby("method", as_index=False).agg(
        map_mean=("map_mean", "mean"),
        update_ms=("update_time_ms_mean", "mean"),
    )
    methods = ["LSH-Fixed", "ITQ-Static", "ITQ-Adaptive"]
    colors = ["#6B7280", "#DC2626", "#2563EB"]
    width, height = 1300, 720
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    title_font = load_font(34, bold=True)
    label_font = load_font(22)
    small_font = load_font(19)
    draw.text((width / 2, 42), "Post-drift Accuracy and Update Cost", fill="#111827", font=title_font, anchor="mm")

    chart_top, chart_bottom = 120, 600
    for idx, method in enumerate(methods):
        row = final[final["method"] == method].iloc[0]
        x0 = 160 + idx * 370
        x1 = x0 + 190
        bar_height = float(row["map_mean"]) * (chart_bottom - chart_top)
        draw.rectangle((x0, chart_bottom - bar_height, x1, chart_bottom), fill=colors[idx])
        draw.text(((x0 + x1) / 2, chart_bottom - bar_height - 16), f"{row['map_mean']:.3f}", fill="#111827", font=label_font, anchor="ms")
        draw.text(((x0 + x1) / 2, chart_bottom + 24), method, fill="#111827", font=label_font, anchor="ma")
        draw.text(((x0 + x1) / 2, chart_bottom + 62), f"update {row['update_ms']:.2f} ms/phase", fill="#4B5563", font=small_font, anchor="ma")
    draw.line((100, chart_bottom, 1210, chart_bottom), fill="#111827", width=3)
    draw.text((18, (chart_top + chart_bottom) / 2), "Mean mAP@50", fill="#111827", font=label_font, anchor="lm")
    image.save(output, quality=95)


def main() -> None:
    cfg = load_config()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    raw = run_experiment(cfg)
    summary = aggregate_results(raw)
    raw.to_csv(RESULTS_DIR / "raw_results.csv", index=False, float_format="%.8f")
    summary.to_csv(RESULTS_DIR / "summary_results.csv", index=False, float_format="%.8f")
    for bits in cfg["code_lengths"]:
        draw_line_chart(summary, bits, RESULTS_DIR / f"map_over_drift_{bits}bit.png")
    draw_summary_chart(summary, RESULTS_DIR / "post_drift_summary.png")

    post_drift = (
        raw[raw["phase"] >= 3]
        .groupby(["bits", "method"], as_index=False)
        .agg(
            map_mean=("map_at_50", "mean"),
            map_std=("map_at_50", "std"),
            update_time_ms=("update_time_ms", "mean"),
            memory_kb=("model_memory_kb", "mean"),
        )
    )
    post_drift.to_csv(
        RESULTS_DIR / "post_drift_comparison.csv", index=False, float_format="%.8f"
    )
    print(post_drift.to_string(index=False))


if __name__ == "__main__":
    main()
