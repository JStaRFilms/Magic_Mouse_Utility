from pynput.mouse import Controller
import logging

class InputController:
    def __init__(self):
        self.mouse = Controller()
        self.logger = logging.getLogger("Input")
        self.last_scroll_y = 0
        self.scrolling_active = False
        
        # Tuning parameters
        self.SCROLL_THRESHOLD = 5 # Minimum delta to trigger scroll
        self.SCROLL_SCALE = 0.1   # Windows scroll steps are sensitive

    def process_touch(self, state):
        """
        Maps decoded state to OS actions.
        state: {'fingers': int, 'scroll_y': int, ...}
        """
        if not state:
            return

        fingers = state.get('fingers', 0)
        current_y = state.get('scroll_y', 0)

        # FR-004: Scroll Injection
        if fingers == 1:
            if not self.scrolling_active:
                self.scrolling_active = True
                self.last_scroll_y = current_y
                return # Skip first frame to establish baseline

            delta = current_y - self.last_scroll_y
            
            # Dead zone check
            if abs(delta) > self.SCROLL_THRESHOLD:
                # Windows scroll direction: positive is UP.
                # If dragging finger UP (increasing Y typically), content moves DOWN -> Scroll UP.
                # We might need to invert depending on raw data polarity.
                
                scroll_amount = delta * self.SCROLL_SCALE
                self.mouse.scroll(0, scroll_amount)
                self.logger.debug(f"Scroll: {scroll_amount} (Delta: {delta})")
                
                self.last_scroll_y = current_y
        else:
            self.scrolling_active = False
            # self.last_scroll_y = 0 # Optional reset
