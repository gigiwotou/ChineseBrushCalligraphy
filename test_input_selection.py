#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试输入设备选择功能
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

def test_input_selection():
    """测试输入设备选择功能"""
    print("=== 测试输入设备选择功能 ===")
    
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
    
    # 模拟事件
    mouse_event = MockEvent(x=100, y=100)
    tablet_event = MockEvent(x=200, y=200, pressure=0.7)
    
    # 测试1: 初始状态（自动识别）
    print("\n1. 测试初始状态（自动识别）:")
    print(f"   初始输入设备选择: {app.input_device_selection}")
    print(f"   初始当前设备: {app.current_input_device}")
    
    # 测试2: 手动切换到鼠标输入
    print("\n2. 测试手动切换到鼠标输入:")
    # 模拟用户选择鼠标
    app.input_device_var.set("mouse")
    app.on_input_device_change()
    print(f"   设备选择: {app.input_device_selection}")
    print(f"   当前设备: {app.current_input_device}")
    
    # 测试压力获取
    pressure_mouse = app.get_pressure_for_event(mouse_event)
    print(f"   鼠标事件压力值: {pressure_mouse:.2f}")
    
    # 测试3: 手动切换到压感笔输入
    print("\n3. 测试手动切换到压感笔输入:")
    # 模拟用户选择压感笔
    app.input_device_var.set("tablet")
    app.on_input_device_change()
    print(f"   设备选择: {app.input_device_selection}")
    print(f"   当前设备: {app.current_input_device}")
    
    # 测试压力获取（无真实压感数据）
    pressure_tablet = app.get_pressure_for_event(mouse_event)  # 模拟压感笔事件
    print(f"   压感笔事件压力值: {pressure_tablet:.2f}")
    
    # 测试4: 切换回自动识别
    print("\n4. 测试切换回自动识别:")
    # 模拟用户选择自动
    app.input_device_var.set("auto")
    app.on_input_device_change()
    print(f"   设备选择: {app.input_device_selection}")
    print(f"   当前设备: {app.current_input_device}")
    
    # 测试自动识别功能
    pressure_auto = app.get_pressure_for_event(tablet_event)
    print(f"   自动识别压力值: {pressure_auto:.2f}")
    
    # 测试5: 检查压力计算差异
    print("\n5. 测试不同设备模式下的压力差异:")
    # 重置应用状态
    app2 = MousePaintApp(canvas_width=800, canvas_height=600)
    
    # 鼠标模式
    app2.input_device_var.set("mouse")
    app2.on_input_device_change()
    mouse_pressure = app2.get_pressure_for_event(MockEvent(x=100, y=100))
    
    # 压感笔模式
    app2.input_device_var.set("tablet")
    app2.on_input_device_change()
    tablet_pressure = app2.get_pressure_for_event(MockEvent(x=100, y=100))
    
    print(f"   鼠标模式压力: {mouse_pressure:.2f}")
    print(f"   压感笔模式压力: {tablet_pressure:.2f}")
    print(f"   压力差异: {abs(tablet_pressure - mouse_pressure):.2f}")
    
    if abs(tablet_pressure - mouse_pressure) > 0.1:
        print("   ✓ 不同设备模式下压力计算有明显差异")
    else:
        print("   ✗ 不同设备模式下压力计算差异不明显")
    
    print("\n=== 测试完成 ===")
    print("所有测试项目均已完成！")

if __name__ == "__main__":
    test_input_selection()
