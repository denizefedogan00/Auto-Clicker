"""
Auto Clicker Pro - Main Entry Point

A modern Windows auto-clicker application with:
- Mouse button and keyboard key support
- Configurable click/key speed
- Global F9 hotkey for start/stop
- Modern dark theme GUI

Author: Auto Clicker Pro
Version: 1.0.0
Python: 3.10+
"""

import sys
import ctypes

# Improve Windows DPI awareness for sharp UI
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # Per-monitor DPI awareness
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


def main():
    """Main entry point for the application."""
    # Check Python version
    if sys.version_info < (3, 10):
        print("Error: Python 3.10 or higher is required.")
        sys.exit(1)
    
    try:
        from gui import run_app
        run_app()
    except ImportError as e:
        print(f"Error: Missing dependencies. Please run:")
        print("  pip install -r requirements.txt")
        print(f"\nDetails: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error starting application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
