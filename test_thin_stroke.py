#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试1像素细笔锋功能
"""

from improved_brush import RealisticCalligraphyBrush
from PIL import Image

def test_thin_stroke():
    """测试1像素细笔锋功能"""
    print("=== 测试1像素细笔锋功能 ===")
    
    # 创建笔刷实例
    brush = RealisticCalligraphyBrush(tip_size=2, max_size=15, hardness=0.3, sensitivity=0.9)
    
    # 测试不同压力值下的笔刷大小
    print("\n1. 测试不同压力值下的笔刷大小:")
    test_pressures = [0.0, 0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0]
    for pressure in test_pressures:
        size = brush.calculate_size_from_pressure(pressure)
        print(f"   压力: {pressure:.2f} → 大小: {size:.2f}像素")
    
    # 创建一个测试图像，测试绘制效果
    print("\n2. 测试绘制效果:")
    test_img = Image.new('RGB', (200, 100), (255, 255, 250))
    
    # 绘制不同压力的线条
    points = [(20, 50), (40, 50), (60, 50), (80, 50), (100, 50), (120, 50), (140, 50), (160, 50), (180, 50)]
    pressures = [0.0, 0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0]
    
    # 绘制线条
    brush.draw_stroke_with_calligraphy_physics(test_img, points, pressures, color=(20, 20, 20))
    
    # 保存测试图像
    test_img.save("thin_stroke_test.png")
    print("   ✓ 测试图像已保存为 thin_stroke_test.png")
    
    # 检查是否达到1像素
    pressure_0_size = brush.calculate_size_from_pressure(0.0)
    pressure_01_size = brush.calculate_size_from_pressure(0.01)
    pressure_05_size = brush.calculate_size_from_pressure(0.05)
    
    print("\n3. 1像素功能验证:")
    print(f"   压力为0.0时: {pressure_0_size:.2f}像素")
    print(f"   压力为0.01时: {pressure_01_size:.2f}像素")
    print(f"   压力为0.05时: {pressure_05_size:.2f}像素")
    
    if pressure_0_size <= 1.0:
        print("   ✓ 压力为0时达到1像素")
    else:
        print(f"   ✗ 压力为0时未达到1像素")
    
    if pressure_01_size <= 1.5:
        print("   ✓ 压力为0.01时接近1像素")
    else:
        print(f"   ✗ 压力为0.01时不够细")
    
    if pressure_05_size <= 2.0:
        print("   ✓ 压力为0.05时保持细笔锋")
    else:
        print(f"   ✗ 压力为0.05时不够细")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_thin_stroke()
