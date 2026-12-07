import json
import os
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from importlib.resources import files



THEMES_DIR = files("unified_ui.themes")
FONTS_DIR = files("unified_ui.fonts")

BUNDLED_FONTS = {
    "Outfit": "Outfit.ttf",
    "JetBrains Mono": "JetBrainsMono.ttf",
}

DEFAULT_THEME = "Dark"



@dataclass
class ThemeColors:
    background: str              = "#ffffff"
    background_2: str            = ""
    additional_color: str        = "#ffffff"
    button: str                  = "#ffffff"
    button_additional: str       = "#ffffff"
    entry: str                   = "#ffffff"
    ok_button: str               = "#ffffff"
    cancel_button: str           = "#ffffff"
    primary: str                 = "#ffffff"
    secondary: str               = "#ffffff"
    accent: str                  = ""
    shadow: str                  = "#ffffff"
    outline: str                 = "#ffffff"
    error: str                   = "#ffffff"
    warning: str                 = "#ffffff"
    info: str                    = "#ffffff"
    fail: str                    = "#ffffff"
    success: str                 = "#ffffff"

    @classmethod
    def from_dict(cls, data: dict) -> "ThemeColors":
        known = cls.__dataclass_fields__.keys()
        return cls(**{k: v for k, v in data.items() if k in known})



@dataclass
class ThemeFont:
    family: str = "Outfit"
    mono: str = "JetBrains Mono"

    @classmethod
    def from_dict(cls, data: dict) -> "ThemeFont":
        return cls(
            family=data.get("family", "Outfit"),
            mono=data.get("mono", "JetBrains Mono"),
        )



@dataclass
class ThemeOthers:
    outline_width: int = 1
    border_radius: int = 16
    elevation: int = 0
    dark: bool = True

    @classmethod
    def from_dict(cls, data: dict) -> "ThemeOthers":
        return cls(
            outline_width=int(data.get("outline_width", 1)),
            border_radius=int(data.get("border_radius", 16)),
            elevation=int(data.get("elevation", 0)),
            dark=bool(data.get("dark", True)),
        )



@dataclass
class ThemeData:
    name: str = "Unnamed"
    colors: ThemeColors = field(default_factory=ThemeColors)
    font: ThemeFont = field(default_factory=ThemeFont)
    others: ThemeOthers = field(default_factory=ThemeOthers)
    source: Optional[str] = field(default=None, repr=False)

    @classmethod
    def from_dict(cls, data: dict, source: Optional[str] = None) -> "ThemeData":
        return cls(
            name=data.get("name", "Unnamed"),
            colors=ThemeColors.from_dict(data.get("colors", {})),
            font=ThemeFont.from_dict(data.get("font", {})),
            others=ThemeOthers.from_dict(data.get("others", {})),
            source=source,
        )



class Theme:

    def __init__(self, data: ThemeData) -> None:
        self.name: str                    = data.name
        self.background: str              = data.colors.background
        self.background_2: str            = data.colors.background_2 or data.colors.background
        self.additional_color: str        = data.colors.additional_color
        self.button: str                  = data.colors.button
        self.button_additional: str       = data.colors.button_additional
        self.entry: str                   = data.colors.entry
        self.ok_button: str               = data.colors.ok_button
        self.cancel_button: str           = data.colors.cancel_button
        self.primary: str                 = data.colors.primary
        self.secondary: str               = data.colors.secondary
        self.accent: str                  = data.colors.accent or data.colors.ok_button
        self.shadow: str                  = data.colors.shadow
        self.outline: str                 = data.colors.outline
        self.error_color: str             = data.colors.error
        self.warning_color: str           = data.colors.warning
        self.info_color: str              = data.colors.info
        self.fail_color: str              = data.colors.fail
        self.success_color: str           = data.colors.success
        self.font_family: str             = data.font.family
        self.mono_font_family: str        = data.font.mono
        self.outline_width: int           = data.others.outline_width
        self.border_radius: int           = data.others.border_radius
        self.elevation: int               = data.others.elevation
        self.dark: bool                   = data.others.dark

    def __repr__(self) -> str:
        return f"<Theme name={self.name!r}>"



def load_all() -> dict[str, Theme]:
    result: dict[str, Theme] = {}

    theme_files = sorted((p for p in THEMES_DIR.iterdir() if p.name.endswith(".json")), key=lambda p: p.name)
    for path in theme_files:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            theme_data = ThemeData.from_dict(data, source=str(path))
            result[theme_data.name] = Theme(theme_data)
        except Exception as e:
            print(f"[theme] Skipping '{path.name}': {e}")

    return result



def get_theme(name: str = DEFAULT_THEME) -> Theme:
    themes = load_all()

    if not themes:
        raise RuntimeError(f"No valid themes found in '{THEMES_DIR}'.")

    if name in themes:
        return themes[name]

    wanted = str(name).replace(" ", "").lower()
    for theme_name, theme in themes.items():
        if theme_name.replace(" ", "").lower() == wanted:
            return theme

    fallback = themes.get(DEFAULT_THEME, next(iter(themes.values())))
    print(f"[theme] '{name}' not found, falling back to '{fallback.name}'.")
    return fallback


def get_all_themes() -> dict[str, Theme]:
    return load_all()


def available_themes() -> list[str]:
    return list(load_all().keys())


def font_path(file: str) -> str:
    resource = FONTS_DIR.joinpath(file)
    if isinstance(resource, Path):
        return str(resource)

    target = Path(os.getenv("FLET_APP_STORAGE_CACHE") or tempfile.gettempdir()) / "unified_ui_fonts" / file
    data = resource.read_bytes()
    if not target.is_file() or target.read_bytes() != data:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    return str(target)


def bundled_fonts() -> dict[str, str]:
    return {family: font_path(file) for family, file in BUNDLED_FONTS.items()}
