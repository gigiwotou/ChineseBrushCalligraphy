# Chinese Brush Calligraphy Simulator

A realistic Chinese brush calligraphy simulator with pressure sensitivity support, designed to mimic the authentic experience of writing with a traditional brush.

## Features

### Core Functionality
- **Pressure Sensitivity**: Supports real pressure-sensitive pens and tablets
- **Automatic Device Recognition**: Automatically detects mouse or tablet input
- **Real-time Drawing**: Smooth, real-time brush stroke rendering
- **Ink Simulation**: Realistic ink consumption and moisture control
- **Adjustable Parameters**: Fine-tune brush properties in real-time

### Brush Physics
- **p5.js Inspired Algorithm**: Advanced brush physics based on p5.js implementation
- **Velocity-based Stroke Width**: Faster movement creates thinner strokes
- **Dynamic Minimum Radius**: Adjusts minimum stroke width based on speed
- **Multi-layered Texture**: Realistic brush texture with multiple offset lines
- **Smooth Interpolation**: Reduced segment feeling for fluid lines

### User Interface
- **Intuitive Controls**: Easy-to-use parameter adjustment sliders
- **Input Device Selection**: Manual override for input device type
- **Pressure Enhancement**: Adjustable pressure sensitivity
- **Real-time Status**: Live display of pressure and device information
- **Ink Level Indicator**: Visual feedback for ink moisture

## Requirements

```
numpy>=1.21.0
Pillow>=8.3.2
matplotlib>=3.4.3
pyglet>=1.5.27
pywin32>=227; sys_platform == 'win32'
```

## Installation

### 1. Clone the Repository
```bash
git clone https://github.com/gigiwotou/ChineseBrushCalligraphy.git
cd ChineseBrushCalligraphy
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

## Usage

### Run the Application
```bash
python main.py
```

### Basic Controls
- **Mouse/Tablet**: Hold and drag to draw
- **Scroll Wheel**: Adjust brush size
- **Input Device Selection**: Manual switch between mouse/tablet/auto
- **Pressure Enhancement**: Adjust sensitivity with the slider
- **Reload Ink**: Click "掭笔蘸墨" when ink is low

### Parameter Adjustment
- **Brush Size**: 3-30 pixels
- **Brush Hardness**: 0.0-1.0
- **Pressure Enhancement**: 0.1-1.0
- **Input Device**: Auto/Mouse/Tablet

## Technical Details

### Brush Algorithm
The simulator implements a physics-based brush model with:
- Spring and friction physics for realistic pen movement
- Velocity-dependent stroke width
- Multi-layered rendering for brush texture
- Smooth interpolation to reduce segment feeling
- Dynamic minimum radius based on speed

### Pressure Handling
- Real pressure from tablets is directly mapped to brush size
- Mouse input uses velocity-based pressure simulation
- Automatic device detection with fallback mechanisms
- Configurable pressure sensitivity

### File Structure
```
├── main.py                  # Main entry point
├── mouse_paint_app.py       # Main application GUI
├── improved_brush.py        # Brush physics and rendering
├── pressure_api_handler.py  # Pressure device support
├── requirements.txt         # Dependencies
└── README.md               # This file
```

## Contributing

Contributions are welcome! Please feel free to submit issues, feature requests, or pull requests.

## License

MIT License - feel free to use this project for learning, personal use, or commercial purposes.

## Acknowledgments

- Inspired by traditional Chinese calligraphy
- Based on p5.js brush physics algorithms
- Built with Python and Tkinter for cross-platform compatibility

---

Enjoy creating beautiful Chinese brush calligraphy with this simulator!