#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试自动识别输入设备功能
"""

class MockEvent:
    """模拟事件对象"""
    def __init__(self, x=0, y=0, pressure=None, **kwargs):
        self.x = x
        self.y = y
        self.pressure = pressure
        # 添加其他属性
        for key, value in kwargs.items():
            setattr(self, key, value)

def test_device_recognition():
    """测试设备识别功能"""
    print("=== 测试自动识别输入设备功能 ===")
    
    # 导入需要的模块
    try:
        from mouse_paint_app import MousePaintApp
        print("✓ 成功导入MousePaintApp类")
    except Exception as e:
        print(f"✗ 导入MousePaintApp类失败: {e}")
        return
    
    # 创建应用实例（不运行GUI）
    try:
        app = MousePaintApp(canvas_width=800, canvas_height=600)
        print("✓ 成功创建应用实例")
    except Exception as e:
        print(f"✗ 创建应用实例失败: {e}")
        return
    
    # 测试1: 测试鼠标事件识别
    print("\n1. 测试鼠标事件识别:")
    mouse_event = MockEvent(x=100, y=100)
    device_type = app.identify_input_device(mouse_event)
    print(f"   鼠标事件识别结果: {device_type}")
    if device_type == "mouse":
        print("   ✓ 鼠标事件识别正确")
    else:
        print("   ✗ 鼠标事件识别错误")
    
    # 测试2: 测试压感笔事件识别（带pressure属性）
    print("\n2. 测试压感笔事件识别（带pressure属性）:")
    tablet_event = MockEvent(x=100, y=100, pressure=0.5)
    device_type = app.identify_input_device(tablet_event)
    print(f"   带pressure属性的事件识别结果: {device_type}")
    if device_type == "tablet":
        print("   ✓ 压感笔事件识别正确")
    else:
        print("   ✗ 压感笔事件识别错误")
    
    # 测试3: 测试带其他压感笔属性的事件
    print("\n3. 测试带其他压感笔属性的事件:")
    stylus_event = MockEvent(x=100, y=100, stylus=True, tilt_x=0.1, tilt_y=-0.1)
    device_type = app.identify_input_device(stylus_event)
    print(f"   带stylus属性的事件识别结果: {device_type}")
    if device_type == "tablet":
        print("   ✓ 带stylus属性的事件识别正确")
    else:
        print("   ✗ 带stylus属性的事件识别错误")
    
    # 测试4: 测试设备稳定性机制
    print("\n4. 测试设备稳定性机制:")
    print("   初始设备: ", app.current_input_device)
    
    # 连续输入鼠标事件
    for i in range(5):
        mouse_event = MockEvent(x=100+i, y=100+i)
        device_type = app.identify_input_device(mouse_event)
        app.update_device_recognition(device_type)
    print(f"   连续5次鼠标事件后: {app.current_input_device}")
    
    # 连续输入压感笔事件
    for i in range(5):
        tablet_event = MockEvent(x=200+i, y=200+i, pressure=0.5+i*0.1)
        device_type = app.identify_input_device(tablet_event)
        app.update_device_recognition(device_type)
    print(f"   连续5次压感笔事件后: {app.current_input_device}")
    
    # 测试5: 测试压力获取函数
    print("\n5. 测试压力获取函数:")
    # 鼠标事件压力
    mouse_pressure = app.get_pressure_for_event(mouse_event)
    print(f"   鼠标事件压力值: {mouse_pressure:.2f}")
    
    # 压感笔事件压力
    tablet_pressure = app.get_pressure_for_event(tablet_event)
    print(f"   压感笔事件压力值: {tablet_pressure:.2f}")
    
    print("\n=== 测试完成 ===")
    print(f"当前识别的设备类型: {app.current_input_device}")
    print(f"设备识别历史: {app.device_history}")

if __name__ == "__main__":
    test_device_recognition()
