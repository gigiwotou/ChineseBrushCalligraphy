from mouse_paint_app import run_mouse_paint_app


def main():
    """主函数 - 直接进入UI界面"""
    print("启动中国书法模拟器...")
    print("支持压感笔的手写毛笔字系统")
    print("="*50)
    print("功能说明:")
    print("- 按住鼠标左键并拖动开始书写")
    print("- 滚轮可调整笔刷大小")
    print("- 每次书写会消耗墨水")
    print("- 墨水不足时点击'掭笔蘸墨'按钮")
    print("- 可在右侧面板手动选择输入设备")
    print("="*50)
    run_mouse_paint_app()


if __name__ == "__main__":
    main()