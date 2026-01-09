import numpy as np
import math
from typing import List, Tuple, Dict


class StrokeGenerator:
    """
    永字八法笔画生成器
    生成标准汉字笔画路径，用于测试和演示毛笔效果
    """
    
    def __init__(self):
        self.strokes = {
            'dot': self.generate_dot,           # 点
            'horizontal': self.generate_horizontal,  # 横
            'vertical': self.generate_vertical,      # 竖
            'left_falling': self.generate_left_falling,  # 撇
            'right_falling': self.generate_right_falling, # 捺
            'hook': self.generate_hook,              # 钩
            'turning': self.generate_turning,         # 折
            'lifting': self.generate_lifting          # 提
        }
    
    def generate_dot(self, start_pos: Tuple[float, float], size: float = 30) -> Tuple[List[Tuple[float, float]], List[float]]:
        """
        生成点画
        :param start_pos: 起始位置 (x, y)
        :param size: 笔画大小
        :return: (点序列, 压力序列)
        """
        x, y = start_pos
        points = []
        pressures = []
        
        # 点画：从轻到重再到轻
        steps = 8
        for i in range(steps):
            t = i / (steps - 1) if steps > 1 else 0
            # 点的位置稍微有变化，形成自然的点
            offset_x = x + np.random.uniform(-size * 0.1, size * 0.1)
            offset_y = y + np.random.uniform(-size * 0.1, size * 0.1)
            
            points.append((offset_x, offset_y))
            
            # 压力变化：起始轻，中间重，结束轻
            if t < 0.3:
                pressure = t / 0.3  # 逐渐加重
            elif t > 0.7:
                pressure = (1 - t) / 0.3  # 逐渐减轻
            else:
                pressure = 1.0  # 保持重压
            
            pressures.append(pressure)
        
        return points, pressures
    
    def generate_horizontal(self, start_pos: Tuple[float, float], size: float = 100) -> Tuple[List[Tuple[float, float]], List[float]]:
        """
        生成横画
        :param start_pos: 起始位置 (x, y)
        :param size: 笔画大小
        :return: (点序列, 压力序列)
        """
        x, y = start_pos
        points = []
        pressures = []
        
        # 横画：从左到右
        steps = 20
        for i in range(steps):
            t = i / (steps - 1) if steps > 1 else 0
            curr_x = x + t * size
            curr_y = y + np.random.uniform(-size * 0.02, size * 0.02)  # 微小波动使更自然
            
            points.append((curr_x, curr_y))
            
            # 压力变化：起笔重，行笔轻，收笔重
            if t < 0.15:
                pressure = 0.7 + 0.3 * (t / 0.15)  # 起笔渐重
            elif t > 0.85:
                pressure = 0.7 + 0.3 * ((1 - t) / 0.15)  # 收笔渐重
            else:
                pressure = 0.7  # 行笔较轻
            
            pressures.append(pressure)
        
        return points, pressures
    
    def generate_vertical(self, start_pos: Tuple[float, float], size: float = 100) -> Tuple[List[Tuple[float, float]], List[float]]:
        """
        生成竖画
        :param start_pos: 起始位置 (x, y)
        :param size: 笔画大小
        :return: (点序列, 压力序列)
        """
        x, y = start_pos
        points = []
        pressures = []
        
        # 竖画：从上到下
        steps = 25
        for i in range(steps):
            t = i / (steps - 1) if steps > 1 else 0
            curr_x = x + np.random.uniform(-size * 0.02, size * 0.02)  # 微小横向波动
            curr_y = y + t * size
            
            points.append((curr_x, curr_y))
            
            # 压力变化：起笔重，行笔略轻，收笔重
            if t < 0.1:
                pressure = 0.6 + 0.4 * (t / 0.1)  # 起笔渐重
            elif t > 0.9:
                pressure = 0.6 + 0.4 * ((1 - t) / 0.1)  # 收笔渐重
            else:
                pressure = 0.8 - 0.1 * (abs(t - 0.5) / 0.5)  # 中段略细
            
            pressures.append(pressure)
        
        return points, pressures
    
    def generate_left_falling(self, start_pos: Tuple[float, float], size: float = 80) -> Tuple[List[Tuple[float, float]], List[float]]:
        """
        生成撇画
        :param start_pos: 起始位置 (x, y)
        :param size: 笔画大小
        :return: (点序列, 压力序列)
        """
        x, y = start_pos
        points = []
        pressures = []
        
        # 撇画：从右上到左下
        steps = 20
        for i in range(steps):
            t = i / (steps - 1) if steps > 1 else 0
            # 曲线路径，模拟真实撇画
            curr_x = x + t * (-size * 0.8)  # 向左
            curr_y = y + t * size * (0.3 + 0.7 * t)  # 向下，加速
            
            points.append((curr_x, curr_y))
            
            # 压力变化：起笔重，逐渐减轻
            if t < 0.2:
                pressure = 0.7 + 0.3 * (t / 0.2)  # 起笔渐重
            else:
                pressure = max(0.2, 1.0 - 0.8 * (t / 1.0))  # 逐渐减轻
            
            pressures.append(pressure)
        
        return points, pressures
    
    def generate_right_falling(self, start_pos: Tuple[float, float], size: float = 80) -> Tuple[List[Tuple[float, float]], List[float]]:
        """
        生成捺画
        :param start_pos: 起始位置 (x, y)
        :param size: 笔画大小
        :return: (点序列, 压力序列)
        """
        x, y = start_pos
        points = []
        pressures = []
        
        # 捺画：从左上到右下，末端展开
        steps = 25
        for i in range(steps):
            t = i / (steps - 1) if steps > 1 else 0
            # 捺画的特征：开始轻，中段重，结尾展开
            curr_x = x + t * size * (0.3 + 0.7 * t)  # 开始慢，后来快
            if t < 0.6:
                curr_y = y + t * size * 0.5  # 前半段较平
            else:
                curr_y = y + 0.6 * size * 0.5 + (t - 0.6) * size * 1.2  # 后半段更陡
            
            points.append((curr_x, curr_y))
            
            # 压力变化：起笔轻，中段重，收笔略重
            if t < 0.1:
                pressure = 0.3 + 0.4 * (t / 0.1)  # 起笔渐重
            elif t < 0.7:
                pressure = 0.7 + 0.3 * min(1.0, (t - 0.1) / 0.6)  # 渐重至最重点
            else:
                pressure = 1.0 - 0.3 * ((t - 0.7) / 0.3)  # 略微减轻但仍较重
            
            pressures.append(pressure)
        
        return points, pressures
    
    def generate_hook(self, start_pos: Tuple[float, float], size: float = 40) -> Tuple[List[Tuple[float, float]], List[float]]:
        """
        生成钩画
        :param start_pos: 起始位置 (x, y)
        :param size: 笔画大小
        :return: (点序列, 压力序列)
        """
        x, y = start_pos
        points = []
        pressures = []
        
        # 钩画：先向下再向上勾
        steps = 15
        for i in range(steps):
            t = i / (steps - 1) if steps > 1 else 0
            if t < 0.8:
                # 主体部分：向下
                curr_x = x + np.random.uniform(-size * 0.05, size * 0.05)
                curr_y = y + t * size * 1.2
            else:
                # 钩的部分：向上并向右
                hook_t = (t - 0.8) / 0.2
                curr_x = x + hook_t * size * 0.5
                curr_y = y + 0.8 * size * 1.2 - hook_t * size * 0.7
            
            points.append((curr_x, curr_y))
            
            # 压力变化：主体部分稳定，钩的时候加重
            if t < 0.8:
                pressure = 0.8
            else:
                hook_t = (t - 0.8) / 0.2
                pressure = 0.8 + 0.2 * hook_t  # 钩的时候加重
            
            pressures.append(pressure)
        
        return points, pressures
    
    def generate_turning(self, start_pos: Tuple[float, float], size: float = 70) -> Tuple[List[Tuple[float, float]], List[float]]:
        """
        生成折画
        :param start_pos: 起始位置 (x, y)
        :param size: 笔画大小
        :return: (点序列, 压力序列)
        """
        x, y = start_pos
        points = []
        pressures = []
        
        # 折画：先横后竖，形成直角
        steps = 25
        for i in range(steps):
            t = i / (steps - 1) if steps > 1 else 0
            if t < 0.5:
                # 横画部分
                horiz_t = t * 2
                curr_x = x + horiz_t * size * 0.8
                curr_y = y + np.random.uniform(-size * 0.03, size * 0.03)
            else:
                # 竖画部分
                vert_t = (t - 0.5) * 2
                curr_x = x + size * 0.8  # 保持横画结束的x位置
                curr_y = y + vert_t * size * 0.9
            
            points.append((curr_x, curr_y))
            
            # 压力变化：转折处稍重
            if t < 0.05 or t > 0.95:
                pressure = 0.8  # 起笔和收笔
            elif 0.45 <= t <= 0.55:
                pressure = 1.0  # 转折处最重
            else:
                pressure = 0.7  # 其他部分
            
            pressures.append(pressure)
        
        return points, pressures
    
    def generate_lifting(self, start_pos: Tuple[float, float], size: float = 50) -> Tuple[List[Tuple[float, float]], List[float]]:
        """
        生成提画
        :param start_pos: 起始位置 (x, y)
        :param size: 笔画大小
        :return: (点序列, 压力序列)
        """
        x, y = start_pos
        points = []
        pressures = []
        
        # 提画：从下往上向右提
        steps = 18
        for i in range(steps):
            t = i / (steps - 1) if steps > 1 else 0
            # 从左下到右上
            curr_x = x + t * size * 0.7  # 向右
            curr_y = y - t * size * 0.9  # 向上
            
            points.append((curr_x, curr_y))
            
            # 压力变化：起笔重，逐渐减轻
            pressure = 1.0 - 0.7 * t  # 从重到轻
            pressures.append(max(0.2, pressure))
        
        return points, pressures
    
    def generate_character_outline(self, char_type: str = "yong", size: float = 200) -> List[Tuple[List[Tuple[float, float]], List[float]]]:
        """
        生成"永"字的完整笔画序列（八法）
        :param char_type: 字符类型，默认为"yong"
        :param size: 整体大小
        :return: 笔画列表，每项为(点序列, 压力序列)
        """
        if char_type.lower() != "yong":
            return []
        
        strokes_data = []
        
        # 定义"永"字各笔画的起始位置（相对于字符中心）
        base_x, base_y = size * 0.3, size * 0.2
        
        # 1. 点 (top dot)
        points, pressures = self.generate_dot((base_x + size * 0.4, base_y), size * 0.15)
        strokes_data.append((points, pressures))
        
        # 2. 横 (horizontal)
        points, pressures = self.generate_horizontal((base_x, base_y + size * 0.2), size * 0.8)
        strokes_data.append((points, pressures))
        
        # 3. 竖 (vertical)
        points, pressures = self.generate_vertical((base_x + size * 0.3, base_y + size * 0.1), size * 0.6)
        strokes_data.append((points, pressures))
        
        # 4. 撇 (left falling)
        points, pressures = self.generate_left_falling((base_x + size * 0.25, base_y + size * 0.25), size * 0.4)
        strokes_data.append((points, pressures))
        
        # 5. 捺 (right falling)
        points, pressures = self.generate_right_falling((base_x + size * 0.35, base_y + size * 0.3), size * 0.5)
        strokes_data.append((points, pressures))
        
        # 6. 钩 (hook) - 附加在竖画底部
        points, pressures = self.generate_hook((base_x + size * 0.3, base_y + size * 0.7), size * 0.2)
        strokes_data.append((points, pressures))
        
        # 7. 折 (turning) - 横折
        points, pressures = self.generate_turning((base_x + size * 0.5, base_y + size * 0.4), size * 0.3)
        strokes_data.append((points, pressures))
        
        # 8. 提 (lifting) - 从竖画中部向右上提
        points, pressures = self.generate_lifting((base_x + size * 0.3, base_y + size * 0.5), size * 0.3)
        strokes_data.append((points, pressures))
        
        return strokes_data
    
    def get_stroke_types(self) -> List[str]:
        """
        获取支持的笔画类型
        :return: 笔画类型列表
        """
        return list(self.strokes.keys())


