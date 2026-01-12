"""
Input Handler Module for Auto Clicker.
Handles keyboard key detection, mouse button detection, and global hotkey listening.
"""

import keyboard
from pynput import mouse
from typing import Callable, Optional
import threading
from config import TOGGLE_HOTKEY


class InputHandler:
    """
    Manages input detection and global hotkey handling.
    
    This class is responsible for:
    - Detecting keyboard key presses for key capture
    - Detecting mouse button clicks for mouse capture
    - Managing the global F9 hotkey for start/stop
    - Providing clean start/stop for all listeners
    """
    
    def __init__(self):
        """Initialize the input handler."""
        self._key_capture_callback: Optional[Callable[[str], None]] = None
        self._mouse_capture_callback: Optional[Callable[[str], None]] = None
        self._is_capturing_key: bool = False
        self._is_capturing_mouse: bool = False
        self._toggle_callback: Optional[Callable[[], None]] = None
        self._hotkey_registered: bool = False
        self._mouse_listener: Optional[mouse.Listener] = None
        self._capture_lock = threading.Lock()
    
    def start_global_hotkey(self, toggle_callback: Callable[[], None]) -> None:
        """
        Register the global F9 hotkey for toggling auto-click.
        
        Args:
            toggle_callback: Function to call when F9 is pressed
        """
        self._toggle_callback = toggle_callback
        
        if not self._hotkey_registered:
            # Use keyboard library for global hotkey (works when minimized)
            keyboard.add_hotkey(
                TOGGLE_HOTKEY.lower(),
                self._on_toggle_hotkey,
                suppress=False  # Don't suppress the key, let it pass through
            )
            self._hotkey_registered = True
    
    def _on_toggle_hotkey(self) -> None:
        """Handle the toggle hotkey press."""
        if self._toggle_callback and not self._is_capturing_key and not self._is_capturing_mouse:
            # Only trigger if we're not in capture mode
            self._toggle_callback()
    
    # =========================================================================
    # KEYBOARD KEY CAPTURE
    # =========================================================================
    
    def start_key_capture(self, callback: Callable[[str], None]) -> None:
        """
        Start listening for a single key press to capture.
        
        Args:
            callback: Function to call with the captured key name
        """
        with self._capture_lock:
            if self._is_capturing_key:
                return
            
            self._key_capture_callback = callback
            self._is_capturing_key = True
        
        # Hook into keyboard events using read_key for cleaner capture
        def capture_thread():
            try:
                # Wait for a key press
                key_event = keyboard.read_event(suppress=False)
                
                with self._capture_lock:
                    if not self._is_capturing_key:
                        return
                    
                    if key_event.event_type == keyboard.KEY_DOWN:
                        key_name = key_event.name
                        
                        # Normalize the key name for display
                        if key_name:
                            if len(key_name) == 1:
                                key_name = key_name.upper()
                            else:
                                key_name = key_name.title()
                            
                            self._is_capturing_key = False
                            
                            # Call the callback with the captured key
                            if self._key_capture_callback:
                                self._key_capture_callback(key_name)
            except Exception:
                with self._capture_lock:
                    self._is_capturing_key = False
        
        # Run capture in a separate thread
        thread = threading.Thread(target=capture_thread, daemon=True)
        thread.start()
    
    def stop_key_capture(self) -> None:
        """Stop the key capture listener."""
        with self._capture_lock:
            self._is_capturing_key = False
            self._key_capture_callback = None
    
    # =========================================================================
    # MOUSE BUTTON CAPTURE
    # =========================================================================
    
    def start_mouse_capture(self, callback: Callable[[str], None]) -> None:
        """
        Start listening for a mouse button click to capture.
        
        Args:
            callback: Function to call with the captured button name
        """
        with self._capture_lock:
            if self._is_capturing_mouse:
                return
            
            self._mouse_capture_callback = callback
            self._is_capturing_mouse = True
        
        def on_click(x, y, button, pressed):
            """Handle mouse click during capture."""
            if not pressed:  # Only on button release
                return
            
            with self._capture_lock:
                if not self._is_capturing_mouse:
                    return False  # Stop listener
                
                # Map button to display name
                button_names = {
                    mouse.Button.left: "Left Click",
                    mouse.Button.right: "Right Click",
                    mouse.Button.middle: "Middle Click",
                }
                
                button_name = button_names.get(button, str(button))
                
                self._is_capturing_mouse = False
                
                if self._mouse_capture_callback:
                    self._mouse_capture_callback(button_name)
            
            return False  # Stop listener after capture
        
        # Start mouse listener
        self._mouse_listener = mouse.Listener(on_click=on_click)
        self._mouse_listener.start()
    
    def stop_mouse_capture(self) -> None:
        """Stop the mouse capture listener."""
        with self._capture_lock:
            self._is_capturing_mouse = False
            self._mouse_capture_callback = None
        
        if self._mouse_listener:
            try:
                self._mouse_listener.stop()
            except Exception:
                pass
            self._mouse_listener = None
    
    # =========================================================================
    # CLEANUP
    # =========================================================================
    
    def stop_all(self) -> None:
        """Stop all input listeners and clean up."""
        self.stop_key_capture()
        self.stop_mouse_capture()
        
        # Remove all hotkeys
        if self._hotkey_registered:
            try:
                keyboard.unhook_all_hotkeys()
            except Exception:
                pass
            self._hotkey_registered = False
    
    @property
    def is_capturing(self) -> bool:
        """Check if currently in any capture mode."""
        with self._capture_lock:
            return self._is_capturing_key or self._is_capturing_mouse
    
    @property
    def is_capturing_key(self) -> bool:
        """Check if currently capturing keyboard key."""
        with self._capture_lock:
            return self._is_capturing_key
    
    @property
    def is_capturing_mouse(self) -> bool:
        """Check if currently capturing mouse button."""
        with self._capture_lock:
            return self._is_capturing_mouse
