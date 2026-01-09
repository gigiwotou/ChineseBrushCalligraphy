import numpy as np
from PIL import Image, ImageDraw
import math


class ChineseBrush:
    """
    基础毛笔类，实现压力感应与基本笔锋效果
    """
    
    def __init__(self, brush_size=10, hardness=0.5, initial_pressure=1.0):
        """
        初始化毛笔参数
        :param brush_size: 笔刷基础大小
        :param hardness: 笔刷硬度 (0-1, 0为最软，1为最硬)
        :param initial_pressure: 初始压力值 (0-1)
        """
        self.brush_size = brush_size
        self.hardness = max(0.0, min(1.0, hardness))  # 限制在0-1范围内
        self.current_pressure = max(0.0, min(1.0, initial_pressure))
        self.base_size = brush_size
        
    def calculate_brush_size(self, pressure):
        """
        根据压力计算实际笔刷大小
        :param pressure: 当前压力值 (0-1)
        :return: 实际笔刷大小
        """
        # 压力越大，笔刷越大，但受硬度影响
        size_factor = 1.0 + pressure * 2.0 * (1.0 - self.hardness)
        return self.base_size * size_factor
    
    def calculate_opacity(self, pressure):
        """
        根据压力计算墨水透明度
        :param pressure: 当前压力值 (0-1)
        :return: 透明度值 (0-255)
        """
        # 压力越大，墨色越深
        opacity = int(200 * pressure + 55)  # 保证最小透明度
        return min(255, opacity)
    
    def draw_point(self, img, x, y, pressure, color=(0, 0, 0)):
        """
        在指定位置绘制一个点
        :param img: PIL图像对象
        :param x: x坐标
        :param y: y坐标
        :param pressure: 压力值 (0-1)
        :param color: 颜色 (R, G, B)
        """
        draw = ImageDraw.Draw(img, "RGBA")
        
        actual_size = self.calculate_brush_size(pressure)
        opacity = self.calculate_opacity(pressure)
        
        # 创建带透明度的颜色
        brush_color = (*color, opacity)
        
        # 绘制圆形笔刷点
        radius = actual_size / 2
        bbox = [x - radius, y - radius, x + radius, y + radius]
        
        # 根据硬度调整填充效果，模拟毛笔尖锐效果
        if self.hardness > 0.7:
            # 硬笔效果，边缘清晰
            draw.ellipse(bbox, fill=brush_color)
        else:
            # 软笔效果，中心深边缘浅
            # 使用多个同心圆来模拟渐变效果
            for i in range(int(radius), 0, -1):
                alpha = int(opacity * (i / radius) ** (2 - self.hardness))
                temp_color = (*color, alpha)
                temp_radius = i
                temp_bbox = [x - temp_radius, y - temp_radius, x + temp_radius, y + temp_radius]
                draw.ellipse(temp_bbox, fill=temp_color)
    
    def draw_stroke(self, img, points, pressures, color=(0, 0, 0)):
        """
        绘制连续笔画
        :param img: PIL图像对象
        :param points: 点的列表 [(x1, y1), (x2, y2), ...]
        :param pressures: 对应的压力值列表
        :param color: 颜色 (R, G, B)
        """
        if len(points) != len(pressures):
            raise ValueError("点的数量和压力值数量必须相等")
        
        for i, ((x, y), pressure) in enumerate(zip(points, pressures)):
            if i == 0:
                # 第一个点直接绘制
                self.draw_point(img, x, y, pressure, color)
            else:
                # 连续绘制，避免断点
                prev_x, prev_y = points[i-1]
                
                # 计算两点间距离，决定插值点数
                dist = math.sqrt((x - prev_x)**2 + (y - prev_y)**2)
                num_interpolations = max(1, int(dist))
                
                # 在两点之间插入更多点以获得平滑效果
                for j in range(num_interpolations):
                    t = j / num_interpolations
                    interp_x = prev_x + t * (x - prev_x)
                    interp_y = prev_y + t * (y - prev_y)
                    
                    # 压力值也进行插值
                    if i > 0:
                        prev_pressure = pressures[i-1]
                        interp_pressure = prev_pressure + t * (pressure - prev_pressure)
                    else:
                        interp_pressure = pressure
                    
                    self.draw_point(img, interp_x, interp_y, interp_pressure, color)
    
    def set_pressure(self, pressure):
        """
        设置当前压力值
        :param pressure: 压力值 (0-1)
        """
        self.current_pressure = max(0.0, min(1.0, pressure))


