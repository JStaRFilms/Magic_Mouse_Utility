import time
import logging
from pynput import mouse, keyboard
import pyautogui

class MagicInterceptor:
    def __init__(self):
        self.logger = logging.getLogger("Interceptor")
        self.running = False
        
        # Accumulator for horizontal scroll
        self.h_scroll_accum = 0
        self.last_scroll_time = 0
        
        # Thresholds
        self.SWIPE_THRESHOLD = 50    # Must accumulate 50+ ticks to trigger
        self.RESET_TIMEOUT = 0.2     # Reset accumulator if idle for 200ms
        self.COOLDOWN = 1.0          # 1 second cooldown after switch
        
        self.cooldown_until = 0
        
        self.mouse_listener = None

    def start(self):
        self.running = True
        self.logger.info("Interceptor Starting...")
        
        self.mouse_listener = mouse.Listener(on_scroll=self.on_scroll)
        self.mouse_listener.start()
        
        self.logger.info("Interceptor Active: Desktop Switch Only (Threshold: 50)")

    def stop(self):
        self.running = False
        if self.mouse_listener:
            self.mouse_listener.stop()
        self.logger.info("Interceptor Stopped.")

    def on_scroll(self, x, y, dx, dy):
        if not self.running: return
        now = time.time()
        
        # 1. Global cooldown check
        if now < self.cooldown_until:
            return
        
        # 2. Reset accumulator if idle too long
        if now - self.last_scroll_time > self.RESET_TIMEOUT:
            self.h_scroll_accum = 0
        
        self.last_scroll_time = now
        
        # 3. Accumulate horizontal scroll
        self.h_scroll_accum += dx
        
        # 4. Threshold check
        if self.h_scroll_accum > self.SWIPE_THRESHOLD:
            self.logger.info("[Event] Desktop Switch LEFT")
            pyautogui.hotkey('win', 'ctrl', 'left')
            self.h_scroll_accum = 0
            self.cooldown_until = now + self.COOLDOWN
            
        elif self.h_scroll_accum < -self.SWIPE_THRESHOLD:
            self.logger.info("[Event] Desktop Switch RIGHT")
            pyautogui.hotkey('win', 'ctrl', 'right')
            self.h_scroll_accum = 0
            self.cooldown_until = now + self.COOLDOWN