def normalize_stroke_points(points: List[Tuple[float, float]], target_width: float, target_height: float, 
                          margin: float = 20.0) -> List[Tuple[float, float]]:
    """
    将笔画点归一化到指定尺寸
    :param points: 原始点序列
    :param target_width: 目标宽度
    :param target_height: 目标高度
    :param margin: 边距
    :return: 归一化后的点序列
    """
    if not points:
        return points
    
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    
    width = max_x - min_x
    height = max_y - min_y
    
    if width == 0 or height == 0:
        return points
    
    # 计算缩放比例
    scale_x = (target_width - 2 * margin) / width
    scale_y = (target_height - 2 * margin) / height
    scale = min(scale_x, scale_y)  # 保持宽高比
    
    # 中心化并缩放
    center_x = (min_x + max_x) / 2
    center_y = (min_y + max_y) / 2
    
    new_points = []
    for x, y in points:
        new_x = (x - center_x) * scale + target_width / 2
        new_y = (y - center_y) * scale + target_height / 2
        new_points.append((new_x, new_y))
    
    return new_points


def smooth_points(points: List[Tuple[float, float]], window_size: int = 3) -> List[Tuple[float, float]]:
    """
    平滑处理点序列
    :param points: 原始点序列
    :param window_size: 平滑窗口大小
    :return: 平滑后的点序列
    """
    if len(points) < window_size:
        return points
    
    smoothed = []
    hw = window_size // 2  # 半窗口大小
    
    for i in range(len(points)):
        start_idx = max(0, i - hw)
        end_idx = min(len(points), i + hw + 1)
        
        sum_x = sum(p[0] for p in points[start_idx:end_idx])
        sum_y = sum(p[1] for p in points[start_idx:end_idx])
        
        avg_x = sum_x / (end_idx - start_idx)
        avg_y = sum_y / (end_idx - start_idx)
        
        smoothed.append((avg_x, avg_y))
    
    return smoothed