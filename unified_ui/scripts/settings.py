from dataclasses import dataclass, field
from typing import Any, Callable, Literal
import os
import flet as ft

from . import tools
from . import utils



@dataclass
class SettingsField:
    id: str
    label: str
    type: Literal["dropdown", "toggle", "text", "slider", "directory"]
    value: Any
    options: list[str] = field(default_factory=list)
    on_change: Callable[[Any], None] = None
    min_value: float = 0.0
    max_value: float = 1.0
    divisions: int | None = None
    option_labels: dict[str, str] = field(default_factory=dict)    # option -> text shown in the dropdown
    default: Any = None     # the value given in code, restored when all stored information is deleted

    def __post_init__(self):
        self.default = self.value

    def reset(self):
        self.value = self.default
        if self.on_change:
            self.on_change(self.default)



@dataclass
class SettingsCategory:
    id: str
    label: str
    fields: list[SettingsField] = field(default_factory=list)

    def add_dropdown(self, id, label, value, options, on_change=None, labels=None):
        # labels maps an option to the text shown for it, e.g. {"1/2": "50%"}
        self.fields.append(SettingsField(id, label, "dropdown", value, options, on_change, option_labels=labels or {}))
        return self

    def add_toggle(self, id, label, value, on_change=None):
        self.fields.append(SettingsField(id, label, "toggle", value, on_change=on_change))
        return self

    def add_text(self, id, label, value="", on_change=None):
        self.fields.append(SettingsField(id, label, "text", value, on_change=on_change))
        return self

    def add_slider(self, id, label, value=0.0, min_value=0.0, max_value=1.0, divisions=None, on_change=None):
        f = SettingsField(id, label, "slider", value, on_change=on_change,
                          min_value=min_value, max_value=max_value, divisions=divisions)
        self.fields.append(f)
        return self

    def add_directory(self, id, label, value="", on_change=None):
        self.fields.append(SettingsField(id, label, "directory", value, on_change=on_change))
        return self



# ---------- Shared builders ----------

def category_header(app, text):
    return ft.Container(
        padding=ft.Padding.only(top=tools.adapt_px(app, 12), bottom=tools.adapt_px(app, 2)),
        content=tools.secondary_text(app, text.upper(), 13, bold=True, style=ft.TextStyle(letter_spacing=2)))


def field_row(app, content):
    return ft.Container(
        bgcolor=app.theme.entry,
        border=tools.surface_border(app),
        border_radius=tools.radius(app),
        padding=ft.Padding.symmetric(horizontal=tools.adapt_px(app, 22), vertical=tools.adapt_px(app, 14)),
        content=content)



