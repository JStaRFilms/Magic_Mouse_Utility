# OpenMagic

A custom, lightweight Windows driver for the Apple Magic Mouse.

## Installation

1.  Ensure you have Python 3.10+ installed.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Important:** You may need the HIDAPI DLLs or compatible backend for Windows. `pip install hidapi` usually handles this, but if issues arise, check [hidapi documentation](https://github.com/trezor/cython-hidapi).

## Usage

Run the main driver:
```bash
python main.py
```

To test connection:
```bash
python test_connection.py
```
