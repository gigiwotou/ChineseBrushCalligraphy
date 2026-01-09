from PIL import Image, ImageDraw
import math


class RealisticCalligraphyBrush:
    """
    真实书法毛笔模拟器
    从细笔锋开始，随压力变化而变化
    支持压感笔和鼠标输入，实现p5.js风格的流畅笔触
    """
    
    def __init__(self, tip_size=2, max_size=15, hardness=0.3, sensitivity=0.5):
        """
        初始化毛笔参数
        :param tip_size: 笔锋大小（压力为0时的大小）
        :param max_size: 最大笔刷大小（压力为1时的大小）
        :param hardness: 硬度 (0-1, 0为最软，1为最硬)
        :param sensitivity: 压力敏感度 (0.1-1.0, 0.1为最低敏感度，1.0为最高敏感度)
        """
        self.tip_size = tip_size
        self.max_size = max_size
        self.hardness = hardness
        self.moisture = 1.0
        self.ink_reservoir = 1.0
        self.ink_consumption_rate = 0.0001
        
        # 压力敏感度控制
        self.sensitivity = max(0.1, min(1.0, sensitivity))
        
        # 预计算值
        self.size_range = max_size - tip_size
    
    def set_moisture(self, moisture):
        """设置湿润度"""
        self.ink_reservoir = max(0.0, min(1.0, moisture))
        self.moisture = moisture
    
    def set_sensitivity(self, sensitivity):
        """设置压力敏感度"""
        self.sensitivity = max(0.1, min(1.0, sensitivity))
    
    def calculate_size_from_pressure(self, pressure):
        """
        根据压力计算笔刷大小 - 压感值越小笔触越细，最小可达1像素
        :param pressure: 压力值 (0-1)
        :return: 笔刷大小
        """
        if pressure <= 0:
            return 1.0
        
        # 使用指数函数，让压力变化更敏感，尤其是在低压力区域
        exponent = 1.0 + self.sensitivity * 3.0  # 敏感度1.0时，指数为4.0
        
        # 非线性映射，让低压力区域变化更明显
        base_size = 1.0 + (self.max_size - 1.0) * math.pow(pressure, exponent)
        
        # 确保大小在合理范围内
        return max(1.0, min(self.max_size * 2.0, base_size))
    
    def calculate_opacity_from_pressure(self, pressure):
        """根据压力计算透明度"""
        # 使用基于敏感度的幂函数，创造更自然的墨色变化
        power = 1.0 - 0.7 * self.sensitivity
        smooth_pressure = math.pow(pressure, power)
        
        # 压力越大，墨色越浓，同时考虑湿润度
        base_opacity = 120 + int(130 * smooth_pressure * self.moisture)
        return min(255, max(40, base_opacity))
    
    def draw_stroke_with_calligraphy_physics(self, img, points, pressures, color=(0, 0, 0)):
        """
        绘制具有书法物理特性的笔画 - 基于p5.js算法优化
        速度越快，笔触越细；速度慢时，笔触粗
        实现平滑、连续的笔触效果
        
        :param img: PIL图像对象
        :param points: 点的列表 [(x1, y1), (x2, y2), ...]
        :param pressures: 对应的压力值列表
        :param color: 颜色 (R, G, B)
        """
        if len(points) != len(pressures):
            raise ValueError("点的数量和压力值数量必须相等")
        
        if len(points) < 2:
            return
        
        # 物理参数设置
        spring = 0.6  # 弹簧系数，控制笔尖跟随鼠标的弹性
        friction = 0.4  # 摩擦系数，控制运动衰减
        base_size = self.max_size  # 基础笔触大小
        diff = base_size / 10  # 多线条效果的偏移量
        distance_param = 10  # 插值密度，提高线条流畅度
        
        # 初始化物理状态
        x, y = points[0]  # 当前笔尖位置
        ax, ay = 0.0, 0.0  # 加速度
        a = 0.0  # 速度参数，速度越快，a越大
        old_r = base_size  # 上一时刻的半径
        f = 0  # 状态标志
        
        draw = ImageDraw.Draw(img, "RGBA")
        
        # 遍历所有点，保持物理状态连续
        for i in range(1, len(points)):
            current_pressure = pressures[i]
            mX, mY = points[i]
            
            if not f:
                f = 1
                x = mX
                y = mY
            
            # 计算物理加速度
            ax += (mX - x) * spring
            ay += (mY - y) * spring
            ax *= friction
            ay *= friction
            
            # 计算速度参数a
            a += math.sqrt(ax*ax + ay*ay) - a
            a *= 0.6
            
            # 结合压力值计算基础大小
            pressure_factor = self.calculate_size_from_pressure(current_pressure) / self.max_size
            
            # 根据速度计算半径：速度越快，半径越小
            r = base_size * pressure_factor - a
            r = max(1.0, r)
            
            # 插值绘制，确保线条流畅
            for step in range(distance_param):
                old_x, old_y = x, y
                old_r_val = old_r
                
                # 更新位置
                x += ax / distance_param
                y += ay / distance_param
                
                # 平滑过渡半径
                old_r += (r - old_r) / distance_param
                old_r = max(1.0, old_r)
                
                # 绘制主线条
                main_stroke_weight = max(1, int(old_r_val + diff))
                main_color = (*color, 200)
                draw.line([(old_x, old_y), (x, y)], fill=main_color, width=main_stroke_weight)
        
        # 重置物理状态
        ax, ay = 0.0, 0.0
        f = 0
    
    def draw_point(self, img, x, y, pressure, color=(0, 0, 0)):
        """
        绘制单个点 - 支持1像素细笔锋
        :param img: PIL图像对象
        :param x, y: 坐标
        :param pressure: 压力值 (0-1)
        :param color: 颜色 (R, G, B)
        """
        draw = ImageDraw.Draw(img, "RGBA")
        
        size = self.calculate_size_from_pressure(pressure)
        opacity = self.calculate_opacity_from_pressure(pressure)
        
        if size <= 1.0:
            # 1像素细笔锋
            draw.point((x, y), fill=(*color, opacity))
        else:
            # 多层绘制，创造柔和边缘
            num_circles = max(1, int(size / 2))
            
            for i in range(num_circles, 0, -1):
                radius = i * (size / num_circles)
                alpha = int(opacity * (i / num_circles) ** (1.2 - self.hardness * 0.5))
                
                if alpha > 0:
                    bbox = [x - radius, y - radius, x + radius, y + radius]
                    draw.ellipse(bbox, fill=(*color, alpha))


