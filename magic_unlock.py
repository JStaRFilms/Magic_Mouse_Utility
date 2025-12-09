import pywinusb.hid as hid
import time
from collections import defaultdict

def sample_handler(data):
    # This function runs every time the mouse sends data
    print(f"🔥 RAW DATA: {[hex(x) for x in data]}")

def unlock_magic_mouse():
    print("--- OpenMagic: The Trojan Horse Unlocker ---")
    
    # Filter for Apple Devices (VID 0x05AC)
    # We look for Usage Page 1 (Generic Desktop) because that's all Windows sees right now.
    target_usage_page = 0x01 
    target_usage = 0x02      # Mouse
    
    filter = hid.HidDeviceFilter(vendor_id=0x05AC)
    devices = filter.get_devices()
    
    if not devices:
        print("❌ No Apple devices found. Make sure it is paired!")
        return

    print(f"Found {len(devices)} Apple HID devices.")
    
    for device in devices:
        print(f"\nTargeting: {device}")
        try:
            device.open()
            print("✅ Device Opened successfully.")
            
            # Subscribe to reports (Listen mode)
            device.set_raw_data_handler(sample_handler)
            
            print("📢 Attempting to send MAGIC BYTES...")
            
            # STRATEGY: Find an Output report and blast the activation code
            # The Magic Mouse 2 usually activates with a Feature Report to ID 0xF1 or 0xD7
            
            # Attempt 1: Feature Report 0xF1 (Standard Magic Mouse Enable)
            # The format is often [ReportID, Data, Data...]
            magic_payload = [0xF1, 0xD2] 
            
            # We need to find a 'feature' report buffer to write to
            feature_reports = device.find_feature_reports()
            
            sent = False
            for report in feature_reports:
                if report.report_id == 0xF1:
                    print(f"  -> Found Feature Report 0xF1! Sending enable code...")
                    report.set_raw_data([0xF1, 0xD2] + [0]* (len(report.get_raw_data()) - 2))
                    report.send()
                    sent = True
                    break
            
            if not sent:
                print("  -> No direct 0xF1 Feature Report found. Trying blind generic write...")
                # Try to force it via standard output if feature fails
                output_reports = device.find_output_reports()
                if output_reports:
                    # Just grab the first one and try to write to it
                    target = output_reports[0]
                    # This is risky but we are vibecoding
                    print(f"  -> Writing to Output Report ID: {hex(target.report_id)}")
                    # Try to pad the data to match report length
                    buffer = [0xD2] * len(target.get_raw_data()) 
                    buffer[0] = 0xF1 # Set Report ID
                    buffer[1] = 0xD2 # Set Command
                    target.set_raw_data(buffer)
                    target.send()

            print("⏳ Listening for touch data (Move your finger!)... (Press Ctrl+C to stop)")
            
            # Keep script alive to listen
            start = time.time()
            while time.time() - start < 10:
                time.sleep(0.1)
                
            device.close()
            
        except Exception as e:
            print(f"❌ Failed to communicate: {e}")
        finally:
            if device.is_opened():
                device.close()

if __name__ == "__main__":
    unlock_magic_mouse()