"""
wiretap.py - Raw Input API sniffer for Apple Magic Mouse

Uses the Windows Raw Input API to capture raw HID reports from the Magic Mouse,
including vendor-specific touch data (Usage Page 0xFF00).
"""

import ctypes
from ctypes import wintypes, POINTER, byref, sizeof, cast, create_string_buffer
import sys

# ============================================================================
# Type Definitions (compatibility for older Python versions)
# ============================================================================

# LRESULT is not in wintypes in older Python versions
LRESULT = ctypes.c_longlong if ctypes.sizeof(ctypes.c_void_p) == 8 else ctypes.c_long

# ============================================================================
# Windows API Constants
# ============================================================================

# Window Messages
WM_INPUT = 0x00FF
WM_DESTROY = 0x0002
WM_NCCREATE = 0x0081

# Raw Input Flags
RID_INPUT = 0x10000003
RID_HEADER = 0x10000005
RIDEV_INPUTSINK = 0x00000100
RIDEV_DEVNOTIFY = 0x00002000

# Device Types
RIM_TYPEMOUSE = 0
RIM_TYPEKEYBOARD = 1
RIM_TYPEHID = 2

# Window Styles
WS_OVERLAPPED = 0x00000000

# Usage Pages
HID_USAGE_PAGE_GENERIC = 0x01
HID_USAGE_PAGE_VENDOR_DEFINED = 0xFF00

# Usage IDs
HID_USAGE_GENERIC_MOUSE = 0x02

# ============================================================================
# Structures
# ============================================================================

class RAWINPUTDEVICE(ctypes.Structure):
    _fields_ = [
        ("usUsagePage", wintypes.USHORT),
        ("usUsage", wintypes.USHORT),
        ("dwFlags", wintypes.DWORD),
        ("hwndTarget", wintypes.HWND),
    ]

class RAWINPUTHEADER(ctypes.Structure):
    _fields_ = [
        ("dwType", wintypes.DWORD),
        ("dwSize", wintypes.DWORD),
        ("hDevice", wintypes.HANDLE),
        ("wParam", wintypes.WPARAM),
    ]

class RAWMOUSE(ctypes.Structure):
    _fields_ = [
        ("usFlags", wintypes.USHORT),
        ("usButtonFlags", wintypes.USHORT),
        ("usButtonData", wintypes.USHORT),
        ("ulRawButtons", wintypes.ULONG),
        ("lLastX", wintypes.LONG),
        ("lLastY", wintypes.LONG),
        ("ulExtraInformation", wintypes.ULONG),
    ]

class RAWHID(ctypes.Structure):
    _fields_ = [
        ("dwSizeHid", wintypes.DWORD),  # Size of each HID report
        ("dwCount", wintypes.DWORD),     # Number of HID reports
        # bRawData follows - we'll handle this dynamically
    ]

class RAWINPUT_MOUSE(ctypes.Structure):
    _fields_ = [
        ("header", RAWINPUTHEADER),
        ("mouse", RAWMOUSE),
    ]

class RAWINPUT_HID(ctypes.Structure):
    _fields_ = [
        ("header", RAWINPUTHEADER),
        ("hid", RAWHID),
    ]

class WNDCLASSEX(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("style", wintypes.UINT),
        ("lpfnWndProc", ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)),
        ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int),
        ("hInstance", wintypes.HINSTANCE),
        ("hIcon", wintypes.HICON),
        ("hCursor", wintypes.HANDLE),
        ("hbrBackground", wintypes.HBRUSH),
        ("lpszMenuName", wintypes.LPCWSTR),
        ("lpszClassName", wintypes.LPCWSTR),
        ("hIconSm", wintypes.HICON),
    ]

# ============================================================================
# Windows API Functions
# ============================================================================

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

# Define function prototypes
RegisterRawInputDevices = user32.RegisterRawInputDevices
RegisterRawInputDevices.argtypes = [POINTER(RAWINPUTDEVICE), wintypes.UINT, wintypes.UINT]
RegisterRawInputDevices.restype = wintypes.BOOL

GetRawInputData = user32.GetRawInputData
GetRawInputData.argtypes = [wintypes.HANDLE, wintypes.UINT, wintypes.LPVOID, POINTER(wintypes.UINT), wintypes.UINT]
GetRawInputData.restype = wintypes.UINT

DefWindowProcW = user32.DefWindowProcW
DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
DefWindowProcW.restype = LRESULT

RegisterClassExW = user32.RegisterClassExW
RegisterClassExW.argtypes = [POINTER(WNDCLASSEX)]
RegisterClassExW.restype = wintypes.ATOM

