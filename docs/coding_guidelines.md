# OpenMagic Coding Guidelines

## 1. Core Philosophy

- **Simplicity over Abstraction:** We are writing a driver. Latency matters. Keep the loop tight.
    
- **Crash-Safe:** If the mouse disconnects, the app must not crash. It should enter a "Scanning" state.
    
- **Modular:** Separate the _Hardware Layer_ (talking to the mouse) from the _Logic Layer_ (decoding) and the _OS Layer_ (injecting clicks).
    

## 2. Tech Stack & Standards

- **Language:** Python 3.10+
    
- **Dependencies:**
    
    - `hidapi` (Hardware communication)
        
    - `pynput` or `pyautogui` (Input injection)
        
    - `pystray` (System tray integration - Future)
        
- **Style:** Follow **PEP 8**.
    
    - Use `snake_case` for functions/variables.
        
    - Use `PascalCase` for Classes.
        

## 3. Structure

- `/src`: Main source code.
    
    - `/drivers`: Low-level HID communication.
        
    - `/decoders`: Logic to parse hex bytes.
        
    - `/gestures`: Logic to trigger Windows actions.
        
- `main.py`: Entry point.
    

## 4. Error Handling

- Wrap all HID interactions in `try/except` blocks to handle Bluetooth timeouts gracefully.
    
- Use `logging` instead of `print` for debugging.
    