from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "运行结果.txt"
OUTPUT = ROOT / "运行结果截图.png"


def load_font(size):
    candidates = [
        Path("C:/Windows/Fonts/consola.ttf"),
        Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/simhei.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def main():
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    font = load_font(24)
    title_font = load_font(28)
    line_height = 36
    width = 1500
    height = 100 + line_height * (len(lines) + 1)

    image = Image.new("RGB", (width, height), "#101418")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, width, 64), fill="#20262d")
    draw.text((28, 16), "PowerShell  |  CPU module run log", font=title_font, fill="#f2f4f8")

    y = 82
    for line in lines:
        color = "#7ee787" if "PASS" in line or "passed" in line else "#d8dee9"
        if "ERROR" in line or "failed" in line:
            color = "#ff7b72"
        draw.text((28, y), line, font=font, fill=color)
        y += line_height

    image.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
