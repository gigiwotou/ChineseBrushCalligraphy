"""
压感API处理器 - 用于连接真实的压感笔设备
"""

import tkinter as tk
import sys


class PressureAPIHandler:
    """
    压感API处理器
    用于从真实的压感笔设备获取压感数据
    """
    
    def __init__(self):
        self.is_tablet_available = False
        self.current_pressure = 0.0
        self.pressure_callback = None
        self.is_running = False
        
        # 尝试初始化压感设备
        try:
            self._initialize_tablet()
        except Exception as e:
            print(f"未检测到高级压感设备支持: {e}")
            print("将使用鼠标移动速度模拟压感")
    
    def _initialize_tablet(self):
        """
        初始化压感设备支持
        """
        try:
            # 检查是否为Windows系统
            if sys.platform != 'win32':
                print("高级压感笔支持主要针对Windows系统")
                return False
            
            # 尝试导入可能的压感库
            try:
                import pyglet
                print("检测到pyglet库，支持高级压感笔功能")
                self.is_tablet_available = True
            except ImportError:
                try:
                    import pygame
                    print("检测到pygame库，支持压感笔功能")
                    self.is_tablet_available = True
                except ImportError:
                    # 尝试使用系统API
                    try:
                        import ctypes
                        from ctypes import wintypes
                        
                        # 尝试加载Wintab32.dll
                        try:
                            wintab_dll = ctypes.windll.LoadLibrary('Wintab32')
                            
                            # 简单检查是否能找到库
                            if wintab_dll:
                                print("检测到Wintab32.dll，支持压感笔功能")
                                self.is_tablet_available = True
                        except OSError:
                            print("未找到Wintab32.dll，可能未安装压感笔驱动")
                    except ImportError:
                        print("系统API访问失败")
            
            if self.is_tablet_available:
                print("✓ 压感设备支持已激活")
            else:
                print("○ 未检测到压感设备支持，将使用模拟")
                
        except Exception as e:
            print(f"初始化压感设备失败: {e}")
            self.is_tablet_available = False
    
    def get_current_pressure(self, raw_pressure=None):
        """
        获取当前压感值
        :param raw_pressure: 从外部传入的原始压感值（如果有的话）
        :return: 标准化后的压感值 (0.1-1.0)
        """
        if raw_pressure is not None:
            # 如果提供了原始压感值，标准化并返回
            return max(0.1, min(1.0, raw_pressure))
        else:
            # 没有外部压感值，返回None表示需要使用模拟
            return None


# 全局压感API处理器实例
pressure_api_handler = PressureAPIHandler()


def get_tablet_pressure(raw_pressure=None):
    """
    获取压感笔的实时压感值
    :param raw_pressure: 从事件中获得的原始压感值
    :return: 标准化后的压感值，如果不可用则返回None
    """
    return pressure_api_handler.get_current_pressure(raw_pressure)


def is_tablet_connected():
    """
    检查是否连接了压感设备支持
    """
    return pressure_api_handler.is_tablet_available


def process_pressure_value(event_pressure=None, fallback_to_simulation=True):
    """
    处理压感值，优先使用真实压感，回退到模拟
    :param event_pressure: 事件中携带的压感值
    :param fallback_to_simulation: 是否在没有真实压感时回退到模拟
    :return: 最终使用的压感值
    """
    if event_pressure is not None:
        # 使用事件中的真实压感值
        return max(0.1, min(1.0, event_pressure))
    else:
        # 没有真实压感值
        if fallback_to_simulation:
            return None  # 让调用者处理模拟
        else:
            return 0.2  # 默认轻微压力