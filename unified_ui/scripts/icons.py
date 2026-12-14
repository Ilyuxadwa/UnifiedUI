import json
import os

import flet as ft

from .utils import asset_dir



ICONS_FILE = asset_dir("icons")



# ---------- Icon map ----------

icon_map: dict[str, str] | None = None


def load_icons() -> dict[str, str]:
    global icon_map
    if icon_map is None:
        if os.path.isfile(ICONS_FILE):
            with open(ICONS_FILE, encoding="utf-8") as file:
                icon_map = json.load(file)
        else:
            icon_map = {}
    return icon_map



# ---------- Lookup ----------

def icon(name: str) -> ft.Icons:
    icon_key = load_icons().get(name)
    if icon_key is None:
        raise KeyError(f"No icon mapped for '{name}' in '{ICONS_FILE}'")
    icon_value = getattr(ft.Icons, icon_key, None)
    if icon_value is None:
        raise AttributeError(f"ft.Icons has no attribute '{icon_key}' (mapped for '{name}')")
    return icon_value


def icon_names() -> list[str]:
    return list(load_icons())
