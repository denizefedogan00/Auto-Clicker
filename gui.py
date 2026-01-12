"""
GUI Module for Auto Clicker Application.
Modern dark theme interface built with customtkinter.
Includes always-on-top status overlay window.
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from typing import Optional
import threading

from config import (
    APP_TITLE, APP_VERSION, WINDOW_WIDTH, WINDOW_HEIGHT, RESIZABLE,
    COLORS, MOUSE_BUTTON_MAP,
    DEFAULT_INTERVAL_MS, MIN_INTERVAL_MS, MAX_INTERVAL_MS, TOGGLE_HOTKEY
)
from auto_clicker_engine import AutoClickerEngine
from input_handler import InputHandler


class StatusOverlay(tk.Toplevel):
    """
    Always-on-top overlay window displaying current status.
    
    Features:
    - Semi-transparent dark background
    - Positioned in bottom-right corner
    - No taskbar icon
    - Updates in real-time
    """
    
    # Overlay dimensions
    OVERLAY_WIDTH = 140
    OVERLAY_HEIGHT = 40
    OVERLAY_MARGIN = 20
    
    def __init__(self, master):
        """Initialize the status overlay window."""
        super().__init__(master)
        
        # Configure window properties
        self.overrideredirect(True)  # Remove window decorations
        self.attributes("-topmost", True)  # Always on top
        self.attributes("-alpha", 0.9)  # Slight transparency
        
        # Try to make click-through on Windows
        try:
            self.attributes("-transparentcolor", "")
        except tk.TclError:
            pass
        
        # Dark background
        self.configure(bg="#1a1a1a")
        
        # Position in bottom-right corner
        self._position_overlay()
        
        # Create status label
        self._status_label = tk.Label(
            self,
            text="● STOPPED",
            font=("Segoe UI", 17, "bold"),
            fg=COLORS["status_stopped"],
            bg="#1a1a1a",
            padx=15,
            pady=8
        )
        self._status_label.pack(expand=True, fill="both")
        
        # Track current status
        self._is_running = False
        
        # Bind to parent close
        master.bind("<Destroy>", self._on_parent_close)
    
    def _position_overlay(self) -> None:
        """Position the overlay in the bottom-right corner of the screen."""
        # Get screen dimensions
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        # Calculate position (bottom-right with margin)
        x = screen_width - self.OVERLAY_WIDTH - self.OVERLAY_MARGIN
        y = screen_height - self.OVERLAY_HEIGHT - self.OVERLAY_MARGIN - 50  # Extra margin for taskbar
        
        self.geometry(f"{self.OVERLAY_WIDTH}x{self.OVERLAY_HEIGHT}+{x}+{y}")
    
    def update_status(self, is_running: bool) -> None:
        """
        Update the overlay status display.
        
        Args:
            is_running: True if auto-clicker is running
        """
        self._is_running = is_running
        
        if is_running:
            self._status_label.configure(
                text="● RUNNING",
                fg=COLORS["status_running"]
            )
        else:
            self._status_label.configure(
                text="● STOPPED",
                fg=COLORS["status_stopped"]
            )
    
    def _on_parent_close(self, event) -> None:
        """Handle parent window closing."""
        if event.widget == self.master:
            try:
                self.destroy()
            except tk.TclError:
                pass
    
    def cleanup(self) -> None:
        """Clean up and destroy the overlay."""
        try:
            self.destroy()
        except tk.TclError:
            pass


class AutoClickerGUI(ctk.CTk):
    """
    Main GUI class for the Auto Clicker application.
    
    Features:
    - Modern dark theme with customtkinter
    - Input type selection (Mouse/Keyboard) with click-to-capture
    - Speed configuration in milliseconds
    - Real-time status display
    - Global F9 hotkey support
    - Always-on-top status overlay
    """
    
    def __init__(self):
        """Initialize the GUI application."""
        super().__init__()
        
        # Configure appearance
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        
        # Thread-safe status tracking
        self._current_status = False
        self._status_lock = threading.Lock()
        
        # Initialize engine and input handler
        self._engine = AutoClickerEngine(on_status_change=self._on_status_change)
        self._input_handler = InputHandler()
        
        # State variables
        self._selected_input_type = "Mouse"  # "Mouse" or "Keyboard"
        self._captured_mouse_button: Optional[str] = None
        self._captured_key: Optional[str] = None
        self._is_capture_mode = False
        
        # Setup window
        self._setup_window()
        
        # Build UI
        self._create_widgets()
        
        # Create status overlay
        self._overlay = StatusOverlay(self)
        
        # Start global hotkey listener
        self._input_handler.start_global_hotkey(self._toggle_auto_click)
        
        # Bind window close event
        self.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _setup_window(self) -> None:
        """Configure the main window properties."""
        self.title(f"{APP_TITLE} v{APP_VERSION}")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.resizable(RESIZABLE, RESIZABLE)
        
        # Center window on screen
        self.update_idletasks()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - WINDOW_WIDTH) // 2
        y = (screen_height - WINDOW_HEIGHT) // 2
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{x}+{y}")
        
        # Set background color
        self.configure(fg_color=COLORS["bg_primary"])
    
    def _create_widgets(self) -> None:
        """Create all UI widgets."""
        # Main container with padding
        self._main_frame = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_primary"],
            corner_radius=0
        )
        self._main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title section
        self._create_title_section()
        
        # Input selection section
        self._create_input_section()
        
        # Speed configuration section
        self._create_speed_section()
        
        # Status section
        self._create_status_section()
        
        # Hotkey info section
        self._create_hotkey_info()
    
    def _create_title_section(self) -> None:
        """Create the title header section."""
        title_frame = ctk.CTkFrame(
            self._main_frame,
            fg_color=COLORS["bg_secondary"],
            corner_radius=15
        )
        title_frame.pack(fill="x", pady=(0, 20))
        
        # App title
        title_label = ctk.CTkLabel(
            title_frame,
            text="Auto Clicker",
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color=COLORS["text_primary"]
        )
        title_label.pack(pady=(2, 2))
    
    def _create_input_section(self) -> None:
        """Create the input type selection section."""
        # Section frame
        input_frame = ctk.CTkFrame(
            self._main_frame,
            fg_color=COLORS["bg_card"],
            corner_radius=12
        )
        input_frame.pack(fill="x", pady=(0, 15))
        
        # Section header
        header_label = ctk.CTkLabel(
            input_frame,
            text="🎯 Input Selection",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        header_label.pack(fill="x", padx=20, pady=(15, 10))
        
        # Input type selector (Mouse/Keyboard) - Segmented Button
        type_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        type_frame.pack(fill="x", padx=20, pady=(0, 10))
        
        type_label = ctk.CTkLabel(
            type_frame,
            text="Type:",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS["text_secondary"],
            width=80,
            anchor="w"
        )
        type_label.pack(side="left")
        
        self._input_type_var = ctk.StringVar(value=self._selected_input_type)
        self._input_type_segment = ctk.CTkSegmentedButton(
            type_frame,
            values=["Mouse", "Keyboard"],
            variable=self._input_type_var,
            command=self._on_input_type_change,
            width=200,
            height=35,
            corner_radius=8,
            font=ctk.CTkFont(family="Segoe UI", size=13)
        )
        self._input_type_segment.pack(side="left", padx=(10, 0))
        
        # Capture button frame
        self._capture_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        self._capture_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        # Create capture button (default for mouse)
        self._create_capture_button()
    
    def _create_capture_button(self) -> None:
        """Create the capture button based on current input type."""
        # Clear existing widgets
        for widget in self._capture_frame.winfo_children():
            widget.destroy()
        
        capture_label = ctk.CTkLabel(
            self._capture_frame,
            text="Action:",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS["text_secondary"],
            width=80,
            anchor="w"
        )
        capture_label.pack(side="left")
        
        # Determine button text based on current selection
        if self._selected_input_type == "Mouse":
            if self._captured_mouse_button:
                button_text = self._captured_mouse_button
                button_color = COLORS["bg_tertiary"]
            else:
                button_text = "🖱️ Click to Capture Mouse Button"
                button_color = COLORS["accent_primary"]
        else:
            if self._captured_key:
                button_text = f"⌨️ {self._captured_key}"
                button_color = COLORS["bg_tertiary"]
            else:
                button_text = "⌨️ Press to Capture Key"
                button_color = COLORS["accent_primary"]
        
        self._capture_btn = ctk.CTkButton(
            self._capture_frame,
            text=button_text,
            command=self._start_capture,
            width=280,
            height=40,
            corner_radius=8,
            fg_color=button_color,
            hover_color=COLORS["button_hover"],
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold")
        )
        self._capture_btn.pack(side="left", padx=(10, 0))
    
    def _create_speed_section(self) -> None:
        """Create the speed configuration section."""
        speed_frame = ctk.CTkFrame(
            self._main_frame,
            fg_color=COLORS["bg_card"],
            corner_radius=12
        )
        speed_frame.pack(fill="x", pady=(0, 15))
        
        # Section header
        header_label = ctk.CTkLabel(
            speed_frame,
            text="⏱️ Speed Configuration",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        header_label.pack(fill="x", padx=20, pady=(15, 10))
        
        # Speed input row
        speed_row = ctk.CTkFrame(speed_frame, fg_color="transparent")
        speed_row.pack(fill="x", padx=20, pady=(0, 15))
        
        speed_label = ctk.CTkLabel(
            speed_row,
            text="Interval:",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS["text_secondary"],
            width=80,
            anchor="w"
        )
        speed_label.pack(side="left")
        
        # Speed entry
        self._speed_var = ctk.StringVar(value=str(DEFAULT_INTERVAL_MS))
        self._speed_entry = ctk.CTkEntry(
            speed_row,
            textvariable=self._speed_var,
            width=150,
            height=35,
            corner_radius=8,
            fg_color=COLORS["bg_tertiary"],
            border_color=COLORS["border"],
            font=ctk.CTkFont(family="Segoe UI", size=13),
            justify="center"
        )
        self._speed_entry.pack(side="left", padx=(10, 10))
        
        # Milliseconds label
        ms_label = ctk.CTkLabel(
            speed_row,
            text="ms",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS["text_secondary"]
        )
        ms_label.pack(side="left")
        
        # Speed hint
        hint_label = ctk.CTkLabel(
            speed_frame,
            text=f"Valid range: {MIN_INTERVAL_MS} - {MAX_INTERVAL_MS} ms",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=COLORS["text_muted"]
        )
        hint_label.pack(padx=20, pady=(0, 15), anchor="w")
    
    def _create_status_section(self) -> None:
        """Create the status display section."""
        self._status_frame = ctk.CTkFrame(
            self._main_frame,
            fg_color=COLORS["bg_card"],
            corner_radius=12
        )
        self._status_frame.pack(fill="x", pady=(0, 15))
        
        # Section header - this will change based on status (centered)
        self._status_header = ctk.CTkLabel(
            self._status_frame,
            text="STOPPED",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color=COLORS["status_stopped"],
            anchor="center"
        )
        self._status_header.pack(pady=(15, 10))
        
       
        
        # Current config display
        self._config_label = ctk.CTkLabel(
            self._status_frame,
            text=self._get_config_text(),
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=COLORS["text_secondary"]
        )
        self._config_label.pack(pady=(0, 15))
    
    def _create_hotkey_info(self) -> None:
        """Create the hotkey information section."""
        hotkey_frame = ctk.CTkFrame(
            self._main_frame,
            fg_color=COLORS["bg_tertiary"],
            corner_radius=10
        )
        hotkey_frame.pack(fill="x")
        
        hotkey_label = ctk.CTkLabel(
            hotkey_frame,
            text=f"🔑 Press {TOGGLE_HOTKEY} to Start/Stop (works when minimized)",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            text_color=COLORS["text_primary"]
        )
        hotkey_label.pack(pady=12)
    
    def _get_config_text(self) -> str:
        """Get the current configuration as a display string."""
        if self._selected_input_type == "Mouse":
            action = self._captured_mouse_button if self._captured_mouse_button else "No button selected"
        else:
            action = f"Key: {self._captured_key}" if self._captured_key else "No key selected"
        
        try:
            interval = int(self._speed_var.get())
        except ValueError:
            interval = DEFAULT_INTERVAL_MS
        
        return f"{action} • {interval}ms interval"
    
    def _on_input_type_change(self, value: str) -> None:
        """Handle input type selection change."""
        self._selected_input_type = value
        self._create_capture_button()
        self._update_config_display()
    
    def _start_capture(self) -> None:
        """Start capturing input based on selected type."""
        if self._is_capture_mode:
            return
        
        self._is_capture_mode = True
        
        if self._selected_input_type == "Mouse":
            self._capture_btn.configure(
                text="🖱️ Click any mouse button...",
                fg_color=COLORS["accent_primary"]
            )
            self._input_handler.start_mouse_capture(self._on_mouse_captured)
        else:
            self._capture_btn.configure(
                text="⌨️ Press any key...",
                fg_color=COLORS["accent_primary"]
            )
            self._input_handler.start_key_capture(self._on_key_captured)
    
    def _on_mouse_captured(self, button_name: str) -> None:
        """Handle captured mouse button."""
        self._captured_mouse_button = button_name
        self._is_capture_mode = False
        
        # Update UI thread-safely
        self.after(0, self._update_capture_ui)
    
    def _on_key_captured(self, key_name: str) -> None:
        """Handle captured key."""
        self._captured_key = key_name
        self._is_capture_mode = False
        
        # Update UI thread-safely
        self.after(0, self._update_capture_ui)
    
    def _update_capture_ui(self) -> None:
        """Update the capture button after input is captured."""
        try:
            if self._selected_input_type == "Mouse":
                self._capture_btn.configure(
                    text=f"🖱️ {self._captured_mouse_button}",
                    fg_color=COLORS["bg_tertiary"]
                )
            else:
                self._capture_btn.configure(
                    text=f"⌨️ {self._captured_key}",
                    fg_color=COLORS["bg_tertiary"]
                )
            self._update_config_display()
        except tk.TclError:
            pass  # Widget may have been destroyed
    
    def _update_config_display(self) -> None:
        """Update the configuration display label."""
        try:
            self._config_label.configure(text=self._get_config_text())
        except tk.TclError:
            pass  # Widget may have been destroyed
    
    def _validate_speed(self) -> Optional[int]:
        """
        Validate the speed input.
        
        Returns:
            The validated interval in milliseconds, or None if invalid
        """
        try:
            value = int(self._speed_var.get())
            
            if value < MIN_INTERVAL_MS:
                messagebox.showwarning(
                    "Invalid Speed",
                    f"Interval must be at least {MIN_INTERVAL_MS} ms."
                )
                return None
            
            if value > MAX_INTERVAL_MS:
                messagebox.showwarning(
                    "Invalid Speed",
                    f"Interval cannot exceed {MAX_INTERVAL_MS} ms."
                )
                return None
            
            return value
            
        except ValueError:
            messagebox.showwarning(
                "Invalid Input",
                "Please enter a valid number for the interval."
            )
            return None
    
    def _toggle_auto_click(self) -> None:
        """Toggle the auto-clicker on/off."""
        # Don't toggle if we're in capture mode
        if self._is_capture_mode:
            return
        
        # Use thread-safe status check
        with self._status_lock:
            is_running = self._current_status
        
        if is_running:
            # Stop the engine
            self._engine.stop()
        else:
            # Schedule validation and start on main thread
            self.after(0, self._start_auto_click)
    
    def _start_auto_click(self) -> None:
        """Start auto-clicking after validation (runs on main thread)."""
        # Validate settings before starting
        interval = self._validate_speed()
        if interval is None:
            return
        
        # Check if input is selected
        if self._selected_input_type == "Mouse":
            if not self._captured_mouse_button:
                messagebox.showwarning(
                    "No Button Selected",
                    "Please capture a mouse button first."
                )
                return
            
            # Map display name to button name
            button_map = {
                "Left Click": "left",
                "Right Click": "right",
                "Middle Click": "middle",
            }
            mouse_button = button_map.get(self._captured_mouse_button, "left")
            
            self._engine.configure(
                input_type="mouse",
                mouse_button=mouse_button,
                interval_ms=interval
            )
        else:
            if not self._captured_key:
                messagebox.showwarning(
                    "No Key Selected",
                    "Please capture a keyboard key first."
                )
                return
            
            self._engine.configure(
                input_type="keyboard",
                keyboard_key=self._captured_key,
                interval_ms=interval
            )
        
        # Start the engine
        self._engine.start()
    
    def _on_status_change(self, is_running: bool) -> None:
        """
        Handle status change from the engine.
        Thread-safe callback that schedules UI update.
        
        Args:
            is_running: True if now running, False if stopped
        """
        # Update internal status immediately (thread-safe)
        with self._status_lock:
            self._current_status = is_running
        
        # Schedule UI update on main thread
        try:
            self.after_idle(lambda: self._update_status_ui(is_running))
        except tk.TclError:
            pass  # Application may be closing
    
    def _update_status_ui(self, is_running: bool) -> None:
        """
        Update the status indicator UI and overlay.
        Must be called from the main thread.
        """
        try:
            if is_running:
                # Update status header text
                self._status_header.configure(
                    text="RUNNING",
                    text_color=COLORS["status_running"]
                )
                
            else:
                # Update status header text
                self._status_header.configure(
                    text="STOPPED",
                    text_color=COLORS["status_stopped"]
                    
                )
                
            
            # Update overlay
            if hasattr(self, '_overlay') and self._overlay.winfo_exists():
                self._overlay.update_status(is_running)
            
            self._update_config_display()
        except tk.TclError:
            pass  # Widget may have been destroyed
    
    def _on_close(self) -> None:
        """Handle window close event."""
        # Stop all components
        self._engine.cleanup()
        self._input_handler.stop_all()
        
        # Destroy overlay first
        if hasattr(self, '_overlay'):
            self._overlay.cleanup()
        
        # Destroy the main window
        self.destroy()


def run_app() -> None:
    """Run the Auto Clicker application."""
    app = AutoClickerGUI()
    app.mainloop()


if __name__ == "__main__":
    run_app()