CreateWindowExW = user32.CreateWindowExW
CreateWindowExW.argtypes = [
    wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD,
    ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
    wintypes.HWND, wintypes.HMENU, wintypes.HINSTANCE, wintypes.LPVOID
]
CreateWindowExW.restype = wintypes.HWND

GetMessageW = user32.GetMessageW
TranslateMessage = user32.TranslateMessage
DispatchMessageW = user32.DispatchMessageW
PostQuitMessage = user32.PostQuitMessage
DestroyWindow = user32.DestroyWindow

GetModuleHandleW = kernel32.GetModuleHandleW
GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
GetModuleHandleW.restype = wintypes.HMODULE

GetLastError = kernel32.GetLastError

# ============================================================================
# Global State
# ============================================================================

g_hwnd = None
g_mouse_packets = 0
g_hid_packets = 0

# ============================================================================
# Window Procedure
# ============================================================================

WNDPROC = ctypes.WINFUNCTYPE(wintypes.LPARAM, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)

@WNDPROC
def WindowProc(hwnd, msg, wparam, lparam):
    global g_mouse_packets, g_hid_packets
    
    if msg == WM_INPUT:
        # First call to get buffer size
        size = wintypes.UINT(0)
        GetRawInputData(lparam, RID_INPUT, None, byref(size), sizeof(RAWINPUTHEADER))
        
        if size.value == 0:
            return DefWindowProcW(hwnd, msg, wparam, lparam)
        
        # Allocate buffer
        buffer = create_string_buffer(size.value)
        
        # Get the actual data
        result = GetRawInputData(lparam, RID_INPUT, buffer, byref(size), sizeof(RAWINPUTHEADER))
        
        if result == 0xFFFFFFFF:  # (UINT)-1 means error
            print(f"❌ GetRawInputData failed: {GetLastError()}")
            return DefWindowProcW(hwnd, msg, wparam, lparam)
        
        # Parse header first
        header = cast(buffer, POINTER(RAWINPUTHEADER)).contents
        
        if header.dwType == RIM_TYPEMOUSE:
            g_mouse_packets += 1
            raw_input = cast(buffer, POINTER(RAWINPUT_MOUSE)).contents
            mouse_data = raw_input.mouse
            
            # Only print if there's actual movement or button activity
            if mouse_data.lLastX != 0 or mouse_data.lLastY != 0 or mouse_data.usButtonFlags != 0:
                print(f"🖱️  MOUSE: dx={mouse_data.lLastX:+4d} dy={mouse_data.lLastY:+4d} "
                      f"btn=0x{mouse_data.usButtonFlags:04X} [pkts: {g_mouse_packets}]")
        
        elif header.dwType == RIM_TYPEHID:
            g_hid_packets += 1
            
            # Parse HID header
            raw_hid = cast(buffer, POINTER(RAWINPUT_HID)).contents
            hid_info = raw_hid.hid
            
            # Get the raw bytes (they come after the RAWHID structure)
            header_offset = sizeof(RAWINPUTHEADER)
            hid_header_size = sizeof(RAWHID)
            data_offset = header_offset + hid_header_size
            
            total_data_size = hid_info.dwSizeHid * hid_info.dwCount
            
            if total_data_size > 0 and data_offset + total_data_size <= size.value:
                raw_bytes = buffer.raw[data_offset:data_offset + total_data_size]
                hex_str = ' '.join(f'{b:02X}' for b in raw_bytes)
                
                print(f"🔥 RAW: [{hex_str}] "
                      f"(size={hid_info.dwSizeHid}, count={hid_info.dwCount}) [pkts: {g_hid_packets}]")
            else:
                print(f"🔥 HID: Empty or malformed (size={hid_info.dwSizeHid}, count={hid_info.dwCount})")
        
        return 0
    
    elif msg == WM_DESTROY:
        PostQuitMessage(0)
        return 0
    
    return DefWindowProcW(hwnd, msg, wparam, lparam)

# ============================================================================
# Main Functions
# ============================================================================

def create_hidden_window():
    """Creates a hidden window to receive Raw Input messages."""
    hinstance = GetModuleHandleW(None)
    
    class_name = "MagicMouseWiretap"
    
    wc = WNDCLASSEX()
    wc.cbSize = sizeof(WNDCLASSEX)
    wc.style = 0
    wc.lpfnWndProc = WindowProc
    wc.cbClsExtra = 0
    wc.cbWndExtra = 0
    wc.hInstance = hinstance
    wc.hIcon = None
    wc.hCursor = None
    wc.hbrBackground = None
    wc.lpszMenuName = None
    wc.lpszClassName = class_name
    wc.hIconSm = None
    
    atom = RegisterClassExW(byref(wc))
    if not atom:
        raise ctypes.WinError(GetLastError())
    
    # Create a message-only window (HWND_MESSAGE = -3)
    HWND_MESSAGE = wintypes.HWND(-3)
    
    hwnd = CreateWindowExW(
        0,                  # dwExStyle
        class_name,         # lpClassName
        "Wiretap",          # lpWindowName
        0,                  # dwStyle
        0, 0, 0, 0,         # x, y, width, height
        HWND_MESSAGE,       # hWndParent - message-only window
        None,               # hMenu
        hinstance,          # hInstance
        None                # lpParam
    )
    
    if not hwnd:
        raise ctypes.WinError(GetLastError())
    
    print(f"✅ Hidden window created: hwnd=0x{hwnd:X}")
    return hwnd


