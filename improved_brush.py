import numpy as np
from PIL import Image, ImageDraw
import math


class EnhancedBrushSimulator:
    """
    增强的毛笔模拟器
    实现更真实的物理特性，从细笔锋开始随压力变大
    """
    
    def __init__(self, base_size=10, hardness=0.3, ink_density=1.0):
        """
        初始化毛笔参数
        :param base_size: 笔刷基础大小（压力为0时的大小）
        :param hardness: 笔刷硬度 (0-1, 0为最软，1为最硬)
        :param ink_density: 墨水浓度
        """
        self.base_size = base_size  # 压力为0时的笔刷大小
        self.max_size_multiplier = 3.0  # 最大倍数，压力为1时的放大倍数
        self.hardness = max(0.0, min(1.0, hardness))
        self.ink_density = ink_density
        self.moisture = 1.0  # 湿润度 (0-1)
        
        # 毛笔纤维参数
        self.fiber_randomness = 0.2  # 纤维随机性
        self.edge_softness = 1.0 - self.hardness * 0.7  # 边缘软硬度
    
    def set_moisture(self, moisture):
        """设置湿润度"""
        self.moisture = max(0.0, min(1.0, moisture))
    
    def calculate_brush_properties(self, pressure):
        """
        根据压力计算笔刷属性
        :param pressure: 压力值 (0-1)
        :return: (size, opacity)
        """
        # 笔刷大小：从base_size开始，随压力增大而增大
        size = self.base_size * (1 + pressure * self.max_size_multiplier)
        
        # 透明度：压力越大，墨色越浓
        # 考虑湿润度影响
        opacity = int(150 * pressure * self.moisture + 80)
        opacity = min(255, max(50, opacity))  # 确保最小透明度
        
        return size, opacity
    
    def draw_point_with_pressure(self, img, x, y, pressure, color=(0, 0, 0)):
        """
        根据压力绘制点，从细笔锋开始
        :param img: PIL图像对象
        :param x: x坐标
        :param y: y坐标
        :param pressure: 压力值 (0-1)
        :param color: 颜色 (R, G, B)
        """
        draw = ImageDraw.Draw(img, "RGBA")
        
        size, opacity = self.calculate_brush_properties(pressure)
        
        # 使用多个同心圆来创建柔和的边缘效果
        num_layers = max(2, int(size / 4))  # 减少层数以提高性能
        
        for i in range(num_layers, 0, -1):
            radius = i * (size / num_layers)
            # 根据硬度调整透明度衰减
            softness_factor = self.edge_softness * 0.5 + 0.5
            alpha = int(opacity * ((i / num_layers) ** (softness_factor + 0.5)))
            
            if alpha > 0:
                layer_color = (*color, alpha)
                bbox = [x - radius, y - radius, x + radius, y + radius]
                draw.ellipse(bbox, fill=layer_color)
    
    def draw_stroke_smooth_optimized(self, img, points, pressures, color=(0, 0, 0)):
        """
        绘制平滑的笔画，优化性能
        :param img: PIL图像对象
        :param points: 点的列表 [(x1, y1), (x2, y2), ...]
        :param pressures: 对应的压力值列表
        :param color: 颜色 (R, G, B)
        """
        if len(points) != len(pressures):
            raise ValueError("点的数量和压力值数量必须相等")
        
        if len(points) < 2:
            return
        
        # 简化处理：直接绘制每个点，但根据相邻点调整方向
        for i, ((x, y), pressure) in enumerate(zip(points, pressures)):
            self.draw_point_with_pressure(img, x, y, pressure, color)


