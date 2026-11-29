import platform



def get_screen_resolution() -> tuple[int, int]:
    if platform.system() == "Windows":
        try:
            import ctypes
            user32 = ctypes.windll.user32
            return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)  # SM_CXSCREEN, SM_CYSCREEN
        except Exception:
            pass

    try:
        import tkinter
        root = tkinter.Tk()
        root.withdraw()
        w, h = root.winfo_screenwidth(), root.winfo_screenheight()
        root.destroy()
        return w, h
    except Exception:
        pass

    return 1920, 1080


def get_work_area() -> tuple[int, int, int, int]:
    if platform.system() == "Windows":
        try:
            import ctypes, ctypes.wintypes
            rect = ctypes.wintypes.RECT()
            ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(rect), 0)  # SPI_GETWORKAREA = 48
            return rect.left, rect.top, rect.right - rect.left, rect.bottom - rect.top
        except Exception:
            pass

    w, h = get_screen_resolution()
    return 0, 0, w, h


def get_visible_window_bounds(title: str) -> tuple[int, int, int, int] | None:
    if platform.system() != "Windows":
        return None
    try:
        import ctypes, ctypes.wintypes
        user32 = ctypes.windll.user32
        hwnd = user32.FindWindowW(None, title)
        if not hwnd:
            return None

        rect = ctypes.wintypes.RECT()
        ctypes.windll.dwmapi.DwmGetWindowAttribute(hwnd, 9, ctypes.byref(rect), ctypes.sizeof(rect))  # DWMWA_EXTENDED_FRAME_BOUNDS = 9
        k = 96 / user32.GetDpiForWindow(hwnd)
        return round(rect.left * k), round(rect.top * k), round((rect.right - rect.left) * k), round((rect.bottom - rect.top) * k)
    except Exception:
        return None


def scale(size: str):
    return {"full": 1.0, "full window": 1.0, "1/2": 0.75, "1/4": 0.5}[size]
