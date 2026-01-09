import numpy as np
from PIL import Image, ImageDraw
import math
from chinese_brush import ChineseBrush, AdvancedChineseBrush


class SimpleAdvancedChineseBrush(AdvancedChineseBrush):
    """
    高级毛笔类，实现更真实的物理模拟，包括湿润度和毛变形
    不依赖scipy，使用纯Python和numpy实现
    """
    
    def __init__(self, brush_size=10, hardness=0.5, initial_pressure=1.0, ink_flow=1.0):
        super().__init__(brush_size, hardness, initial_pressure, ink_flow)
        self.moisture = 1.0  # 湿润度 (0-1)
        self.brush_flexibility = 0.5  # 毛柔软度 (0-1)
        self.ink_density = 1.0  # 墨水浓度
        self.stroke_history = []  # 记录笔画历史，用于模拟毛的弹性
    
    def set_moisture(self, moisture):
        """
        设置湿润度
        :param moisture: 湿润度 (0-1)
        """
        self.moisture = max(0.0, min(1.0, moisture))
    
    def set_flexibility(self, flexibility):
        """
        设置毛柔软度
        :param flexibility: 柔软度 (0-1)
        """
        self.brush_flexibility = max(0.0, min(1.0, flexibility))
    
    def calculate_brush_deformation(self, pressure, speed=1.0):
        """
        根据压力和速度计算毛变形
        :param pressure: 压力值 (0-1)
        :param speed: 移动速度
        :return: 变形参数 (x_factor, y_factor, angle_offset)
        """
        # 压力和速度共同影响毛变形
        deformation_factor = pressure * (1.0 + 0.5 * speed * self.brush_flexibility)
        
        # x轴变形（沿移动方向）
        x_factor = 1.0 + deformation_factor * 0.3
        
        # y轴变形（垂直于移动方向）
        y_factor = 1.0 - deformation_factor * 0.2 * (1.0 - self.brush_flexibility)
        
        # 角度偏移
        angle_offset = deformation_factor * 0.2 * (1.0 - self.hardness)
        
        return x_factor, max(0.1, y_factor), angle_offset
    
    def calculate_dynamic_opacity(self, pressure, moisture_level):
        """
        根据压力和湿润度计算动态透明度
        :param pressure: 压力值 (0-1)
        :param moisture_level: 湿润度水平
        :return: 透明度值 (0-255)
        """
        # 基础透明度
        base_opacity = self.calculate_opacity(pressure)
        
        # 湿润度影响：湿润度高则更浓，低则更淡
        moisture_effect = 1.0 + (moisture_level - 0.5) * 0.5
        
        # 最终透明度
        final_opacity = int(base_opacity * moisture_effect * self.ink_density)
        
        return max(0, min(255, final_opacity))
    
    def draw_point_with_physics(self, img, x, y, pressure, direction_angle=0, speed=1.0, color=(0, 0, 0)):
        """
        根据物理模型绘制点，考虑湿润度和毛变形
        :param img: PIL图像对象
        :param x: x坐标
        :param y: y坐标
        :param pressure: 压力值 (0-1)
        :param direction_angle: 方向角度（弧度）
        :param speed: 移动速度
        :param color: 颜色 (R, G, B)
        """
        draw = ImageDraw.Draw(img, "RGBA")
        
        # 计算毛变形
        x_factor, y_factor, angle_offset = self.calculate_brush_deformation(pressure, speed)
        
        # 获取基础尺寸和透明度
        actual_size = self.calculate_brush_size(pressure)
        opacity = self.calculate_dynamic_opacity(pressure, self.moisture)
        
        # 调整后的尺寸
        adjusted_size_x = actual_size * x_factor
        adjusted_size_y = actual_size * y_factor
        
        # 添加方向角度偏移
        total_angle = direction_angle + angle_offset
        
        # 创建带透明度的颜色
        brush_color = (*color, opacity)
        
        # 通过多个点来模拟变形效果
        steps = max(8, int(actual_size / 2))  # 根据笔刷大小调整精度
        
        # 计算椭圆上的点
        for i in range(steps):
            # 极坐标到直角坐标转换
            angle = 2 * math.pi * i / steps
            local_x = (adjusted_size_x / 2) * math.cos(angle)
            local_y = (adjusted_size_y / 2) * math.sin(angle)
            
            # 旋转变形
            rotated_x = local_x * math.cos(total_angle) - local_y * math.sin(total_angle)
            rotated_y = local_x * math.sin(total_angle) + local_y * math.cos(total_angle)
            
            # 加上中心点坐标
            point_x = x + rotated_x
            point_y = y + rotated_y
            
            # 计算该点的透明度（从中心向外递减）
            distance_from_center = math.sqrt(local_x**2 + local_y**2)
            max_radius = max(adjusted_size_x, adjusted_size_y) / 2
            normalized_distance = min(1.0, distance_from_center / max_radius)
            
            # 根据距离中心的远近调整透明度
            point_opacity = int(opacity * (1.0 - normalized_distance ** (2 - self.hardness)))
            
            if point_opacity > 0:
                # 绘制小点
                point_radius = max(1, actual_size * 0.1)
                point_color = (*color, point_opacity)
                bbox = [point_x - point_radius, point_y - point_radius, 
                       point_x + point_radius, point_y + point_radius]
                draw.ellipse(bbox, fill=point_color)
    
    def draw_stroke_with_physics(self, img, points, pressures, speeds=None, color=(0, 0, 0)):
        """
        绘制带有物理效果的笔画
        :param img: PIL图像对象
        :param points: 点的列表 [(x1, y1), (x2, y2), ...]
        :param pressures: 对应的压力值列表
        :param speeds: 对应的速度列表，如果为None则自动计算
        :param color: 颜色 (R, G, B)
        """
        if len(points) != len(pressures):
            raise ValueError("点的数量和压力值数量必须相等")
        
        # 如果未提供速度，则根据相邻点的距离和时间间隔估算
        if speeds is None:
            speeds = []
            for i in range(len(points)):
                if i == 0:
                    speeds.append(1.0)  # 初始速度
                else:
                    # 计算两点间距离作为速度的近似
                    dx = points[i][0] - points[i-1][0]
                    dy = points[i][1] - points[i-1][1]
                    dist = math.sqrt(dx**2 + dy**2)
                    speeds.append(max(0.1, min(5.0, dist)))  # 限制速度范围
        
        for i, ((x, y), pressure, speed) in enumerate(zip(points, pressures, speeds)):
            if i == 0:
                # 第一个点没有方向信息，使用默认方向
                self.draw_point_with_physics(img, x, y, pressure, 0, speed, color)
                self.last_position = (x, y)
            else:
                prev_x, prev_y = self.last_position
                
                # 计算运动方向
                dx = x - prev_x
                dy = y - prev_y
                direction_angle = math.atan2(dy, dx)
                
                # 计算两点间距离，决定插值点数
                dist = math.sqrt(dx**2 + dy**2)
                num_interpolations = max(1, int(dist * 0.3))  # 减少插值以提高性能
                
                # 插值绘制
                for j in range(num_interpolations + 1):
                    t = j / num_interpolations if num_interpolations > 0 else 0
                    interp_x = prev_x + t * dx
                    interp_y = prev_y + t * dy
                    
                    # 压力和速度也进行插值
                    if i > 0:
                        prev_pressure = pressures[i-1]
                        prev_speed = speeds[i-1]
                        interp_pressure = prev_pressure + t * (pressure - prev_pressure)
                        interp_speed = prev_speed + t * (speed - prev_speed)
                    else:
                        interp_pressure = pressure
                        interp_speed = speed
                    
                    self.draw_point_with_physics(
                        img, interp_x, interp_y, interp_pressure, 
                        direction_angle, interp_speed, color
                    )
                
                self.last_position = (x, y)
    
    def simulate_ink_drying(self, img, drying_factor=0.1):
        """
        模拟墨水干燥效果（可选功能）
        :param img: PIL图像对象
        :param drying_factor: 干燥系数 (0-1)
        """
        # 这里可以实现一些像素级别的处理来模拟干燥效果
        # 例如轻微模糊或改变颜色饱和度
        pass


