#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试p5.js风格的基于速度的笔触算法
"""

from improved_brush import RealisticCalligraphyBrush
from PIL import Image

def test_p5_brush_algorithm():
    """测试p5.js风格的基于速度的笔触算法"""
    print("=== 测试p5.js风格的基于速度的笔触算法 ===")
    
    # 创建笔刷实例
    brush = RealisticCalligraphyBrush(tip_size=2, max_size=15, hardness=0.3, sensitivity=0.9)
    
    # 创建测试图像
    test_img = Image.new('RGB', (800, 400), (255, 255, 250))
    
    # 测试1: 绘制不同速度的线条
    print("\n1. 测试不同速度的线条:")
    
    # 慢速线条（速度慢，笔触粗）
    slow_points = [(50, 100), (70, 100), (90, 100), (110, 100), (130, 100), (150, 100), (170, 100), (190, 100), (210, 100)]
    # 中速线条
    medium_points = [(50, 200), (75, 200), (100, 200), (125, 200), (150, 200), (175, 200), (200, 200), (225, 200), (250, 200)]
    # 快速线条（速度快，笔触细）
    fast_points = [(50, 300), (100, 300), (150, 300), (200, 300), (250, 300), (300, 300), (350, 300), (400, 300), (450, 300)]
    
    # 固定压力值
    fixed_pressure = [0.5] * len(slow_points)
    
    # 绘制不同速度的线条
    brush.draw_stroke_with_calligraphy_physics(test_img, slow_points, fixed_pressure, color=(20, 20, 20))
    brush.draw_stroke_with_calligraphy_physics(test_img, medium_points, fixed_pressure, color=(20, 20, 20))
    brush.draw_stroke_with_calligraphy_physics(test_img, fast_points, fixed_pressure, color=(20, 20, 20))
    
    print("   ✓ 已绘制不同速度的线条")
    
    # 测试2: 绘制曲线，测试物理算法
    print("\n2. 测试曲线绘制:")
    
    # 绘制一条曲线
    curve_points = [(300, 100), (350, 150), (400, 50), (450, 150), (500, 100), (550, 200), (600, 100), (650, 180), (700, 100)]
    curve_pressures = [0.3, 0.5, 0.7, 0.8, 0.6, 0.4, 0.5, 0.7, 0.3]
    brush.draw_stroke_with_calligraphy_physics(test_img, curve_points, curve_pressures, color=(20, 20, 20))
    
    print("   ✓ 已绘制曲线")
    
    # 测试3: 绘制不同压力的线条
    print("\n3. 测试不同压力的线条:")
    
    # 不同压力的线条
    pressure_points = [(300, 300), (350, 300), (400, 300), (450, 300), (500, 300), (550, 300), (600, 300), (650, 300), (700, 300)]
    pressure_values = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
    brush.draw_stroke_with_calligraphy_physics(test_img, pressure_points, pressure_values, color=(20, 20, 20))
    
    print("   ✓ 已绘制不同压力的线条")
    
    # 保存测试图像
    test_img.save("p5_brush_test.png")
    print("\n✓ 测试图像已保存为 p5_brush_test.png")
    print("\n=== 测试完成 ===")
    print("请查看生成的测试图像，观察以下效果：")
    print("1. 上部：不同速度的线条（左慢右快，笔触应从粗到细）")
    print("2. 中部：曲线绘制（应呈现自然的粗细变化）")
    print("3. 下部：不同压力的线条（左低右高，笔触应从细到粗）")

if __name__ == "__main__":
    test_p5_brush_algorithm()
