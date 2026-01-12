"""
Configuration constants for the Auto Clicker application.
Contains all default values, colors, and settings.
"""

# =============================================================================
# APPLICATION SETTINGS
# =============================================================================
APP_TITLE = "Auto Clicker"
APP_VERSION = "1.0.0"
WINDOW_WIDTH = 450
WINDOW_HEIGHT = 600
RESIZABLE = True

# =============================================================================
# DEFAULT VALUES
# =============================================================================
DEFAULT_INTERVAL_MS = 100  # Default click/key interval in milliseconds
MIN_INTERVAL_MS = 1        # Minimum allowed interval
MAX_INTERVAL_MS = 60000    # Maximum allowed interval (1 minute)

# =============================================================================
# HOTKEY SETTINGS
# =============================================================================
TOGGLE_HOTKEY = "F9"       # Global hotkey to start/stop

# =============================================================================
# COLOR SCHEME (Dark Theme)
# =============================================================================
COLORS = {
    # Background colors
    "bg_primary": "#1a1a2e",
    "bg_secondary": "#16213e",
    "bg_tertiary": "#0f3460",
    "bg_card": "#1f2937",
    
    # Accent colors
    "accent_primary": "#e94560",
    "accent_secondary": "#7c3aed",
    "accent_gradient_start": "#667eea",
    "accent_gradient_end": "#764ba2",
    
    # Status colors
    "status_running": "#10b981",
    "status_stopped": "#ef4444",
    "status_running_bg": "#064e3b",
    "status_stopped_bg": "#7f1d1d",
    
    # Text colors
    "text_primary": "#ffffff",
    "text_secondary": "#94a3b8",
    "text_muted": "#64748b",
    
    # Border colors
    "border": "#374151",
    "border_focus": "#6366f1",
    
    # Button colors
    "button_hover": "#4c1d95",
    "button_active": "#5b21b6",
}

# =============================================================================
# MOUSE BUTTON OPTIONS
# =============================================================================
MOUSE_BUTTONS = ["Left Click", "Right Click", "Middle Click"]

# Map display names to pynput button names
MOUSE_BUTTON_MAP = {
    "Left Click": "left",
    "Right Click": "right",
    "Middle Click": "middle",
}

# =============================================================================
# INPUT TYPE OPTIONS
# =============================================================================
INPUT_TYPES = ["Mouse Button", "Keyboard Key"]
