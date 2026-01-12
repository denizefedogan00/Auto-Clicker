# ⚡ Auto Clicker Pro

A modern, feature-rich auto-clicker application for Windows built with Python and customtkinter.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Platform](https://img.shields.io/badge/Platform-Windows-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## ✨ Features

- **🖱️ Mouse & Keyboard Support** - Click any mouse button or press any keyboard key
- **⚡ Configurable Speed** - Set intervals from 1ms to 60,000ms
- **🔑 Global Hotkey** - F9 works even when minimized
- **🎨 Modern Dark Theme** - Beautiful, easy-on-the-eyes interface
- **🧵 Thread-Safe** - Smooth performance without GUI freezing
- **💻 Low CPU Usage** - Efficient execution loop

## 📦 Installation

### Prerequisites

- Python 3.10 or higher
- Windows OS

### Install Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install customtkinter>=5.2.0 pynput>=1.7.6 keyboard>=0.13.5
```

## 🚀 Usage

### Run the Application

```bash
python main.py
```

### Controls

1. **Select Input Type**
   - Choose between "Mouse Button" or "Keyboard Key"

2. **Configure Action**
   - For mouse: Select Left, Right, or Middle click
   - For keyboard: Click "Capture Key" and press any key

3. **Set Speed**
   - Enter the interval in milliseconds (1ms - 60,000ms)

4. **Start/Stop**
   - Press **F9** to toggle auto-clicking on/off
   - Works even when the application is minimized!

## 📁 Project Structure

```
auto-clicker/
├── main.py              # Application entry point
├── gui.py               # GUI implementation (customtkinter)
├── auto_clicker_engine.py  # Click/key execution engine
├── input_handler.py     # Keyboard detection & hotkey handling
├── config.py            # Configuration constants
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

## 🛠️ Technical Details

### Architecture

- **GUI Module** (`gui.py`): Handles all UI rendering and user interaction
- **Engine Module** (`auto_clicker_engine.py`): Performs clicking/key pressing in a separate thread
- **Input Handler** (`input_handler.py`): Manages global hotkeys and key capture
- **Config** (`config.py`): Centralized configuration and constants

### Thread Safety

The auto-clicker engine runs in a dedicated daemon thread with proper synchronization:
- Uses `threading.Event` for clean stop signals
- Thread lock for state access
- Small sleep chunks for responsive stopping

### Libraries Used

| Library | Purpose |
|---------|---------|
| `customtkinter` | Modern dark-themed GUI |
| `pynput` | Mouse and keyboard control |
| `keyboard` | Global hotkey detection |

## ⚠️ Important Notes

1. **Administrator Rights**: Some applications may require running as administrator for the auto-clicker to work
2. **Anti-Virus**: Some anti-virus software may flag auto-clickers - this is a false positive
3. **Responsible Use**: Use responsibly and in accordance with application terms of service

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Feel free to submit issues and pull requests.
