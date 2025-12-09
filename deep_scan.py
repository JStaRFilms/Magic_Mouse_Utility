import hid
import time

def deep_scan():
    print("--- OpenMagic Deep Scan & Shotgun ---")
    
    target_device = None
    
    # SCANNING: Look for anything that looks like a Magic Mouse
    print("Scanning ALL HID devices...")
    for d in hid.enumerate():
        # Check for Apple VID (0x05AC) OR if the Product String says "Magic"
        is_apple = (d['vendor_id'] == 0x05AC)
        is_magic = ("Magic" in d['product_string'])
        
        if is_apple or is_magic:
            print(f"\nFOUND: {d['product_string']}")
            print(f"  Path: {d['path']}")
            print(f"  VID: {hex(d['vendor_id'])} | PID: {hex(d['product_id'])}")
            print(f"  Usage Page: {hex(d['usage_page'])} (We want 0xff00 or 65280)")
            
            # If we find the VENDOR SPECIFIC PAGE (0xFF00), this is the one!
            if d['usage_page'] >= 0xFF00:
                print("  🎯 JACKPOT! This is the Vendor Interface.")
                target_device = d
            # Fallback: If we can't find the vendor page, try the mouse page as a last resort
            elif d['usage_page'] == 0x1 and not target_device:
                 print("  (Marking as fallback target...)")
                 # target_device = d  <-- actually, let's NOT use the mouse interface yet. It fails.

    if not target_device:
        print("\n❌ Could not find the Vendor Specific Interface (Usage Page 0xFF00).")
        print("ACTION: Ensure 'HID-compliant vendor-defined device' is ENABLED in Device Manager.")
        return

    print(f"\n--- ATTACKING TARGET: {target_device['path']} ---")
    
    try:
        h = hid.device()
        h.open_path(target_device['path'])
        h.set_nonblocking(True)
        print("✅ Device Opened.")

        # THE SHOTGUN: Try every known initialization command
        # Format: (Report ID, [Bytes])
        # Note: Report ID is usually the first byte of the list in hidapi write()
        
        commands = [
            # Magic Mouse 1 "Enable Touch"
            ([0xF1, 0xD2], "MM1 Enable (Output)"),
            
            # Magic Mouse 2 "Enable Touch" (Often Feature Report 0xD7 or 0xF1)
            ([0xF1, 0xD2], "MM2 Enable (Feature Mode)"), 
            
            # Another common MM2 wake-up sequence
            ([0xD7, 0x01], "MM2 Alt Enable (0xD7)"),
        ]

        for data, name in commands:
            print(f"Trying {name}...")
            try:
                # Try as Set Feature (Most likely for MM2)
                h.send_feature_report(data)
                print("  -> Feature Report Sent.")
            except Exception as e:
                print(f"  -> Feature Failed: {e}")
            
            try:
                # Try as Output Report (Most likely for MM1)
                h.write(data)
                print("  -> Output Report Sent.")
            except Exception as e:
                pass

        print("\n--- LISTENING FOR DATA (Touch the mouse now!) ---")
        start = time.time()
        while time.time() - start < 5:
            d = h.read(64)
            if d:
                print(f"🔥 DATA RECEIVED: {[hex(x) for x in d]}")
            time.sleep(0.01)
            
        h.close()
        
    except Exception as e:
        print(f"❌ Critical Error: {e}")

if __name__ == "__main__":
    deep_scan()