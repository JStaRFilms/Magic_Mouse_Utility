import hid
import time
import sys

def test():
    print("--- OpenMagic Interface Inspector ---")
    
    found_devices = []
    print("Scanning for ALL Apple Devices (VID 0x05AC)...")
    
    # Enumerate everything
    for d in hid.enumerate():
        # Check for Apple Vendor ID
        if d['vendor_id'] == 0x05AC:
            print(f"\nProduct: {d['product_string']}")
            print(f"  PID: {hex(d['product_id'])}")
            print(f"  Interface: {d['interface_number']}")
            print(f"  Usage Page: {hex(d['usage_page'])}")
            print(f"  Usage: {hex(d['usage'])}")
            print(f"  Path: {d['path']}")
            
            # Highlight if it looks like what we want (Vendor Defined)
            if d['usage_page'] >= 0xFF00:
                print("  *** POTENTIAL TARGET (Vendor Page) ***")
            
            if d['product_id'] in [0x030D, 0x0269]:
                found_devices.append(d)

    print("\n-------------------------------")
    if not found_devices:
        print("No Magic Mouse PIDs found.")
    else:
        print(f"Found {len(found_devices)} Magic Mouse related interfaces.")
        
        # If we found a Vendor page one, let's try that one specifically.
        targets = [d for d in found_devices if d['usage_page'] >= 0xFF00]
        
        if not targets:
            print("No Vendor Specific interface found. Windows might be hiding it?")
            # Fallback: Try all found
            targets = found_devices
        
        for dev in targets:
            print(f"\nAttempting verification on: Path ending in ...{str(dev['path'])[-20:]}")
            print(f"Usage Page: {hex(dev['usage_page'])}")
            
            try:
                h = hid.device()
                h.open_path(dev['path'])
                h.set_nonblocking(True)
                print("  OPENED.")
                
                # Magic Byte Attempts
                # 1. Standard Output Report [0xF1, 0xD2]
                try:
                    h.write([0xF1, 0xD2])
                    print("  Sent Output Report [0xF1, 0xD2]")
                except Exception as e:
                    print(f"  Output Report failed: {e}")

                # 2. Feature Report (Some devices use this)
                try:
                    # Report ID + Data. 
                    # Often Feature Reports need to be padded or specific size.
                    # Just trying same seq as feature.
                    h.send_feature_report([0xF1, 0xD2])
                    print("  Sent Feature Report [0xF1, 0xD2]")
                except Exception as e:
                    print(f"  Feature Report failed: {e}")

                # Read loop
                print("  Reading (2s)...")
                start = time.time()
                got_data = False
                while time.time() - start < 2:
                    try:
                        d = h.read(64)
                        if d:
                            print(f"  DATA: {[hex(x) for x in d]}")
                            got_data = True
                            # If we get data, keep reading a bit to see if it flows
                            if len(d) > 8: 
                                print("  (Looks like touch data!)")
                    except Exception as e:
                        pass 
                    time.sleep(0.01)
                
                if not got_data:
                    print("  No data.")
                h.close()
                print("  CLOSED.")
            except Exception as e:
                print(f"  Error: {e}")

if __name__ == "__main__":
    test()
