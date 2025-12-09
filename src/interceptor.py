import time
import threading
import logging
from pynput import mouse, keyboard
import pyautogui

class MagicInterceptor:
    def __init__(self):
        self.logger = logging.getLogger("Interceptor")
        self.running = False
        
        # State tracking
        self.right_click_down = False
        self.left_click_down = False
        self.last_left_click_time = 0
        self.last_right_click_time = 0
        
        # Config
        self.SIMUL_CLICK_THRESHOLD = 0.05 # 50ms overlap for middle click
        self.SCROLL_VOLUME_THRESHOLD = 0 # Debounce threshold
        self.last_vol_change = 0

        # Controllers
        self.mouse_ctl = mouse.Controller()
        self.keyboard_ctl = keyboard.Controller()
        
        self.listener = None

    def start(self):
        self.running = True
        self.logger.info("Interceptor Starting...")
        # Suppress can be dangerous if logic bugs out, so we start with non-suppress
        # and just read events. To "suppress" right click menu on zoom, we might need 
        # suppress=True on the listener, but that blocks ALL input unless we re-emit.
        # For MUS, let's just trigger the action and accept side effects first.
        # Ideally, use suppress=True for buttons if we want to swallow them.
        
        # NOTE: pynput's suppress=True blocks the event from the OS.
        # To implement "Right Click held + Scroll = Zoom, otherwise Right Click = Menu",
        # we need to swallow the right down, wait to see if scroll happens.
        # This is complex (delayed injection).
        
        # SIMPLIFICATION FOR STABILITY:
        # We will NOT suppress events initially. We will just add ON TOP.
        # Zoom will happen AND page might scroll. We can refine later.
        
        self.listener = mouse.Listener(
            on_click=self.on_click,
            on_scroll=self.on_scroll
        )
        self.listener.start()

    def stop(self):
        self.running = False
        if self.listener:
            self.listener.stop()
        self.logger.info("Interceptor Stopped.")

    def on_click(self, x, y, button, pressed):
        if not self.running: return

        now = time.time()
        
        if button == mouse.Button.left:
            self.left_click_down = pressed
            if pressed: self.last_left_click_time = now
        elif button == mouse.Button.right:
            self.right_click_down = pressed
            if pressed: self.last_right_click_time = now

        # FR-012: Middle Click Simulation
        # Logic: If both are DOWN and the second one came shortly after the first
        if self.left_click_down and self.right_click_down:
            time_diff = abs(self.last_left_click_time - self.last_right_click_time)
            if time_diff < self.SIMUL_CLICK_THRESHOLD:
                self.logger.info("Gesture: Middle Click Simulated")
                # We need to release both to prevent native actions? 
                # Or just inject middle. Injecting middle usually works.
                pyautogui.middleClick()

    def on_scroll(self, x, y, dx, dy):
        if not self.running: return

        # FR-011: Zoom (Right Click Held + Scroll)
        if self.right_click_down and dy != 0:
            direction = "in" if dy > 0 else "out"
            self.logger.info(f"Gesture: Zoom {direction}")
            
            # Zoom In: Ctrl + +
            # Zoom Out: Ctrl + -
            if dy > 0:
                with self.keyboard_ctl.pressed(keyboard.Key.ctrl):
                    self.keyboard_ctl.press('+')
                    self.keyboard_ctl.release('+') # Key.char('+') ?
                    # pyautogui is often safer for shortcuts
                    # pyautogui.hotkey('ctrl', '+')
            else:
                with self.keyboard_ctl.pressed(keyboard.Key.ctrl):
                    self.keyboard_ctl.press('-')
                    self.keyboard_ctl.release('-')
            return # Block native scroll? (Only works if listener is suppress=True)

        # FR-010: Horizontal Scroll -> Volume
        if dx != 0:
            # Simple debounce / threshold
            # Magic Mouse horizontal scroll is sensitive.
            now = time.time()
            if now - self.last_vol_change < 0.05: # Max 20hz
                return
            
            self.last_vol_change = now
            
            if dx > 0:
                self.logger.info("Gesture: Volume Up")
                pyautogui.press('volumeup')
            else:
                self.logger.info("Gesture: Volume Down")
                pyautogui.press('volumedown')