class AdvancedChineseBrush(ChineseBrush):
    """
    高级毛笔类，扩展基础功能，增加更真实的毛笔效果
    """
    
    def __init__(self, brush_size=10, hardness=0.5, initial_pressure=1.0, ink_flow=1.0):
        super().__init__(brush_size, hardness, initial_pressure)
        self.ink_flow = ink_flow  # 墨水流速
        self.last_position = None  # 上一位置，用于计算方向
        self.speed_factor = 1.0  # 速度因子
    
    def draw_point_with_direction(self, img, x, y, pressure, direction_angle=0, color=(0, 0, 0)):
        """
        根据笔画方向绘制点，模拟毛笔的纤维效果
        :param img: PIL图像对象
        :param x: x坐标
        :param y: y坐标
        :param pressure: 压力值 (0-1)
        :param direction_angle: 方向角度（弧度）
        :param color: 颜色 (R, G, B)
        """
        draw = ImageDraw.Draw(img, "RGBA")
        
        actual_size = self.calculate_brush_size(pressure)
        opacity = self.calculate_opacity(pressure)
        
        # 根据方向稍微拉长椭圆，模拟毛笔纤维方向
        aspect_ratio = 1.0 + 0.3 * abs(math.cos(direction_angle))  # 根据方向调整形状
        
        # 创建椭圆而不是圆形
        radius_x = actual_size / 2
        radius_y = actual_size / (2 * aspect_ratio) if math.cos(direction_angle) > 0 else actual_size * aspect_ratio / 2
        
        # 旋转椭圆
        brush_color = (*color, opacity)
        
        # 为了实现旋转椭圆，我们使用多层绘制方法
        # 先绘制主体
        bbox_width = radius_x * 2
        bbox_height = radius_y * 2
        
        # 根据方向旋转椭圆
        cos_a = math.cos(direction_angle)
        sin_a = math.sin(direction_angle)
        
        # 计算旋转后的边界框
        center_x, center_y = x, y
        half_w, half_h = bbox_width/2, bbox_height/2
        
        # 绘制椭圆效果
        for i in range(int(max(radius_x, radius_y)), 0, -1):
            scale = i / max(radius_x, radius_y)
            temp_radius_x = radius_x * scale
            temp_radius_y = radius_y * scale
            
            # 应用旋转矩阵
            dx = temp_radius_x * cos_a
            dy = temp_radius_x * sin_a
            dw = temp_radius_y * (-sin_a)
            dh = temp_radius_y * cos_a
            
            alpha = int(opacity * (scale) ** (2 - self.hardness))
            temp_color = (*color, alpha)
            
            # 通过多个圆形近似椭圆
            steps = 16
            for step in range(steps):
                angle = 2 * math.pi * step / steps
                px = center_x + math.cos(angle) * dx + math.cos(angle + math.pi/2) * dw
                py = center_y + math.sin(angle) * dy + math.sin(angle + math.pi/2) * dh
                
                point_radius = max(1, temp_radius_x * 0.3)
                bbox = [px - point_radius, py - point_radius, px + point_radius, py + point_radius]
                draw.ellipse(bbox, fill=temp_color)
    
    def draw_stroke_with_direction(self, img, points, pressures, color=(0, 0, 0)):
        """
        绘制带有方向信息的笔画
        :param img: PIL图像对象
        :param points: 点的列表 [(x1, y1), (x2, y2), ...]
        :param pressures: 对应的压力值列表
        :param color: 颜色 (R, G, B)
        """
        if len(points) != len(pressures):
            raise ValueError("点的数量和压力值数量必须相等")
        
        for i, ((x, y), pressure) in enumerate(zip(points, pressures)):
            if i == 0:
                # 第一个点没有方向信息，使用默认方向
                self.draw_point_with_direction(img, x, y, pressure, 0, color)
                self.last_position = (x, y)
            else:
                prev_x, prev_y = self.last_position
                
                # 计算运动方向
                dx = x - prev_x
                dy = y - prev_y
                direction_angle = math.atan2(dy, dx)
                
                # 计算两点间距离，决定插值点数
                dist = math.sqrt(dx**2 + dy**2)
                num_interpolations = max(1, int(dist * 0.5))  # 减少插值点以提高性能
                
                # 插值绘制
                for j in range(num_interpolations + 1):
                    t = j / num_interpolations if num_interpolations > 0 else 0
                    interp_x = prev_x + t * dx
                    interp_y = prev_y + t * dy
                    
                    # 压力值也进行插值
                    if i > 0:
                        prev_pressure = pressures[i-1]
                        interp_pressure = prev_pressure + t * (pressure - prev_pressure)
                    else:
                        interp_pressure = pressure
                    
                    self.draw_point_with_direction(
                        img, interp_x, interp_y, interp_pressure, direction_angle, color
                    )
                
                self.last_position = (x, y)


def create_blank_canvas(width=800, height=600, bg_color=(255, 255, 255)):
    """
    创建空白画布
    :param width: 画布宽度
    :param height: 画布高度
    :param bg_color: 背景颜色
    :return: PIL图像对象
    """
    return Image.new('RGBA', (width, height), (*bg_color, 255))