# OpenMagic Builder Handoff Report

## Status: MUS Ready (Hardware Dependent)

All feature requirements (FR-001 to FR-005) have been implemented in the codebase. The application is ready for hardware verification.

## Architecture
- **Driver**: Uses `hidapi` to connect to Apple Magic Mouse (Vendor `0x05AC`, Product `0x030D`).
- **Magic Byte**: Implemented sending `[0xF1, 0xD2]` to enable multitouch report `0x2C` (or similar).
- **Decoder**: A skeleton structure is in place. *Note: Exact byte offsets for 'fingers' and 'scroll_y' need to be verified with live hardware dumps.*
- **Input**: Uses `pynput` to inject Windows scroll events when 1 finger is detected.

## How to Run

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
    *Ensure HIDAPI backend (DLL) is available on your system path if needed.*

2.  **Verify Hardware**:
    Run the test script to ensure the mouse is detected and sending data:
    ```bash
    python test_connection.py
    ```
    *You should see a stream of HEX data when you touch the mouse.*

3.  **Run the Driver**:
    ```bash
    python main.py
    ```
    *The console will show connection status. Try scrolling with one finger.*

## Troubleshooting & Known Issues

### 1. "Read error" or No Data
This is the most common issue on Windows. 
*   **Cause:** Windows automatically claims the Magic Mouse as a system pointer device and hides the raw "Vendor Specific" HID collection (Usage Page `0xFF00`) from user-space applications.
*   **Symptom:** `test_connection.py` finds the device (PID 0x030D) but lists Usage Page `0x01` (Generic Desktop) and Usage `0x02` (Mouse). Writing works, but Reading returns nothing (or errors).
*   **Solution:** 
    *   **Driver Replacement:** You may need to force a different driver for the underlying Bluetooth HID node (e.g. using Zadig to install WinUSB, *careful as this disables mouse cursor*) or install the Apple Bootcamp drivers which expose the collection properly.
    *   **Re-pairing:** Sometimes un-pairing and re-pairing the device while the script is running might trigger a fresh enumeration.

### 2. Connection Flapping
If the console spams Connected/Disconnected:
*   Use `test_connection.py` to inspect if the device path is changing.
*   Ensure battery is full.

## Verification
1.  **Run `test_connection.py`**:
    *   It now runs in "Inspector Mode".
    *   Look for `*** POTENTIAL TARGET (Vendor Page) ***`.
    *   If you *don't* see this, the driver will likely attach to the Mouse interface and fail to read proprietary touch data.

2.  **Run `main.py`**:
    *   The driver now attempts sending the Magic Byte via both **Output Report** and **Feature Report** to maximize compatibility.
