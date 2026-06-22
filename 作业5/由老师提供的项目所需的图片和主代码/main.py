import cv2
import numpy as np

def detect_circles(image_path):
    # 读取输入图像
    img = cv2.imread(image_path, cv2.IMREAD_COLOR)

    # 转换图像为灰度
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 使用霍夫圆变换检测圆
    circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, dp=1, minDist=50, param1=200, param2=30, minRadius=10, maxRadius=100)

    if circles is not None:
        # 将检测到的圆形零件加上bounding box
        circles = np.uint16(np.around(circles))
        for i in circles[0, :]:
            center = (i[0], i[1])
            radius = i[2]
            cv2.rectangle(img, (center[0] - radius, center[1] - radius), (center[0] + radius, center[1] + radius), (0, 255, 0), 2)
        return img
    else:
        return None

# 测试
image_path = '4.jpg'  # 输入图像的路径
output_image = detect_circles(image_path)

if output_image is not None:
    cv2.imshow('Detected Circles', output_image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
else:
    print("None")