def register_raw_input(hwnd):
    """Registers the window to receive Raw Input from HID devices."""
    
    devices = (RAWINPUTDEVICE * 3)()
    
    # Device 0: Standard Mouse (Usage Page 0x01, Usage 0x02)
    devices[0].usUsagePage = HID_USAGE_PAGE_GENERIC
    devices[0].usUsage = HID_USAGE_GENERIC_MOUSE
    devices[0].dwFlags = RIDEV_INPUTSINK
    devices[0].hwndTarget = hwnd
    
    # Device 1: Vendor Defined (Usage Page 0xFF00, Usage 0x01)
    # This is where Magic Mouse touch data typically appears
    devices[1].usUsagePage = HID_USAGE_PAGE_VENDOR_DEFINED
    devices[1].usUsage = 0x0001
    devices[1].dwFlags = RIDEV_INPUTSINK
    devices[1].hwndTarget = hwnd
    
    # Device 2: Vendor Defined (Usage Page 0xFF00, Usage 0x02)
    # Some devices use different usages
    devices[2].usUsagePage = HID_USAGE_PAGE_VENDOR_DEFINED
    devices[2].usUsage = 0x0002
    devices[2].dwFlags = RIDEV_INPUTSINK
    devices[2].hwndTarget = hwnd
    
    result = RegisterRawInputDevices(devices, 3, sizeof(RAWINPUTDEVICE))
    
    if not result:
        error = GetLastError()
        print(f"❌ RegisterRawInputDevices failed: {error}")
        # Try registering just the standard mouse to verify the hook works
        print("   Attempting fallback: registering standard mouse only...")
        
        result = RegisterRawInputDevices(devices, 1, sizeof(RAWINPUTDEVICE))
        if not result:
            raise ctypes.WinError(GetLastError())
        print("   ✅ Fallback succeeded: Mouse input registered")
        return False
    
    print("✅ Raw Input registered:")
    print("   • Standard Mouse (0x01:0x02)")
    print("   • Vendor Defined (0xFF00:0x01)")
    print("   • Vendor Defined (0xFF00:0x02)")
    return True


def message_loop():
    """Runs the Windows message loop."""
    print("\n" + "=" * 60)
    print("🎧 WIRETAP ACTIVE - Listening for Magic Mouse input...")
    print("   Move/click mouse to verify hook is working.")
    print("   Touch events will show as 🔥 RAW: [hex bytes]")
    print("   Press Ctrl+C to exit.")
    print("=" * 60 + "\n")
    
    msg = wintypes.MSG()
    
    while True:
        try:
            result = GetMessageW(byref(msg), None, 0, 0)
            
            if result == 0:  # WM_QUIT
                break
            elif result == -1:  # Error
                raise ctypes.WinError(GetLastError())
            
            TranslateMessage(byref(msg))
            DispatchMessageW(byref(msg))
            
        except KeyboardInterrupt:
            print("\n\n⏹️  Stopping wiretap...")
            break
    
    print(f"\n📊 Session stats:")
    print(f"   Mouse packets: {g_mouse_packets}")
    print(f"   HID packets: {g_hid_packets}")


def main():
    print("\n" + "=" * 60)
    print("🔌 Magic Mouse Wiretap - Raw Input API Sniffer")
    print("=" * 60 + "\n")
    
    try:
        global g_hwnd
        
        # Step 1: Create hidden window
        print("[1/3] Creating hidden message window...")
        g_hwnd = create_hidden_window()
        
        # Step 2: Register for Raw Input
        print("[2/3] Registering Raw Input devices...")
        vendor_registered = register_raw_input(g_hwnd)
        
        if not vendor_registered:
            print("\n⚠️  WARNING: Vendor-specific devices not registered.")
            print("   This may mean the Magic Mouse isn't exposing touch data")
            print("   through the standard Raw Input API.\n")
        
        # Step 3: Run message loop
        print("[3/3] Starting message loop...")
        message_loop()
        
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    finally:
        if g_hwnd:
            DestroyWindow(g_hwnd)
            print("🧹 Window destroyed. Goodbye!")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
