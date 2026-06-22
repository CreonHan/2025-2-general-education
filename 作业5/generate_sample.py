from PIL import Image, ImageDraw, ImageFilter
import random
import os

def create_synthetic_flange(filename="sample_industrial_part.png", size=(400, 400)):
    # 1. 创建金属灰色背景 (代表工作台)
    image = Image.new("RGB", size, (45, 48, 50))
    draw = ImageDraw.Draw(image)
    
    # 2. 绘制金属圆形法兰盘 (中央大圆，灰色)
    center_x, center_y = size[0] // 2, size[1] // 2
    r_flange = 150
    draw.ellipse(
        [center_x - r_flange, center_y - r_flange, center_x + r_flange, center_y + r_flange],
        fill=(160, 165, 170),
        outline=(200, 205, 210),
        width=3
    )
    
    # 3. 绘制法兰盘内壁螺纹圈（同心圆）
    r_inner_rim = 120
    draw.ellipse(
        [center_x - r_inner_rim, center_y - r_inner_rim, center_x + r_inner_rim, center_y + r_inner_rim],
        outline=(100, 105, 110),
        width=1
    )
    
    # 4. 绘制中心大通孔（黑色深孔）
    r_hole = 50
    draw.ellipse(
        [center_x - r_hole, center_y - r_hole, center_x + r_hole, center_y + r_hole],
        fill=(15, 15, 18),
        outline=(60, 62, 65),
        width=2
    )

    # 5. 绘制法兰盘上的4个对称螺栓安装孔 (小圆，黑色)
    bolt_distance = 100
    r_bolt = 18
    bolt_centers = [
        (center_x - bolt_distance, center_y), # 左
        (center_x + bolt_distance, center_y), # 右
        (center_x, center_y - bolt_distance), # 上
        (center_x, center_y + bolt_distance)  # 下
    ]
    
    for bx, by in bolt_centers:
        draw.ellipse(
            [bx - r_bolt, by - r_bolt, bx + r_bolt, by + r_bolt],
            fill=(10, 10, 12),
            outline=(50, 52, 55),
            width=2
        )
        # 在螺栓孔中画一个更小的内圆圈，模拟螺纹特征
        draw.ellipse(
            [bx - r_bolt + 4, by - r_bolt + 4, bx + r_bolt - 4, by + r_bolt - 4],
            outline=(90, 95, 100),
            width=1
        )
        
    # 6. 添加轻微的高斯模糊，使边缘带有抗锯齿效果，更像真实拍摄
    image = image.filter(ImageFilter.GaussianBlur(1.0))
    
    # 7. 保存文件
    image.save(filename)
    print(f"成功生成模拟工业件图像: {filename}")
    print(f"图像尺寸: {size[0]}x{size[1]}")
    print(f"图像中包含的标称圆形元素:")
    print(f"  - 法兰盘外轮廓圆: 1个 (半径 {r_flange}px)")
    print(f"  - 内壁同心圆: 1个 (半径 {r_inner_rim}px)")
    print(f"  - 中心深孔圆: 1个 (半径 {r_hole}px)")
    print(f"  - 螺栓安装孔外圆: 4个 (半径 {r_bolt}px)")
    print(f"  - 螺栓孔内圈螺纹: 4个 (半径 {r_bolt-4}px)")
    print("总计理想圆形特征较多，可根据霍夫变换的阈值和半径过滤检测特定尺寸的圆。")

if __name__ == '__main__':
    create_synthetic_flange()