class RealisticCalligraphyBrush:
    """
    真实书法毛笔模拟器
    从细笔锋开始，随压力变化而变化
    """
    
    def __init__(self, tip_size=2, max_size=15, hardness=0.3, sensitivity=0.5):
        """
        :param tip_size: 笔锋大小（压力为0时的大小）
        :param max_size: 最大笔刷大小（压力为1时的大小）
        :param hardness: 硬度
        :param sensitivity: 压力敏感度 (0.1-1.0, 0.1为最低敏感度，1.0为最高敏感度)
        """
        self.tip_size = tip_size
        self.max_size = max_size
        self.base_size = tip_size  # 基础大小即为笔锋大小
        self.hardness = hardness
        self.moisture = 1.0
        self.ink_consumption_rate = 0.0001
        self.ink_reservoir = 1.0
        
        # 压力敏感度控制
        self.sensitivity = max(0.1, min(1.0, sensitivity))
        
        # 预计算一些值以提高性能
        self.size_range = max_size - tip_size
    
    def set_moisture(self, moisture):
        self.ink_reservoir = max(0.0, min(1.0, moisture))
        self.moisture = moisture
    
    def set_sensitivity(self, sensitivity):
        """设置压力敏感度"""
        self.sensitivity = max(0.1, min(1.0, sensitivity))
    
    def calculate_size_from_pressure(self, pressure):
        """
        根据压力计算笔刷大小 - 压感值越小笔触越细，最小可达1像素
        :param pressure: 压力值 (0-1)
        :return: size
        """
        # 特殊处理：当压力为0时，笔触大小为1像素
        if pressure <= 0:
            return 1.0
        
        # 当压力大于0时，最细可以到1像素，压力越大，笔触越粗
        # 使用指数函数，让压力变化更敏感，尤其是在低压力区域
        # 敏感度越高，指数越大，曲线越陡峭，压力变化效果越明显
        exponent = 1.0 + self.sensitivity * 3.0  # 敏感度1.0时，指数为4.0
        
        # 基础大小：当压力为0时为1像素，压力为1时为max_size
        # 使用非线性映射，让低压力区域变化更明显
        base_size = 1.0 + (self.max_size - 1.0) * math.pow(pressure, exponent)
        
        # 确保大小在合理范围内
        final_size = max(1.0, min(self.max_size * 2.0, base_size))
        
        return final_size
    
    def calculate_opacity_from_pressure(self, pressure):
        """根据压力计算透明度 - 使用可配置的敏感度"""
        # 使用基于敏感度的幂函数
        power = 1.0 - 0.7 * self.sensitivity
        smooth_pressure = math.pow(pressure, power)
        # 压力越大，颜色越深，同时考虑湿润度
        base_opacity = 120 + int(130 * smooth_pressure * self.moisture)
        return min(255, max(40, base_opacity))
    
    def draw_point_with_texture(self, img, x, y, pressure, color=(0, 0, 0)):
        """绘制带纹理的点 - 支持1像素细笔锋"""
        draw = ImageDraw.Draw(img, "RGBA")
        
        size = self.calculate_size_from_pressure(pressure)
        opacity = self.calculate_opacity_from_pressure(pressure)
        
        # 处理1像素细笔锋的情况
        if size <= 1.0:
            # 当大小为1像素时，直接绘制一个点
            # 对于1像素，使用实心点，不使用多层绘制
            circle_color = (*color, opacity)
            draw.point((x, y), fill=circle_color)
        else:
            # 普通大小的笔刷，使用多层绘制
            # 调整层次数量，确保小笔刷也有良好效果
            num_circles = max(1, int(size / 2))
            
            for i in range(num_circles, 0, -1):
                radius = i * (size / num_circles)
                # 透明度根据距离中心的远近变化，创造柔和边缘
                alpha = int(opacity * (i / num_circles) ** (1.2 - self.hardness * 0.5))
                
                if alpha > 0:
                    circle_color = (*color, alpha)
                    bbox = [x - radius, y - radius, x + radius, y + radius]
                    draw.ellipse(bbox, fill=circle_color)
    
    def draw_stroke_with_calligraphy_physics(self, img, points, pressures, color=(0, 0, 0)):
        """
        绘制具有书法物理特性的笔画 - 优化插值算法，减少段落感
        参考p5.js算法：速度越快，笔触越细；速度慢时，笔触粗
        """
        if len(points) != len(pressures):
            raise ValueError("点的数量和压力值数量必须相等")
        
        if len(points) < 2:
            return
        
        # 初始化物理参数（参考p5.js算法）
        spring = 0.5  # 弹簧系数，控制笔尖跟随鼠标的弹性
        friction = 0.5  # 摩擦系数，控制运动衰减
        base_size = self.max_size  # 基础笔触大小
        diff = base_size / 8  # 多线条效果的偏移量
        distance_param = 10  # 参考p5.js的distance参数，控制插值密度
        
        # 初始化物理状态
        x, y = points[0]  # 当前笔尖位置
        ax, ay = 0.0, 0.0  # 加速度
        a = 0.0  # 速度相关的参数
        old_r = base_size  # 上一时刻的半径
        
        # 逐点绘制，模拟物理特性
        for i in range(1, len(points)):
            x1, y1 = points[i-1]
            x2, y2 = points[i]
            pressure = pressures[i]  # 当前压力值
            
            # 目标位置（鼠标位置）
            mX, mY = x2, y2
            
            # 计算物理加速度
            ax += (mX - x) * spring
            ay += (mY - y) * spring
            ax *= friction
            ay *= friction
            
            # 计算速度参数a（速度越快，a越大）
            a += math.sqrt(ax*ax + ay*ay) - a
            a *= 0.6
            
            # 结合压力值计算基础大小
            pressure_factor = self.calculate_size_from_pressure(pressure) / self.max_size
            
            # 根据速度计算半径：速度越快，半径越小
            r = base_size * pressure_factor - a
            
            # 动态调整最小半径：速度越快，最小半径可以适当增大
            # 参考p5.js算法，根据速度调整最小值
            min_radius = 1.0
            if a > base_size * 0.3:  # 速度较快
                min_radius = 2.0  # 增加最小半径，避免速度快时笔触过细
            elif a > base_size * 0.6:  # 速度很快
                min_radius = 3.0  # 进一步增加最小半径
            
            # 确保半径不小于动态计算的最小值
            if r < min_radius:
                r = min_radius
            
            # 计算移动距离
            dx = x2 - x1
            dy = y2 - y1
            distance = math.sqrt(dx*dx + dy*dy)
            
            if distance == 0:
                continue
            
            # 优化插值步数：参考p5.js的固定distance参数
            # 无论距离远近，都使用固定的插值步数，确保线条平滑
            steps = distance_param
            
            # 保存初始位置，用于平滑插值
            start_x, start_y = x, y
            start_r = old_r
            
            # 沿着移动方向插值绘制，使用更平滑的插值算法
            for step in range(steps):
                old_x, old_y = x, y
                
                # 使用p5.js风格的位置更新：固定步数，均匀插值
                x += ax / steps
                y += ay / steps
                
                # 更平滑的半径过渡：使用累积平均，减少段落感
                # 不直接使用r，而是根据当前进度动态计算目标半径
                progress = step / steps
                target_r = start_r + (r - start_r) * progress
                old_r += (target_r - old_r) * 0.8  # 更快的响应速度
                
                # 应用动态最小半径
                if old_r < min_radius:
                    old_r = min_radius
                
                # 绘制多层线条，模拟毛笔质感（参考p5.js算法）
                # 1. 主线条
                main_radius = old_r
                self.draw_velocity_based_stroke(img, x, y, old_x, old_y, main_radius, diff, color, opacity=200)
                
                # 2. 偏移线条，增强质感
                offset_radius = old_r - diff/2
                if offset_radius > min_radius:
                    # 上方偏移线条
                    self.draw_velocity_based_stroke(img, x+diff*2, y+diff*2, old_x+diff*2, old_y+diff*2, offset_radius, diff, color, opacity=150)
                    # 下方偏移线条
                    self.draw_velocity_based_stroke(img, x-diff, y-diff, old_x-diff, old_y-diff, offset_radius, diff, color, opacity=120)
            
            # 更新前一时刻的位置和半径
            x, y = x2, y2
            old_r = r
    
    def draw_velocity_based_stroke(self, img, x, y, old_x, old_y, radius, diff, color, opacity=200):
        """
        绘制基于速度的笔触线条
        :param img: PIL图像对象
        :param x, y: 当前位置
        :param old_x, old_y: 上一位置
        :param radius: 笔触半径
        :param diff: 偏移量
        :param color: 颜色
        :param opacity: 透明度
        """
        draw = ImageDraw.Draw(img, "RGBA")
        
        # 确保半径不小于1像素
        radius = max(1.0, radius)
        
        # 绘制平滑的线条
        # 对于小半径，使用简单的线条绘制
        if radius <= 2:
            # 小半径时，直接绘制一条线
            line_color = (*color, opacity)
            draw.line([(old_x, old_y), (x, y)], fill=line_color, width=int(radius))
        else:
            # 大半径时，使用椭圆绘制，模拟毛笔的圆润感
            # 计算线段的中点和方向
            mid_x = (x + old_x) / 2
            mid_y = (y + old_y) / 2
            
            # 绘制多个椭圆，形成平滑的线条
            num_segments = max(2, int(radius / 2))
            for segment in range(num_segments):
                t = segment / num_segments
                seg_x = old_x + t * (x - old_x)
                seg_y = old_y + t * (y - old_y)
                
                # 计算当前段的半径（轻微变化，增加质感）
                seg_radius = radius * (0.95 + 0.1 * (segment % 2))
                
                # 绘制椭圆
                ellipse_color = (*color, int(opacity * 0.8))
                bbox = [seg_x - seg_radius, seg_y - seg_radius, seg_x + seg_radius, seg_y + seg_radius]
                draw.ellipse(bbox, fill=ellipse_color)

    def draw_point_with_texture_physics(self, img, x, y, radius, opacity, color=(0, 0, 0)):
        """根据物理算法计算的半径和透明度绘制点 - 支持1像素细笔锋"""
        draw = ImageDraw.Draw(img, "RGBA")
        
        # 处理1像素细笔锋的情况
        if radius <= 1.0:
            # 当半径为1像素时，直接绘制一个点
            circle_color = (*color, opacity)
            draw.point((x, y), fill=circle_color)
        else:
            # 普通大小的笔刷，使用多层绘制
            # 调整层次数量，确保小笔刷也有良好效果
            num_circles = max(1, int(radius / 2))
            
            for i in range(num_circles, 0, -1):
                current_radius = i * (radius / num_circles)
                # 透明度根据距离中心的远近变化，创造柔和边缘
                alpha = int(opacity * (i / num_circles) ** (1.2 - self.hardness * 0.5))
                
                if alpha > 0:
                    circle_color = (*color, alpha)
                    bbox = [x - current_radius, y - current_radius, x + current_radius, y + current_radius]
                    draw.ellipse(bbox, fill=circle_color)


def create_calligraphy_canvas(width=1200, height=800):
    """
    创建书法画布，模拟宣纸效果
    """
    # 创建带有一些纹理的背景，模拟宣纸
    canvas = Image.new('RGB', (width, height), (245, 240, 220))  # 米黄色宣纸
    return canvas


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
        num_interpolations = int(distance / distance_threshold)
        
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