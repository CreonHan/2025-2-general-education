"""作业5：使用老师提供的 OpenCV 霍夫圆检测代码完成实验。

默认对老师提供的 3.jpg 进行两次检测：
1. 原始参数：复现老师给出的 main.py；
2. 优化参数：加入高斯滤波并提高累加器阈值，减少面板圆角误检。
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import numpy as np


ROOT = Path(__file__).resolve().parent
TEACHER_ASSET_DIR = ROOT / "由老师提供的项目所需的图片和主代码"
DEFAULT_IMAGE = TEACHER_ASSET_DIR / "3.jpg"
DEFAULT_OUTPUT_DIR = ROOT / "实验结果"


ORIGINAL_PARAMS = {
    "dp": 1.0,
    "minDist": 50,
    "param1": 200,
    "param2": 30,
    "minRadius": 10,
    "maxRadius": 100,
}

OPTIMIZED_PARAMS = {
    "dp": 1.2,
    "minDist": 50,
    "param1": 120,
    "param2": 45,
    "minRadius": 12,
    "maxRadius": 90,
}


def detect_circles(
    image_path: Path,
    *,
    optimized: bool,
) -> tuple[np.ndarray, list[dict[str, int]]]:
    """检测圆并返回标注后的图像和圆参数。"""
    image = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
    if image is None:
        raise FileNotFoundError(f"无法读取图像：{image_path}")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    params = OPTIMIZED_PARAMS if optimized else ORIGINAL_PARAMS

    if optimized:
        gray = cv2.GaussianBlur(gray, (5, 5), 1.2)

    circles = cv2.HoughCircles(
        gray,
        cv2.HOUGH_GRADIENT,
        **params,
    )

    detections: list[dict[str, int]] = []
    if circles is not None:
        rounded = np.round(circles[0]).astype(int)
        rounded = sorted(rounded, key=lambda item: (item[0], item[1]))

        for index, (x_value, y_value, radius_value) in enumerate(
            rounded, start=1
        ):
            x, y, radius = map(int, (x_value, y_value, radius_value))
            detections.append(
                {"id": index, "center_x": x, "center_y": y, "radius": radius}
            )

            # 保留老师代码要求的 bounding box，同时画圆和圆心便于核验。
            cv2.rectangle(
                image,
                (x - radius, y - radius),
                (x + radius, y + radius),
                (0, 255, 0),
                2,
            )
            cv2.circle(image, (x, y), radius, (0, 0, 255), 2)
            cv2.circle(image, (x, y), 2, (255, 0, 0), 3)
            cv2.putText(
                image,
                f"Circle {index}",
                (max(0, x - radius), max(15, y - radius - 5)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                (255, 0, 0),
                1,
                cv2.LINE_AA,
            )

    mode = "optimized" if optimized else "original"
    cv2.putText(
        image,
        f"{mode}: {len(detections)} circle(s)",
        (8, 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (0, 0, 255),
        2,
        cv2.LINE_AA,
    )
    return image, detections


def run_experiment(image_path: Path, output_dir: Path) -> dict[str, object]:
    """运行原参数与优化参数，并保存图片和 JSON 记录。"""
    output_dir.mkdir(parents=True, exist_ok=True)
    result: dict[str, object] = {
        "input_image": str(image_path),
        "experiments": {},
    }

    for mode, optimized, params in (
        ("original", False, ORIGINAL_PARAMS),
        ("optimized", True, OPTIMIZED_PARAMS),
    ):
        annotated, detections = detect_circles(image_path, optimized=optimized)
        output_path = output_dir / f"{image_path.stem}_{mode}.jpg"
        if not cv2.imwrite(str(output_path), annotated):
            raise OSError(f"无法保存结果图：{output_path}")

        result["experiments"][mode] = {
            "parameters": params,
            "circle_count": len(detections),
            "circles": detections,
            "output_image": str(output_path),
        }

    json_path = output_dir / f"{image_path.stem}_result.json"
    json_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return result


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="工业图像霍夫圆检测实验")
    parser.add_argument(
        "image",
        nargs="?",
        type=Path,
        default=DEFAULT_IMAGE,
        help="输入图片，默认使用老师提供的 3.jpg",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="结果输出目录",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    image_path = args.image.resolve()
    result = run_experiment(image_path, args.output_dir.resolve())

    original_count = result["experiments"]["original"]["circle_count"]
    optimized_count = result["experiments"]["optimized"]["circle_count"]
    print(f"输入图像：{image_path}")
    print(f"老师原参数检测数量：{original_count}")
    print(f"优化参数检测数量：{optimized_count}")
    print(f"结果目录：{args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