def create_calligraphy_canvas(width=1200, height=800):
    """
    创建书法画布，模拟宣纸效果
    """
    # 创建带有一些纹理的背景，模拟宣纸
    return Image.new('RGB', (width, height), (245, 240, 220))  # 米黄色宣纸


def interpolate_points_and_pressures(start_point, end_point, start_pressure, end_pressure, distance_threshold=2.0):
    """
    在两点之间插值生成更多点，使笔画更平滑
    :param start_point: 起始点 (x, y)
    :param end_point: 结束点 (x, y)
    :param start_pressure: 起始压力
    :param end_pressure: 结束压力
    :param distance_threshold: 距离阈值，超过此距离则插入中间点
    :return: 插值后的点列表和压力列表
    """
    x1, y1 = start_point
    x2, y2 = end_point
    
    # 计算两点间距离
    distance = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
    
    points = [start_point]
    pressures = [start_pressure]
    
    # 如果距离超过阈值，则插入中间点
    if distance > distance_threshold:
        # 确保至少生成一个中间点，提高流畅度
        min_interpolations = 2
        num_interpolations = max(min_interpolations, int(distance / distance_threshold) + 1)
        
        for i in range(1, num_interpolations):
            t = i / num_interpolations
            # 使用平滑插值（余弦插值）
            smooth_t = 0.5 - 0.5 * math.cos(math.pi * t)
            
            interp_x = x1 + smooth_t * (x2 - x1)
            interp_y = y1 + smooth_t * (y2 - y1)
            interp_pressure = start_pressure + smooth_t * (end_pressure - start_pressure)
            
            points.append((interp_x, interp_y))
            pressures.append(interp_pressure)
    
    points.append(end_point)
    pressures.append(end_pressure)
    
    return points, pressures
