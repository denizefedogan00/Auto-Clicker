"""
Auto Clicker Engine Module.
Handles the actual clicking/key pressing execution in a separate thread.
"""

import threading
import time
from typing import Optional, Callable
from pynput.mouse import Button, Controller as MouseController
from pynput.keyboard import Key, Controller as KeyboardController

from config import MOUSE_BUTTON_MAP


class AutoClickerEngine:
    """
    Engine that performs auto-clicking or key pressing.
    
    Runs in a separate thread to prevent GUI freezing.
    Provides thread-safe start/stop functionality.
    """
    
    def __init__(self, on_status_change: Optional[Callable[[bool], None]] = None):
        """
        Initialize the auto-clicker engine.
        
        Args:
            on_status_change: Callback when running status changes
        """
        self._mouse = MouseController()
        self._keyboard = KeyboardController()
        
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._is_running = False
        self._lock = threading.Lock()
        
        self._on_status_change = on_status_change
        
        # Current settings
        self._input_type = "mouse"  # "mouse" or "keyboard"
        self._mouse_button = "left"
        self._keyboard_key = "a"
        self._interval_ms = 100
    
    def configure(
        self,
        input_type: str,
        mouse_button: Optional[str] = None,
        keyboard_key: Optional[str] = None,
        interval_ms: int = 100
    ) -> None:
        """
        Configure the auto-clicker settings.
        
        Args:
            input_type: "mouse" or "keyboard"
            mouse_button: Mouse button name (left, right, middle)
            keyboard_key: Keyboard key to press
            interval_ms: Interval between actions in milliseconds
        """
        with self._lock:
            self._input_type = input_type
            
            if mouse_button:
                self._mouse_button = mouse_button
            
            if keyboard_key:
                self._keyboard_key = keyboard_key
            
            self._interval_ms = max(1, interval_ms)
    
    def start(self) -> bool:
        """
        Start the auto-clicking thread.
        
        Returns:
            True if started successfully, False if already running
        """
        with self._lock:
            if self._is_running:
                return False
            
            self._stop_event.clear()
            self._is_running = True
            
            # Create and start the worker thread
            self._thread = threading.Thread(
                target=self._worker_loop,
                daemon=True,
                name="AutoClickerWorker"
            )
            self._thread.start()
            
            # Notify status change
            if self._on_status_change:
                self._on_status_change(True)
            
            return True
    
    def stop(self) -> bool:
        """
        Stop the auto-clicking thread.
        
        Returns:
            True if stopped successfully, False if not running
        """
        with self._lock:
            if not self._is_running:
                return False
            
            # Signal the thread to stop
            self._stop_event.set()
            self._is_running = False
            
            # Notify status change
            if self._on_status_change:
                self._on_status_change(False)
            
            return True
    
    def toggle(self) -> bool:
        """
        Toggle between running and stopped states.
        
        Returns:
            True if now running, False if now stopped
        """
        with self._lock:
            is_running = self._is_running
        
        if is_running:
            self.stop()
            return False
        else:
            self.start()
            return True
    
    def _worker_loop(self) -> None:
        """
        Main worker loop that performs the clicking/key pressing.
        Runs in a separate thread.
        """
        # Calculate sleep time in seconds
        interval_sec = self._interval_ms / 1000.0
        
        # Use smaller sleep chunks for responsiveness
        # This allows faster response to stop signals
        chunk_size = min(0.01, interval_sec)  # 10ms chunks max
        
        while not self._stop_event.is_set():
            # Perform the action
            self._perform_action()
            
            # Sleep in small chunks to allow quick stop response
            elapsed = 0.0
            while elapsed < interval_sec and not self._stop_event.is_set():
                sleep_time = min(chunk_size, interval_sec - elapsed)
                time.sleep(sleep_time)
                elapsed += sleep_time
    
    def _perform_action(self) -> None:
        """Perform the configured click or key press action."""
        try:
            if self._input_type == "mouse":
                self._perform_mouse_click()
            else:
                self._perform_key_press()
        except Exception as e:
            # Log error but don't crash the thread
            print(f"Error performing action: {e}")
    
    def _perform_mouse_click(self) -> None:
        """Perform a mouse click."""
        button_map = {
            "left": Button.left,
            "right": Button.right,
            "middle": Button.middle
        }
        
        button = button_map.get(self._mouse_button, Button.left)
        self._mouse.click(button)
    
    def _perform_key_press(self) -> None:
        """Perform a keyboard key press."""
        key_name = self._keyboard_key.lower()
        
        # Map special key names to pynput Key objects
        special_keys = {
            "space": Key.space,
            "enter": Key.enter,
            "tab": Key.tab,
            "backspace": Key.backspace,
            "delete": Key.delete,
            "escape": Key.esc,
            "esc": Key.esc,
            "up": Key.up,
            "down": Key.down,
            "left": Key.left,
            "right": Key.right,
            "home": Key.home,
            "end": Key.end,
            "page_up": Key.page_up,
            "page_down": Key.page_down,
            "insert": Key.insert,
            "f1": Key.f1, "f2": Key.f2, "f3": Key.f3, "f4": Key.f4,
            "f5": Key.f5, "f6": Key.f6, "f7": Key.f7, "f8": Key.f8,
            "f9": Key.f9, "f10": Key.f10, "f11": Key.f11, "f12": Key.f12,
            "shift": Key.shift, "ctrl": Key.ctrl, "alt": Key.alt,
            "caps_lock": Key.caps_lock, "num_lock": Key.num_lock,
        }
        
        if key_name in special_keys:
            key = special_keys[key_name]
            self._keyboard.press(key)
            self._keyboard.release(key)
        else:
            # Regular character key
            if len(key_name) == 1:
                self._keyboard.press(key_name)
                self._keyboard.release(key_name)
    
    @property
    def is_running(self) -> bool:
        """Check if the auto-clicker is currently running."""
        with self._lock:
            return self._is_running
    
    def cleanup(self) -> None:
        """Clean up resources and stop any running threads."""
        self.stop()
        
        # Wait for thread to finish
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)
