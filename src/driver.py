import hid
import time
import logging

class MagicMouseDriver:
    VENDOR_ID = 0x05AC
    # 0x030D is Magic Mouse 2, 0x0269 is Magic Mouse 1. 
    # We'll target MM2 primarily but allow for extension.
    TARGET_PIDS = [0x030D, 0x0269] 

    def __init__(self):
        self.device = None
        self.connected = False
        self.logger = logging.getLogger("Driver")

    def find_device(self):
        """Scans for supported Magic Mouse devices."""
        self.logger.info("Scanning for Magic Mouse...")
        for device_info in hid.enumerate():
            if device_info['vendor_id'] == self.VENDOR_ID:
                if device_info['product_id'] in self.TARGET_PIDS:
                    self.logger.info(f"Found Device: {device_info['product_string']} (PID: {hex(device_info['product_id'])})")
                    return device_info
        return None

    def connect(self):
        """Attempts to connect to the first found device."""
        info = self.find_device()
        if info:
            try:
                self.device = hid.device()
                self.device.open_path(info['path'])
                self.device.set_nonblocking(True) # Important for main loop to not hang
                self.connected = True
                self.logger.info("Device Opened Successfully.")
                
                # Send Magic Byte immediately after connection
                self.enable_multitouch()
                return True
            except Exception as e:
                self.logger.error(f"Failed to open device: {e}")
                self.connected = False
                return False
        else:
            self.logger.warning("No Magic Mouse found.")
            return False

    def enable_multitouch(self):
        """Sends the report to enable multi-touch data."""
        if not self.connected or not self.device:
            return

        # Magic Mouse 2 Magic Bytes
        # Sequence: [ReportID, Data...]
        # Common sequence: 0xF1, 0xD2 (Enable Multi-touch)
        magic_seq = [0xF1, 0xD2] 
        
        try:
            # Internal internal flags often set via Feature Reports
            self.device.send_feature_report(magic_seq)
            self.logger.info(f"Sent Magic Bytes (Feature): {magic_seq}")
        except Exception as e:
            self.logger.warning(f"Feature Report failed: {e}")

        try:
            # Some stacks accept it as Output Report
            self.device.write(magic_seq)
            self.logger.info(f"Sent Magic Bytes (Output): {magic_seq}")
            time.sleep(0.1)
        except Exception as e:
            self.logger.error(f"Output Report failed: {e}")

    def read_input(self):
        """Reads start from the device. Returns raw bytes or None."""
        if not self.connected:
            return None
        
        try:
            # Read up to 64 bytes
            data = self.device.read(64)
            if data:
                return data
            return None
        except Exception as e:
            self.logger.error(f"Read error: {e}")
            # Only disconnect on fatal errors or repeated failures?
            # For now, we assume read error = disconnect to trigger re-scan.
            self.disconnect()
            return None

    def disconnect(self):
        if self.device:
            try:
                self.device.close()
            except:
                pass
        self.device = None
        self.connected = False
        self.logger.info("Disconnected.")
