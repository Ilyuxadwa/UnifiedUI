import json
import platform
from importlib.resources import files



# ---------- Config ----------

def load_config(name: str):
    return json.loads(files("unified_ui.config").joinpath(name).read_text(encoding="utf-8"))


asset_dirs = load_config("paths.json")


def asset_dir(name: str) -> str:
    path = asset_dirs.get(name)
    if path is None:
        raise KeyError(f"No asset folder configured for '{name}'")
    return path



# ---------- Screen ----------

def dpi_factor() -> float:
    try:
        import ctypes
        return 96 / ctypes.windll.user32.GetDpiForSystem()
    except Exception:
        return 1.0


def get_screen_resolution() -> tuple[int, int]:
    if platform.system() == "Windows":
        try:
            import ctypes
            user32 = ctypes.windll.user32
            k = dpi_factor()
            return round(user32.GetSystemMetrics(0) * k), round(user32.GetSystemMetrics(1) * k)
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


def get_work_area():
    if platform.system() == "Windows":
        try:
            import ctypes, ctypes.wintypes
            rect = ctypes.wintypes.RECT()
            ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(rect), 0)
            k = dpi_factor()
            return round(rect.left * k), round(rect.top * k), round((rect.right - rect.left) * k), round((rect.bottom - rect.top) * k)
        except Exception:
            pass

    w, h = get_screen_resolution()
    return 0, 0, w, h


def get_visible_window_bounds(title: str):
    if platform.system() != "Windows":
        return None
    try:
        import ctypes, ctypes.wintypes
        user32 = ctypes.windll.user32
        hwnd = user32.FindWindowW(None, title)
        if not hwnd:
            return None

        rect = ctypes.wintypes.RECT()
        ctypes.windll.dwmapi.DwmGetWindowAttribute(hwnd, 9, ctypes.byref(rect), ctypes.sizeof(rect))
        k = 96 / user32.GetDpiForWindow(hwnd)
        return round(rect.left * k), round(rect.top * k), round((rect.right - rect.left) * k), round((rect.bottom - rect.top) * k)
    except Exception:
        return None
