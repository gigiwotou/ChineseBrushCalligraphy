"""
鼠标绘画应用 - 支持实时绘制和蘸墨功能的毛笔字系统
"""

import tkinter as tk
from tkinter import ttk, filedialog
from PIL import Image, ImageDraw, ImageTk
import numpy as np
import math
from improved_brush import RealisticCalligraphyBrush, create_calligraphy_canvas, interpolate_points_and_pressures
from pressure_api_handler import is_tablet_connected, get_tablet_pressure


class MousePaintApp:
    """
    鼠标绘画应用程序 - 支持实时绘制和蘸墨功能
    """
    
    def __init__(self, canvas_width=1000, canvas_height=700):
        self.canvas_width = canvas_width
        self.canvas_height = canvas_height
        
        # 初始化画布相关变量
        self.current_points = []
        self.current_pressures = []
        self.strokes = []  # 存储所有已完成的笔画
        
        # 创建PIL图像用于绘制
        self.canvas_image = Image.new('RGB', (self.canvas_width, self.canvas_height), (255, 255, 250))  # 米白色背景模拟宣纸
        
        # 创建改进的毛笔实例
        self.brush_simulator = RealisticCalligraphyBrush(tip_size=3, max_size=15, hardness=0.3, sensitivity=0.7)  # 设置较高的敏感度，增强压感效果
        
        # 状态变量
        self.is_drawing = False
        self.last_point = None
        self.last_pressure = 0.5
        
        # 湿润度控制器
        self.moisture_level = 1.0  # 当前湿润度
        self.initial_moisture = 1.0  # 初始湿润度
        self.moisture_decrease_rate = 0.002  # 每次绘制时减少的湿润度
        self.moisture_warning_level = 0.3  # 湿润度警告阈值
        
        # 输入设备识别变量
        self.current_input_device = "unknown"  # 当前输入设备: "mouse", "tablet", "unknown"
        self.input_device_selection = "auto"  # 用户选择的输入设备: "auto", "mouse", "tablet"
        self.device_history = []  # 记录最近的设备识别结果，用于稳定性
        self.device_stability_threshold = 3  # 需要连续多少次相同识别结果才切换设备类型
        
        # 创建GUI
        self.root = tk.Tk()
        self.root.title("毛笔字 - 自动识别压感笔/鼠标输入")
        self.root.geometry(f"{self.canvas_width + 220}x{self.canvas_height + 150}")
        
        # 初始化压感值显示
        self.current_pressure_value = 0.5  # 初始压力值
        
        # 检查压感设备连接状态
        self.tablet_connected = is_tablet_connected()
        if self.tablet_connected:
            print("✓ 已连接压感设备，将自动识别输入设备")
        else:
            print("○ 未检测到压感设备，将使用鼠标输入")
        
        # 创建主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 顶部控制面板
        top_control_frame = ttk.LabelFrame(main_frame, text="控制面板", padding=(10, 5))
        top_control_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 湿润度进度条
        ttk.Label(top_control_frame, text="墨水余量:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.moisture_progress = ttk.Progressbar(
            top_control_frame, 
            length=150, 
            mode='determinate',
            value=100
        )
        self.moisture_progress.grid(row=0, column=1, sticky=tk.EW, padx=(0, 10))
        self.moisture_percent_label = ttk.Label(top_control_frame, text="100%")
        self.moisture_percent_label.grid(row=0, column=2, sticky=tk.W)
        
        # 蘸墨按钮
        ttk.Button(top_control_frame, text="掭笔蘸墨", command=self.reload_ink, width=12).grid(row=0, column=3, padx=(10, 0))
        
        # 配置列权重
        top_control_frame.columnconfigure(1, weight=1)
        
        # 左侧：绘图区域
        self.canvas_frame = ttk.Frame(main_frame)
        self.canvas_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 创建Canvas
        self.tk_canvas = tk.Canvas(
            self.canvas_frame, 
            width=self.canvas_width, 
            height=self.canvas_height,
            bg='#f5f5dc',  # 米黄色背景
            bd=2,
            relief=tk.SUNKEN
        )
        self.tk_canvas.pack(fill=tk.BOTH, expand=True)
        
        # 绑定事件
        self.tk_canvas.bind("<Button-1>", self.on_pen_down)  # 鼠标左键按下
        self.tk_canvas.bind("<B1-Motion>", self.on_pen_move)  # 鼠标左键拖动
        self.tk_canvas.bind("<ButtonRelease-1>", self.on_pen_up)  # 鼠标左键释放
        
        # 添加滚轮事件用于调整笔刷大小
        self.tk_canvas.bind("<MouseWheel>", self.on_mousewheel)
        
        # 右侧：参数控制面板
        control_frame = ttk.LabelFrame(main_frame, text="参数调节", padding=(10, 5))
        control_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        
        # 输入设备选择
        ttk.Label(control_frame, text="输入设备:").pack(anchor=tk.W, pady=(0, 5))
        self.input_device_var = tk.StringVar(value="auto")
        
        # 创建单选按钮组
        input_device_frame = ttk.Frame(control_frame)
        input_device_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Radiobutton(input_device_frame, text="自动识别", variable=self.input_device_var, value="auto", command=self.on_input_device_change).pack(anchor=tk.W)
        ttk.Radiobutton(input_device_frame, text="鼠标", variable=self.input_device_var, value="mouse", command=self.on_input_device_change).pack(anchor=tk.W)
        ttk.Radiobutton(input_device_frame, text="压感笔", variable=self.input_device_var, value="tablet", command=self.on_input_device_change).pack(anchor=tk.W)
        
        # 笔刷大小控制
        ttk.Label(control_frame, text="笔刷大小:").pack(anchor=tk.W, pady=(0, 5))
        self.size_var = tk.IntVar(value=12)
        size_scale = ttk.Scale(
            control_frame, 
            from_=3, 
            to=30, 
            orient=tk.HORIZONTAL, 
            variable=self.size_var,
            command=self.on_size_change
        )
        size_scale.pack(fill=tk.X, pady=(0, 5))
        self.size_label = ttk.Label(control_frame, text=f"大小: {self.size_var.get()}")
        self.size_label.pack()
        
        # 硬度控制
        ttk.Label(control_frame, text="笔刷硬度:").pack(anchor=tk.W, pady=(5, 5))
        self.hardness_var = tk.DoubleVar(value=0.3)
        hardness_scale = ttk.Scale(
            control_frame, 
            from_=0.0, 
            to=1.0, 
            orient=tk.HORIZONTAL, 
            variable=self.hardness_var,
            command=self.on_hardness_change
        )
        hardness_scale.pack(fill=tk.X, pady=(0, 5))
        self.hardness_label = ttk.Label(control_frame, text=f"硬度: {self.hardness_var.get():.2f}")
        self.hardness_label.pack()
        
        # 压力增强控制 - 让用户可以调整压感效果的强度
        ttk.Label(control_frame, text="压力增强:").pack(anchor=tk.W, pady=(5, 5))
        self.pressure_enhance_var = tk.DoubleVar(value=0.9)  # 初始设置为较高的增强值
        pressure_enhance_scale = ttk.Scale(
            control_frame, 
            from_=0.1, 
            to=1.0, 
            orient=tk.HORIZONTAL, 
            variable=self.pressure_enhance_var,
            command=self.on_pressure_enhance_change
        )
        pressure_enhance_scale.pack(fill=tk.X, pady=(0, 5))
        self.pressure_enhance_label = ttk.Label(control_frame, text=f"增强: {self.pressure_enhance_var.get():.2f}")
        self.pressure_enhance_label.pack()
        
        # 毛柔软度控制（保留，但功能已弱化）
        ttk.Label(control_frame, text="毛柔软度:").pack(anchor=tk.W, pady=(5, 5))
        self.flexibility_var = tk.DoubleVar(value=0.5)
        flexibility_scale = ttk.Scale(
            control_frame, 
            from_=0.0, 
            to=1.0, 
            orient=tk.HORIZONTAL, 
            variable=self.flexibility_var,
            command=self.on_flexibility_change
        )
        flexibility_scale.pack(fill=tk.X, pady=(0, 5))
        self.flexibility_label = ttk.Label(control_frame, text=f"柔软度: {self.flexibility_var.get():.2f}")
        self.flexibility_label.pack()
        
        # 分隔线
        ttk.Separator(control_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        # 功能按钮
        ttk.Button(control_frame, text="清空画布", command=self.clear_canvas).pack(fill=tk.X, pady=2)
        ttk.Button(control_frame, text="保存图像", command=self.save_image).pack(fill=tk.X, pady=2)
        ttk.Button(control_frame, text="掭笔蘸墨", command=self.reload_ink).pack(fill=tk.X, pady=2)
        
        # 底部状态栏
        bottom_frame = ttk.Frame(self.root)
        bottom_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        self.status_label = ttk.Label(bottom_frame, text="状态: 点击并拖动鼠标左键开始书写...")
        self.status_label.pack(side=tk.LEFT)
        
        # 鼠标位置标签
        self.mouse_pos_label = ttk.Label(bottom_frame, text="位置: (0, 0)")
        self.mouse_pos_label.pack(side=tk.RIGHT)
        
        # 绑定鼠标移动事件来显示位置
        self.tk_canvas.bind("<Motion>", self.on_mouse_move)
        
        # 初始显示
        self.update_canvas_display()
        
        # 初始化压感值显示
        self.current_pressure_value = 0.5  # 初始压力值
        self.update_pressure_display()
    
    def update_pressure_display(self):
        """更新压感值显示，包含当前输入设备信息"""
        # 在画布上显示当前压力值和输入设备
        self.tk_canvas.delete("pressure_text")  # 删除旧的压力显示
        
        # 获取设备显示名称
        device_names = {
            "mouse": "鼠标",
            "tablet": "压感笔",
            "unknown": "未知"
        }
        device_display = device_names.get(self.current_input_device, "未知")
        
        # 压感源类型
        pressure_source = "真" if self.current_input_device == "tablet" else "模"
        
        # 创建显示文本
        display_text = f"设备: {device_display} | 压感[{pressure_source}]: {self.current_pressure_value:.2f}"
        
        # 根据设备类型设置不同的颜色
        if self.current_input_device == "tablet":
            text_color = "#0066cc"  # 蓝色表示压感笔
        elif self.current_input_device == "mouse":
            text_color = "#009900"  # 绿色表示鼠标
        else:
            text_color = "#999999"  # 灰色表示未知
        
        self.tk_canvas.create_text(
            20, 20, 
            text=display_text, 
            fill=text_color, 
            font=("Arial", 12, "bold"),
            anchor=tk.NW,
            tags="pressure_text"
        )
    
    def on_mouse_move(self, event):
        """更新鼠标位置显示"""
        self.mouse_pos_label.config(text=f"位置: ({event.x}, {event.y})")
    
    def on_size_change(self, value):
        """响应笔刷大小变化 - 调整最大笔刷大小"""
        new_size = int(float(value))
        # 保持笔锋大小不变，只调整最大大小
        self.brush_simulator.max_size = new_size
        self.brush_simulator.tip_size = max(1, new_size // 5)  # 笔锋大小约为最大大小的1/5
        self.size_label.config(text=f"大小: {new_size}")
    
    def on_hardness_change(self, value):
        """响应硬度变化"""
        self.brush_simulator.hardness = float(value)
        # 同时调整敏感度，硬度较高时提高敏感度，增强压感效果
        # 硬度越高，敏感度也越高，使压力变化更明显
        sensitivity = min(0.9, 0.3 + float(value) * 0.7)  # 硬度0.3时敏感度约0.51，硬度0.8时敏感度约0.86
        self.brush_simulator.set_sensitivity(sensitivity)
        self.hardness_label.config(text=f"硬度: {float(value):.2f}")

    def on_flexibility_change(self, value):
        """响应毛柔软度变化 - 这里暂时不做处理，因为新类不需要此参数"""
        # 新的笔刷类不需要flexibility参数，保留此方法以避免错误
        self.flexibility_label.config(text=f"柔软度: {float(value):.2f}")
    
    def on_pressure_enhance_change(self, value):
        """响应压力增强变化 - 调整压感效果的强度"""
        enhance_value = float(value)
        self.pressure_enhance_label.config(text=f"增强: {enhance_value:.2f}")
        
        # 直接使用增强值作为笔刷的敏感度，让压感效果更明显
        # 敏感度越高，压力变化的效果越剧烈
        self.brush_simulator.set_sensitivity(enhance_value)
        
        # 更新状态标签，提示用户压感效果已变化
        if enhance_value > 0.7:
            self.status_label.config(text="状态: 高压力增强模式 - 压感效果明显")
        elif enhance_value < 0.3:
            self.status_label.config(text="状态: 低压力增强模式 - 压感效果柔和")
        else:
            self.status_label.config(text="状态: 中等压力增强模式")
    
    def on_input_device_change(self):
        """响应输入设备选择变更"""
        # 更新用户选择的设备类型
        self.input_device_selection = self.input_device_var.get()
        
        # 如果用户选择了具体设备类型，直接更新当前设备
        if self.input_device_selection in ["mouse", "tablet"]:
            self.current_input_device = self.input_device_selection
            print(f"🔄 用户已选择输入设备: {self.current_input_device}")
            # 更新状态标签
            device_names = {
                "mouse": "鼠标",
                "tablet": "压感笔"
            }
            device_display = device_names.get(self.current_input_device, "未知")
            self.status_label.config(text=f"状态: 已切换到{device_display}输入")
        else:
            # 自动识别模式
            self.status_label.config(text=f"状态: 自动识别输入设备")
            print("🔄 已切换到自动识别输入设备模式")
        
        # 清空设备历史，重新开始识别
        self.device_history = []
        
        # 更新压感显示
        self.update_pressure_display()
    
    def on_pen_down(self, event):
        """鼠标按下事件 - 开始绘制"""
        self.is_drawing = True
        self.current_points = []
        self.current_pressures = []
        
        # 检查是否有外部提供的压感数据（来自绘图板）
        # 这里可以集成真实的压感笔支持
        pressure = self.get_pressure_for_event(event)
        
        # 记录起始点
        self.current_points.append((event.x, event.y))
        self.current_pressures.append(pressure)
        self.last_point = (event.x, event.y)
        self.last_pressure = pressure
        
        self.status_label.config(text="状态: 绘制中... 松开鼠标结束")
    
    def on_pen_move(self, event):
        """鼠标移动事件 - 绘制过程中"""
        if not self.is_drawing:
            return
        
        # 获取压感数据
        pressure = self.get_pressure_for_event(event)
        
        # 计算两点间距离，如果距离太远则插值
        if self.last_point:
            dx = event.x - self.last_point[0]
            dy = event.y - self.last_point[1]
            dist = (dx**2 + dy**2)**0.5
            
            # 平衡流畅性和性能的插值阈值
            if dist > 2:  # 如果距离大于2像素，则插值
                # 使用插值函数生成中间点
                interpolated_points, interpolated_pressures = interpolate_points_and_pressures(
                    self.last_point, (event.x, event.y), 
                    self.last_pressure, pressure, 
                    distance_threshold=2.0
                )
                
                # 添加插值后的点（除了第一个点，因为它就是last_point）
                for pt, pres in zip(interpolated_points[1:], interpolated_pressures[1:]):
                    self.current_points.append(pt)
                    self.current_pressures.append(pres)
            else:
                # 距离不远，直接添加当前点
                self.current_points.append((event.x, event.y))
                self.current_pressures.append(pressure)
        else:
            # 第一个点
            self.current_points.append((event.x, event.y))
            self.current_pressures.append(pressure)
        
        self.last_point = (event.x, event.y)
        self.last_pressure = pressure
        
        # 减少湿润度
        self.moisture_level = max(0.05, self.moisture_level - self.moisture_decrease_rate)
        self.brush_simulator.set_moisture(self.moisture_level)
        
        # 更新湿润度显示
        self.update_moisture_display()
        
        # 实时更新显示
        if len(self.current_points) >= 2:  # 至少有两个点才绘制
            # 创建临时图像用于实时预览 - 基于当前的完整canvas图像
            temp_image = self.canvas_image.copy()
            # 绘制完整的当前笔画（不是只绘制最近的点）
            self.brush_simulator.draw_stroke_with_calligraphy_physics(
                temp_image, 
                self.current_points, 
                self.current_pressures, 
                color=(20, 20, 20)  # 深灰色墨水
            )
            # 显示临时图像
            self.show_temp_image(temp_image)
    
    def identify_input_device(self, event):
        """
        识别当前输入设备
        :param event: 输入事件
        :return: 设备类型字符串: "mouse" 或 "tablet"
        """
        # 1. 检查事件是否有pressure属性，这是压感笔的主要特征
        if hasattr(event, 'pressure') and event.pressure is not None:
            # 2. 检查压力值是否在合理范围内且有变化
            pressure = event.pressure
            if 0.0 <= pressure <= 1.0 and (len(self.device_history) == 0 or abs(pressure - self.current_pressure_value) > 0.05):
                return "tablet"
        
        # 3. 尝试从API处理器获取真实压感数据
        try:
            from pressure_api_handler import process_pressure_value
            api_pressure = process_pressure_value()
            if api_pressure is not None and 0.0 <= api_pressure <= 1.0:
                return "tablet"
        except:
            pass
        
        # 4. 检查事件是否有其他压感笔特征
        tablet_event_attrs = ['pen', 'tablet', 'stylus', 'tilt_x', 'tilt_y', 'rotation', 'tangential_pressure']
        for attr in tablet_event_attrs:
            if hasattr(event, attr):
                return "tablet"
        
        # 5. 所有检查都不通过，认为是鼠标输入
        return "mouse"
    
    def update_device_recognition(self, device_type):
        """
        更新设备识别结果，带有稳定性机制
        :param device_type: 识别到的设备类型
        """
        # 添加到历史记录
        self.device_history.append(device_type)
        
        # 只保留最近的几条记录
        if len(self.device_history) > self.device_stability_threshold * 2:
            self.device_history = self.device_history[-self.device_stability_threshold * 2:]
        
        # 检查是否有连续的相同结果
        if len(self.device_history) >= self.device_stability_threshold:
            recent_devices = self.device_history[-self.device_stability_threshold:]
            if all(dev == recent_devices[0] for dev in recent_devices):
                # 连续相同结果，更新当前设备
                if self.current_input_device != recent_devices[0]:
                    self.current_input_device = recent_devices[0]
                    print(f"🔄 输入设备已切换: {self.current_input_device}")
                    # 更新状态标签
                    self.status_label.config(text=f"状态: 正在使用{self.current_input_device}输入...")
    
    def get_pressure_for_event(self, event):
        """
        获取事件的压感值 - 优先使用用户选择的设备类型
        :param event: 输入事件
        :return: 压力值
        """
        # 1. 确定当前设备类型
        current_device = self.current_input_device
        
        if self.input_device_selection == "auto":
            # 自动识别模式：识别当前输入设备并更新
            device_type = self.identify_input_device(event)
            self.update_device_recognition(device_type)
            current_device = self.current_input_device
        else:
            # 手动选择模式：直接使用用户选择的设备类型
            current_device = self.input_device_selection
        
        # 2. 根据设备类型获取压力值
        if current_device == "tablet":
            # 压感笔输入：优先使用真实压感数据
            # 即使没有真实压感数据，也使用模拟压感，但标记为压感笔模式
            if hasattr(event, 'pressure') and event.pressure is not None:
                actual_pressure = max(0.1, min(1.0, event.pressure))
                self.current_pressure_value = actual_pressure
            else:
                try:
                    from pressure_api_handler import process_pressure_value
                    api_pressure = process_pressure_value()
                    if api_pressure is not None:
                        actual_pressure = max(0.1, min(1.0, api_pressure))
                        self.current_pressure_value = actual_pressure
                    else:
                        # 模拟压感笔压力：使用固定值或其他算法
                        # 这里我们使用一个较高的默认值来模拟压感笔效果
                        actual_pressure = 0.7 + (event.x % 30) * 0.01  # 添加一些变化
                        actual_pressure = max(0.3, min(0.9, actual_pressure))
                        self.current_pressure_value = actual_pressure
                except:
                    # 简单的模拟压感笔压力
                    actual_pressure = 0.6
                    self.current_pressure_value = actual_pressure
        else:
            # 鼠标输入，使用模拟压力
            if hasattr(self, 'previous_pressure'):
                simulated_pressure = self.simulate_pressure(event)
                smoothing_factor = 0.4
                actual_pressure = (smoothing_factor * simulated_pressure + 
                                 (1 - smoothing_factor) * self.previous_pressure)
                self.previous_pressure = actual_pressure
            else:
                actual_pressure = self.simulate_pressure(event)
                self.previous_pressure = actual_pressure
            
            self.current_pressure_value = actual_pressure
        
        # 3. 更新压感显示
        self.update_pressure_display()
        
        return self.current_pressure_value
    
    def on_pen_up(self, event):
        """鼠标抬起事件 - 结束绘制"""
        if not self.is_drawing:
            return
        
        self.is_drawing = False
        
        # 将当前笔画添加到历史记录
        if len(self.current_points) > 1:
            self.strokes.append((self.current_points[:], self.current_pressures[:]))
            
            # 在主图像上绘制完整笔画
            self.brush_simulator.draw_stroke_with_calligraphy_physics(
                self.canvas_image, 
                self.current_points, 
                self.current_pressures, 
                color=(20, 20, 20)
            )
        
        # 更新Canvas显示（显示完整图像）
        self.update_canvas_display()
        
        self.status_label.config(text="状态: 点击并拖动鼠标左键开始书写...")
    
    def on_mousewheel(self, event):
        """使用滚轮调整笔刷大小"""
        # 滚轮向上滚动增加大小，向下滚动减小大小
        delta = 2 if event.delta > 0 else -2
        new_size = max(3, min(30, self.size_var.get() + delta))
        self.size_var.set(new_size)
        self.on_size_change(new_size)
    
    def simulate_pressure(self, event):
        """模拟压力（基于鼠标移动速度）- 使用更平缓的响应和时间平滑"""
        if self.last_point is None:
            return 0.2  # 更低的默认压力，使轻触时笔锋更细
        
        # 计算移动速度（距离）
        dx = event.x - self.last_point[0]
        dy = event.y - self.last_point[1]
        distance = (dx**2 + dy**2)**0.5
        
        # 使用更平缓的响应函数
        # 在真实毛笔中，速度越慢压力越大，速度快压力小
        # 大幅降低敏感度系数
        normalized_distance = distance * 0.02  # 进一步降低敏感度
        # 反正切函数在开始时增长较快，然后趋于平缓，适合模拟压力响应
        speed_factor = math.atan(normalized_distance) / (math.pi / 2)  # 归一化到[0,1]
        
        # 反转速度因子，因为慢速应对应高压力
        calculated_pressure = 1.0 - speed_factor
        
        # 进一步限制在合理范围内，确保轻触时压力较小
        calculated_pressure = max(0.1, min(1.0, calculated_pressure * 0.7))  # 乘以0.7限制最大压力，使变化范围更合理
        
        # 添加时间平滑处理，使压力变化更加平滑
        if hasattr(self, 'previous_pressure'):
            # 使用指数移动平均来平滑压力值
            smoothing_factor = 0.4  # 增加平滑系数，使变化更平缓
            smoothed_pressure = (smoothing_factor * calculated_pressure + 
                               (1 - smoothing_factor) * self.previous_pressure)
        else:
            smoothed_pressure = calculated_pressure
        
        # 更新存储的压力值
        self.previous_pressure = smoothed_pressure
        
        return smoothed_pressure
    
    def update_canvas_display(self):
        """更新Canvas显示"""
        self.tk_canvas.delete("all")  # 清空现有内容
        
        # 将PIL图像转换为tkinter PhotoImage并显示
        try:
            # 使用ImageTk来转换图像
            photo = ImageTk.PhotoImage(self.canvas_image)
            
            # 在Canvas上放置图像
            self.tk_canvas.create_image(0, 0, anchor=tk.NW, image=photo)
            
            # 保持引用，防止被垃圾回收
            self.tk_canvas.image = photo
            
            # 重新绘制压感值显示（因为delete("all")清除了它）
            self.update_pressure_display()
            
        except Exception as e:
            print(f"更新画布显示时出错: {e}")
    
    def show_temp_image(self, temp_image):
        """显示临时图像以实现实时预览"""
        try:
            photo = ImageTk.PhotoImage(temp_image)
            
            # 清空画布并显示临时图像
            self.tk_canvas.delete("all")  # 清空所有元素
            self.tk_canvas.create_image(0, 0, anchor=tk.NW, image=photo)
            
            # 保持引用
            self.tk_canvas.image = photo
            
            # 重新绘制压感值显示（因为delete("all")清除了它）
            self.update_pressure_display()
            
        except Exception as e:
            print(f"显示临时图像时出错: {e}")
    
    def clear_canvas(self):
        """清空画布"""
        self.strokes = []
        self.canvas_image = Image.new('RGB', (self.canvas_width, self.canvas_height), (255, 255, 250))
        self.update_canvas_display()
        self.status_label.config(text="状态: 画布已清空")
    
    def reload_ink(self):
        """重新蘸墨，恢复湿润度"""
        self.moisture_level = self.initial_moisture
        self.brush_simulator.set_moisture(self.moisture_level)
        self.update_moisture_display()
        self.status_label.config(text="状态: 已掭笔蘸墨，墨水充足")
    
    def update_moisture_display(self):
        """更新湿润度显示"""
        percent = int(self.moisture_level * 100)
        self.moisture_progress['value'] = percent
        self.moisture_percent_label.config(text=f"{percent}%")
        
        # 根据湿润度改变颜色
        if self.moisture_level <= self.moisture_warning_level:
            # 湿润度不足，显示红色
            self.moisture_percent_label.config(foreground='red')
        else:
            # 正常湿润度，显示绿色
            self.moisture_percent_label.config(foreground='green')
    
    def save_image(self):
        """保存图像"""
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"mouse_chinese_brush_{timestamp}.png"
        
        try:
            self.canvas_image.save(filename)
            self.status_label.config(text=f"状态: 图像已保存为 {filename}")
        except Exception as e:
            self.status_label.config(text=f"状态: 保存失败 - {str(e)}")
    
    def run(self):
        """运行应用程序"""
        self.root.mainloop()


def run_mouse_paint_app():
    """运行鼠标毛笔字应用程序 - 支持真实压感笔和鼠标模拟"""
    print("启动鼠标毛笔字应用程序...")
    
    # 检查压感设备
    tablet_available = is_tablet_connected()
    
    print("功能说明:")
    print("- 按住鼠标左键并拖动开始书写")
    print("- 滚轮可调整笔刷大小")
    print("- 每次书写会消耗墨水")
    print("- 墨水不足时点击'掭笔蘸墨'按钮")
    if tablet_available:
        print("- ✓ 检测到压感设备，将使用真实压感数据")
    else:
        print("- ○ 未检测到压感设备，将使用鼠标移动速度模拟压感")
    
    app = MousePaintApp()
    app.root.mainloop()


if __name__ == "__main__":
    run_mouse_paint_app()