class MoistureController:
    """
    湿润度控制器，管理画笔的湿润状态变化
    """
    
    def __init__(self, initial_moisture=1.0, evaporation_rate=0.001):
        self.current_moisture = initial_moisture
        self.evaporation_rate = evaporation_rate
        self.last_update_time = 0
    
    def update_moisture(self, elapsed_time, brush_used=False, reloaded=False):
        """
        更新湿润度
        :param elapsed_time: 经过的时间
        :param brush_used: 是否使用了画笔（会加速水分蒸发）
        :param reloaded: 是否重新蘸墨（恢复湿润度）
        """
        if reloaded:
            self.current_moisture = 1.0
        else:
            # 正常蒸发
            evap_rate = self.evaporation_rate
            if brush_used:
                evap_rate *= 3.0  # 使用时蒸发更快
            
            self.current_moisture = max(0.0, self.current_moisture - evap_rate * elapsed_time)
    
    def get_current_moisture(self):
        return self.current_moisture


def create_advanced_canvas(width=800, height=600, bg_color=(245, 245, 240)):
    """
    创建适合高级毛笔的画布
    :param width: 画布宽度
    :param height: 画布高度
    :param bg_color: 背景颜色（模拟宣纸颜色）
    :return: PIL图像对象
    """
    return Image.new('RGBA', (width, height), (*bg_color, 255))