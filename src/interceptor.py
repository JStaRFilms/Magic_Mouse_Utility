"""
Magic Mouse Interceptor - Safe Mode

Only triggers desktop switching on massive, intentional horizontal swipes.
Normal panning/scrolling is left completely untouched for the driver to handle.
"""

import time
import logging
from pynput import mouse
import pyautogui


class MagicInterceptor:
    """
    Safe Mode interceptor that only responds to "yeet" level swipes.
    
    - Small scrolls: IGNORED (driver handles panning)
    - Massive swipes (|dx| > 60): Desktop switch
    """
    
    def __init__(self):
        self.logger = logging.getLogger("Interceptor")
        self.running = False
        
        # Horizontal scroll accumulator
        self.h_scroll_accum = 0
        self.last_scroll_time = 0
        
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # SAFE MODE THRESHOLDS
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        self.SWIPE_THRESHOLD = 60    # High threshold - requires intentional "yeet"
        self.RESET_TIMEOUT = 0.2     # Reset accumulator after 200ms of no input
        self.COOLDOWN = 1.0          # 1 second cooldown after desktop switch
        
        self.cooldown_until = 0
        self.mouse_listener = None

    def start(self):
        """Start listening for scroll events."""
        self.running = True
        self.logger.info("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        self.logger.info("🛡️  SAFE MODE INTERCEPTOR")
        self.logger.info("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        self.logger.info(f"   Swipe threshold: {self.SWIPE_THRESHOLD}")
        self.logger.info(f"   Cooldown: {self.COOLDOWN}s")
        self.logger.info("   Normal scrolling: UNTOUCHED")
        self.logger.info("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        
        self.mouse_listener = mouse.Listener(on_scroll=self._on_scroll)
        self.mouse_listener.start()

    def stop(self):
        """Stop the interceptor."""
        self.running = False
        if self.mouse_listener:
            self.mouse_listener.stop()
        self.logger.info("⏹️  Interceptor stopped.")

    def _on_scroll(self, x, y, dx, dy):
        """Handle scroll events - only trigger on massive horizontal swipes."""
        if not self.running:
            return
        
        now = time.time()
        
        # 1. Cooldown check - ignore all input during cooldown
        if now < self.cooldown_until:
            return
        
        # 2. Reset accumulator if idle too long
        if now - self.last_scroll_time > self.RESET_TIMEOUT:
            self.h_scroll_accum = 0
        
        self.last_scroll_time = now
        
        # 3. Accumulate horizontal scroll only
        self.h_scroll_accum += dx
        
        # 4. Check for massive swipe (the "yeet")
        if self.h_scroll_accum > self.SWIPE_THRESHOLD:
            self.logger.info("⬅️  YEET LEFT → Desktop Switch")
            pyautogui.hotkey('win', 'ctrl', 'left')
            self._reset_with_cooldown(now)
            
        elif self.h_scroll_accum < -self.SWIPE_THRESHOLD:
            self.logger.info("➡️  YEET RIGHT → Desktop Switch")
            pyautogui.hotkey('win', 'ctrl', 'right')
            self._reset_with_cooldown(now)
    
    def _reset_with_cooldown(self, now):
        """Reset accumulator and enter cooldown."""
        self.h_scroll_accum = 0
        self.cooldown_until = now + self.COOLDOWN
