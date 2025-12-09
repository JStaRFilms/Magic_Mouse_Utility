import pystray
from PIL import Image, ImageDraw
from src.interceptor import MagicInterceptor
import logging
import threading
import sys
import os

# Configure minimal logging
logging.basicConfig(level=logging.INFO, format='max %(message)s')
logger = logging.getLogger("App")

class OpenMagicApp:
    def __init__(self):
        self.interceptor = MagicInterceptor()
        self.icon = None
        self.active = True

    def create_image(self, width, height, color1, color2):
        # Generate a simple icon
        image = Image.new('RGB', (width, height), color1)
        dc = ImageDraw.Draw(image)
        dc.rectangle(
            (width // 2, 0, width, height // 2),
            fill=color2)
        dc.rectangle(
            (0, height // 2, width // 2, height),
            fill=color2)
        return image

    def on_clicked(self, icon, item):
        if str(item) == "Quit":
            self.stop()
        elif str(item) == "Active":
            # Toggle state (Todo: implement pause in interceptor)
            self.active = not item.checked 
            # We would need to pass this state down to interceptor if we want real pause
            # For now just toggle the checkmark visual
            pass

    def setup_tray(self):
        # Create the icon
        icon_image = self.create_image(64, 64, 'white', 'blue')
        
        self.icon = pystray.Icon(
            "OpenMagic", 
            icon_image, 
            "OpenMagic Enhancer",
            menu=pystray.Menu(
                pystray.MenuItem("Active", self.on_clicked, checked=lambda item: self.active),
                pystray.MenuItem("Quit", self.on_clicked)
            )
        )

    def run(self):
        # Start Interceptor in background thread
        t = threading.Thread(target=self.interceptor.start)
        t.daemon = True
        t.start()
        
        # Run Tray (Blocking)
        logger.info("OpenMagic Running in Tray.")
        self.setup_tray()
        self.icon.run()

    def stop(self):
        self.interceptor.stop()
        self.icon.stop()
        sys.exit(0)

if __name__ == "__main__":
    app = OpenMagicApp()
    try:
        app.run()
    except KeyboardInterrupt:
        app.stop()
