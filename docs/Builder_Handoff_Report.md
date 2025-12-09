# OpenMagic Enhancer (Bootcamp Edition)

## Status: Ready for Use

The "Enhancer" utility is now active. It runs in the background and remaps Magic Mouse gestures to "Pro" features using the standard Windows drivers.

## Features (Active)
1.  **Volume Control**: Horizontal Scroll (Left/Right) controls System Volume.
2.  **Zoom**: Hold `Right Click` + Scroll Up/Down to Zoom In/Out (`Ctrl +/-`).
3.  **Middle Click**: Click `Left` + `Right` buttons simultaneously (simulates Middle Click).

## Usage
1.  **Launch**:
    ```bash
    python main.py
    ```
    *A blue/white icon will appear in the System Tray.*

2.  **Configuration**:
    *   Right click the Tray Icon to Toggle "Active" or Quit.

## Troubleshooting
*   **Permissions**: If gestures do not trigger (e.g. Volume), ensure the terminal/python has Accessibility/Input Monitoring permissions if requested by Windows (less common on Win than Mac, but possible with Admin tools).
*   **Conflicts**: If Zooming also scrolls the page, it's because the interceptor does not block the native scroll event to avoid "locking" the mouse if the script crashes. This is a design choice for stability.

## Files
- `src/interceptor.py`: Logic engine.
- `main.py`: Tray application.