class Settings:

    def __init__(self):
        self.categories: list[SettingsCategory] = []

    def add_category(self, id: str, label: str) -> SettingsCategory:
        cat = SettingsCategory(id=id, label=label)
        self.categories.append(cat)
        return cat

    def get_or_create_category(self, id: str, label: str) -> SettingsCategory:
        for cat in self.categories:
            if cat.id == id:
                return cat
        return self.add_category(id, label)


    def add_dropdown(self, category_id: str, id: str, label: str,
                     value: str, options: list[str],
                     on_change: Callable[[str], None] = None, labels: dict[str, str] | None = None):
        self.category(category_id).add_dropdown(id, label, value, options, on_change, labels)
        return self

    def add_toggle(self, category_id: str, id: str, label: str,
                   value: bool, on_change: Callable[[bool], None] = None):
        self.category(category_id).add_toggle(id, label, value, on_change)
        return self

    def add_text(self, category_id: str, id: str, label: str,
                 value: str = "", on_change: Callable[[str], None] = None):
        self.category(category_id).add_text(id, label, value, on_change)
        return self

    def add_slider(self, category_id: str, id: str, label: str,
                   value: float = 0.0, min_value: float = 0.0, max_value: float = 1.0,
                   divisions: int | None = None, on_change: Callable[[float], None] = None):
        self.category(category_id).add_slider(id, label, value, min_value, max_value, divisions, on_change)
        return self

    def add_directory(self, category_id: str, id: str, label: str,
                      value: str = "", on_change: Callable[[str], None] = None):
        self.category(category_id).add_directory(id, label, value, on_change)
        return self

    def category(self, category_id: str) -> SettingsCategory:
        for cat in self.categories:
            if cat.id == category_id:
                return cat
        raise KeyError(f"No category with id '{category_id}'")


    @property
    def fields(self) -> list[SettingsField]:
        """Flat view of every field across all categories."""
        return [f for cat in self.categories for f in cat.fields]

    def get(self, id: str) -> Any:
        for f in self.fields:
            if f.id == id:
                return f.value
        raise KeyError(f"No setting with id '{id}'")


    def build_controls(self, app, delete_all) -> tuple[list[ft.Control], dict]:
        controls = []
        refs = {}

        for cat in self.categories:
            if not cat.fields:
                continue

            controls.append(category_header(app, cat.label))
            for f in cat.fields:
                ctrl = self.build_category(f, app, refs)
                if ctrl is not None:
                    controls.append(ctrl)

        if delete_all:
            controls.append(category_header(app, "Danger zone"))
            controls.append(ft.OutlinedButton(
                content=tools.label(app, "Delete ALL stored information", app.theme.cancel_button, 14, False, weight=ft.FontWeight.W_600),
                icon=ft.Icon(ft.Icons.DELETE_FOREVER_ROUNDED, color=app.theme.cancel_button),
                style=ft.ButtonStyle(
                    shape=ft.StadiumBorder(),
                    bgcolor=tools.alpha(app.theme.cancel_button, 0.08),
                    side=ft.BorderSide(app.theme.outline_width + 1, app.theme.cancel_button)),
                on_click=lambda: app.page.run_task(app.delete_all)))

        return controls, refs


    def build_category(self, f: SettingsField, app, refs: dict):
        s = app.get_scale()
        if f.type == "dropdown":
            options = [tools.doption(app, f.option_labels.get(o, o), key=o, font_size=18) for o in f.options]
            ctrl = tools.dropdown(app, options,
                label=f.label,
                value=f.value,
                font_size=18
            )

        elif f.type == "toggle":
            switch = tools.switch(app, value=f.value, font_size=18)
            refs[f.id] = (f, switch)
            return field_row(app, ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[tools.primary_text(app, f.label, 18), switch]))

        elif f.type == "text":
            ctrl = tools.entry(app, f.label,
                    font_size=18,
                    value=str(f.value) if f.value is not None else "")

        elif f.type == "slider":
            slider = tools.slider(app,
                value=float(f.value),
                min=f.min_value,
                max=f.max_value,
                divisions=f.divisions)
            refs[f.id] = (f, slider)
            return field_row(app, ft.Column(spacing=0, controls=[tools.primary_text(app, f.label, 18), slider]))

        elif f.type == "directory":
            entry = tools.entry(app, f.label,
                font_size=18,
                value=str(f.value) if f.value is not None else "",
                hint_text="Enter folder path...")
            entry.expand = True

            async def pick_directory():
                start = os.path.normpath(entry.value) if entry.value else None
                path = await ft.FilePicker().get_directory_path(
                    dialog_title=f.label,
                    initial_directory=start if start and os.path.isdir(start) else None)
                if path:
                    entry.value = path
                    entry.update()

            refs[f.id] = (f, entry)
            return ft.Row(
                spacing=int(12 * s),
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    entry,
                    tools.icon_button(app, ft.Icons.FOLDER_OPEN_ROUNDED, "additional", w=None, h=None,
                                      disabled=app.page.web, on_click=lambda: app.page.run_task(pick_directory))])

        else:
            return None

        refs[f.id] = (f, ctrl)
        return ctrl


    def apply(self, refs: dict):
        for id, (f, ctrl) in refs.items():
            new_val = ctrl.value
            if new_val != f.value:
                f.value = new_val
                if f.on_change:
                    f.on_change(new_val)