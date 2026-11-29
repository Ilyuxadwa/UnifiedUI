import asyncio
from typing import Any

import flet as ft

from .theme import get_theme, available_themes, Theme
from .logger import Logger
from .settings import Settings, SettingsField
from .settings import Settings
from . import utils
from . import tools



DESKTOP_PLATFORMS = {ft.PagePlatform.WINDOWS, ft.PagePlatform.MACOS, ft.PagePlatform.LINUX}
MOBILE_PLATFORMS  = {ft.PagePlatform.ANDROID, ft.PagePlatform.IOS}

LANDSCAPE = [ft.DeviceOrientation.LANDSCAPE_LEFT, ft.DeviceOrientation.LANDSCAPE_RIGHT]
PORTRAIT  = [ft.DeviceOrientation.PORTRAIT_UP,    ft.DeviceOrientation.PORTRAIT_DOWN]

TOP_BAR_PADDING = 16
TOP_BAR_ICON_SIZE = 36
ICON_BUTTON_PADDING = 8
DIVIDER_HEIGHT = 5
DIVIDER_MARGIN = 20
FOOTER_HEIGHT = 48
BODY_PADDING_X = 16
BODY_PADDING_Y = 12



class App:

    #=====- Main -=====#

    def __init__(self):
        self.page: ft.Page = None
        self.settings: Settings | None = None
        self.body: ft.ListView = self.new_body()
        self.version: str = "0.99"
        self.theme: Theme = get_theme("Light")
        self.orientation: str = "landscape"
        self.title: str = ""
        self.size: str = "full"
        self.fixed_size: bool = False
        self.initialized: bool = False
        self.allow_deleting: bool = False
        self.icon: str | None = None
        self.ui_builder = None
        self.pages: dict = {}
        self.top_bar_controls: list = []
        self.saved_keys: list = []
        self.current_page: str | None = None
        self.on_ready = None
        self.on_ready_async = None


    def run(self, title: str = ""):
        self.title = title
        ft.run(self.build)


    async def build(self, page: ft.Page):
        self.page = page
        self.page.window.disabled = True
        self.page.update()

        if not self.initialized:

            if self.settings is None:
                self.settings = Settings()

            system = self.settings.get_or_create_category("system", "System")
            system.fields.insert(0, SettingsField(
                id="theme",
                label="Theme",
                type="dropdown",
                value=self.theme.name,
                options=available_themes(),
                on_change=lambda val: self.change_theme(val)
            ))

            if not self.fixed_size and self.page.platform in DESKTOP_PLATFORMS:
                system.fields.insert(0, SettingsField(
                    id="size",
                    label="Size",
                    type="dropdown",
                    value=self.size,
                    options=["full", "full window", "1/2", "1/4"],
                    on_change=lambda val: self.set_size(val)
                ))

            self.settings.categories.remove(system)
            self.settings.categories.insert(0, system)

        

        self.page.title = self.title
        self.page.padding = 0

        if self.icon:
            self.page.window.icon = self.icon

        await self.load_settings()

        self.page.bgcolor = self.theme.background
        self.apply_picker_themes() 

        if self.page.platform in MOBILE_PLATFORMS:
            if not self.initialized:
                orientations = LANDSCAPE if self.orientation == "landscape" else PORTRAIT
                await self.page.set_allowed_device_orientations(orientations)

        elif self.page.platform in DESKTOP_PLATFORMS:
            await self.apply_window_size()

        self.initialized = True

        self.app_ui()

        self.page.window.disabled = False
        self.page.update()

        if self.on_ready:
            self.on_ready(self)

        if self.on_ready_async:
            self.page.run_task(self.on_ready_async, self)


    async def apply_window_size(self):
        window = self.page.window
        screen_w, screen_h = utils.get_screen_resolution()
        area_left, area_top, area_w, area_h = utils.get_work_area()

        window.resizable = True
        window.maximizable = True
        window.full_screen = False
        window.maximized = False
        self.page.update()
        await asyncio.sleep(0.15)

        window.title_bar_hidden = self.size in ("full", "full window")
        self.page.update()
        await asyncio.sleep(0.05)

        if self.size == "full":
            window.full_screen = True
            self.page.update()
        elif self.size == "full window":
            self.set_window_bounds(area_w, area_h, area_left, area_top)
            await self.fit_visible_bounds(area_w, area_h, area_left, area_top)
        else:
            divisor = 1.5 if self.size == "1/2" else 2.0
            self.set_window_bounds(int(screen_w / divisor), int(screen_h / divisor))
            await self.fit_visible_bounds(int(screen_w / divisor), int(screen_h / divisor))
            await window.center()

        window.resizable = False
        window.maximizable = False
        self.page.update()
        await self.wait_page_resize()


    async def wait_page_resize(self):
        last = (self.page.width, self.page.height)
        stable = 0
        for _ in range(40):
            await asyncio.sleep(0.05)
            current = (self.page.width, self.page.height)
            stable = stable + 1 if current == last else 0
            if stable >= 6:
                break
            last = current


    def set_window_bounds(self, width: int, height: int, left: int | None = None, top: int | None = None):
        window = self.page.window

        window.width, window.height = width + 1, height + 1
        if left is not None:
            window.left, window.top = left + 1, top + 1
        self.page.update()

        window.width, window.height = width, height
        if left is not None:
            window.left, window.top = left, top
        self.page.update()


    async def fit_visible_bounds(self, width: int, height: int, left: int | None = None, top: int | None = None):
        await asyncio.sleep(0.15)
        visible = utils.get_visible_window_bounds(self.page.title)
        if visible is None:
            return

        window = self.page.window
        v_left, v_top, v_w, v_h = visible
        new_w, new_h = window.width + width - v_w, window.height + height - v_h
        if left is None:
            self.set_window_bounds(new_w, new_h)
        else:
            self.set_window_bounds(new_w, new_h, window.left + left - v_left, window.top + top - v_top)


    def apply_picker_themes(self):
        t = self.theme
        self.page.theme = ft.Theme(
            time_picker_theme=ft.TimePickerTheme(
                bgcolor=t.background,
                dial_bgcolor=t.button_additional,
                dial_hand_color=t.primary,
                dial_text_color=t.primary,
                hour_minute_color=t.entry,
                hour_minute_text_color=t.primary,
                day_period_color=t.entry,
                day_period_text_color=t.secondary,
                entry_mode_icon_color=t.secondary,
                cancel_button_style=ft.ButtonStyle(color=t.secondary),
                confirm_button_style=ft.ButtonStyle(color=t.primary),
            ),
            date_picker_theme=ft.DatePickerTheme(
                bgcolor=t.background,
                header_bgcolor=t.button_additional,
                header_foreground_color=t.primary,
                day_foreground_color=t.primary,
                today_foreground_color=t.primary,
                today_bgcolor={ft.ControlState.DEFAULT: t.entry},
                year_foreground_color=t.primary,
                weekday_text_style=tools.secondary_text_style(self, 16),
                year_text_style=tools.secondary_text_style(self, 22),
                divider_color=t.outline,
                cancel_button_style=tools.cancel_button_style(self, 14),
                confirm_button_style=tools.ok_button_style(self, 14),
            ),
        )


    def new_body(self):
        return ft.ListView(expand=True, spacing=0, padding=ft.Padding(left=BODY_PADDING_X, right=BODY_PADDING_X, top=BODY_PADDING_Y, bottom=BODY_PADDING_Y))


    def top_bar_height(self):
        s = utils.scale(self.size)
        return int((TOP_BAR_PADDING * 2 + TOP_BAR_ICON_SIZE) * s + ICON_BUTTON_PADDING * 2)


    def app_ui(self):
        s = utils.scale(self.size)

        if self.ui_builder:
            self.body = self.new_body()
            self.ui_builder(self)

        right_controls = self.build_top_bar_controls()
        self.top_bar_row = ft.Row(spacing=0, controls=right_controls)

        return self.page.add(ft.Column(
            expand=True,
            spacing=0,
            controls=[
                ft.Container(
                    bgcolor=self.theme.background,
                    height=self.top_bar_height(),
                    padding=TOP_BAR_PADDING * s,
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Text(
                                self.title,
                                color=self.theme.primary,
                                size=int(22 * s),
                                weight=ft.FontWeight.BOLD,
                                font_family=self.theme.font_family,
                            ),
                            self.top_bar_row
                        ]
                    )
                ),
                ft.Container(
                    height=DIVIDER_HEIGHT * s,
                    border_radius=999,
                    bgcolor=self.theme.additional_color,
                    margin=DIVIDER_MARGIN * s
                ),
                self.body,
                ft.Container(
                    height=FOOTER_HEIGHT * s,
                    padding=ft.Padding(left=0, top=0, right=16 * s, bottom=12 * s),
                    alignment=ft.Alignment(1, 1),
                    content=ft.Text(
                        f"v{self.version}",
                        color=self.theme.additional_color,
                        size=int(24 * s),
                        font_family=self.theme.font_family,
                    )
                )
            ]
        ))


    def build_top_bar_controls(self):
        s = utils.scale(self.size)
        right_controls = []

        if self.top_bar_controls:
            for c in self.top_bar_controls:
                button_pages = c[4] if len(c) > 4 else None
                if button_pages is not None and self.current_page not in button_pages:
                    continue

                if callable(c[2]):
                    color = c[2](self.theme)
                elif c[2]:
                    color = c[2]
                else:
                    color = self.theme.secondary

                right_controls.append(ft.IconButton(
                    icon=c[0],
                    icon_color=color,
                    icon_size=int(36 * s),
                    tooltip=c[3],
                    on_click=lambda e: self.open_app_dialog(c[1])
                ))

        right_controls.append(ft.IconButton(
                icon=ft.Icons.SETTINGS,
                icon_color=self.theme.secondary,
                icon_size=int(36 * s),
                tooltip="Settings",
                on_click=lambda e: self.open_settings()
            ))

        if self.size in ("full", "full window") and self.page.platform in DESKTOP_PLATFORMS:
            right_controls.append(
                ft.IconButton(
                    icon=ft.Icons.CLOSE_ROUNDED,
                    icon_color=self.theme.cancel_button,
                    icon_size=int(36 * s),
                    tooltip="Close",
                    on_click=lambda e: self.page.run_task(self.page.window.close)
                )
            )

        return right_controls


    def open_settings(self):
        s = utils.scale(self.size)

        if self.settings is None:
            controls, refs = [], {}
        else:
            controls, refs = self.settings.build_controls(self, self.allow_deleting)

        def close(e):
            self.page.pop_dialog()

        def apply(e):
            if self.settings:
                self.settings.apply(refs)
                self.page.run_task(self.save_settings)
            self.page.pop_dialog()

        dialog = ft.AlertDialog(
            bgcolor=self.theme.background,
            title=ft.Text(
                "Settings",
                color=self.theme.primary,
                weight=ft.FontWeight.BOLD,
                font_family=self.theme.font_family,
                size=int(24 * s)
            ),
            content=ft.Container(
                width=self.page.width - 100 * s,
                height=self.page.height - 100 * s,
                content=ft.Column(
                    tight=True,
                    spacing=int(16 * s),
                    scroll=ft.ScrollMode.AUTO,
                    controls=controls
                )
            ),
            actions=[
                ft.FilledButton(
                    "Close",
                    style=ft.ButtonStyle(bgcolor=self.theme.cancel_button,
                                        color=self.theme.background),
                    on_click=close,
                ),
                ft.FilledButton(
                    "Apply",
                    style=ft.ButtonStyle(bgcolor=self.theme.ok_button,
                                        color=self.theme.background),
                    on_click=apply,
                )
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        self.page.show_dialog(dialog)


    async def save_settings(self):
        if self.settings:
            for f in self.settings.fields:
                await self.save(f.id, f.value)
            self.page.controls.clear()
            self.page.update()
            await self.build(self.page)


    async def load_settings(self):
        if self.settings:
            for f in self.settings.fields:
                val = await self.load(f.id)
                if val is not None:
                    f.value = val
                    if f.on_change:
                        f.on_change(val)



    def open_app_dialog(self, dialog):
        if callable(dialog) and not isinstance(dialog, ft.Control):
            dialog = dialog(self)
        self.page.show_dialog(dialog)    

    def change_theme(self, name: str):
        self.theme = get_theme(name)
        if self.page:
            self.apply_picker_themes()
        return self


    
    async def save(self, key: str, value: Any):
        await ft.SharedPreferences().set(f"{self.title}.{key}", value)

    async def load(self, key: str, default: Any = None) -> Any:
        val = await ft.SharedPreferences().get(f"{self.title}.{key}")
        return val if val is not None else default

    async def delete(self, key: str):
        await ft.SharedPreferences().remove(f"{self.title}.{key}")

    async def delete_all(self):
        if self.allow_deleting:
            for key in self.saved_keys:
                await ft.SharedPreferences().remove(f"{self.title}.{key}")
            await self.page.window.close()



    #=====- Configuration -=====#

    def set_icon(self, path: str):
        self.icon = path
        return self

    def set_orientation(self, orientation: str):
        if orientation not in ("landscape", "portrait"):
            raise ValueError(f"Invalid orientation '{orientation}'. Use 'landscape' or 'portrait'.")
        self.orientation = orientation
        return self

    def set_size(self, size: str):
        if size not in ("full", "full window", "1/2", "1/4"):
            raise ValueError(f"Invalid size '{size}'. Use 'full', 'full window', '1/2' or '1/4'.")
        self.size = size
        return self
    
    def is_fixed_size(self, fixed: bool):
        self.fixed_size = fixed
        return self
    
    def custom_settings(self, settings: "Settings"):
        self.settings = settings
        return self
    
    def set_version(self, version: str):
        self.version = version
        return self
    
    def set_next(self, callback):
        self.on_ready = callback
        return self
    
    def set_async_next(self, callback):
        self.on_ready_async = callback
        return self
    
    def add_saved_keys(self, *keys):
        for key in keys:
            self.saved_keys.append(key)

    def allow_delete_saved(self):
        self.allow_deleting = True



    #=====- UI Building -=====#

    def add_element(self, *controls: ft.Control):
        for control in controls:
            self.body.controls.append(control)
        if self.page:
            self.page.update()
        return self

    def add_top_button(self, icon, dialog_window, tooltip, icon_color=None, pages=None):
        if isinstance(pages, str):
            pages = [pages]
        self.top_bar_controls.append([icon, dialog_window, icon_color, tooltip, pages])

    def add_devider(self):
        s = utils.scale(self.size)
        self.body.controls.append(ft.Container(
                            height=3 * s,
                            border_radius=999,
                            bgcolor=self.theme.additional_color,
                            margin=50 * s))

    def update(self):
        self.body.controls.clear()
        if self.ui_builder:
            self.ui_builder(self)
        if self.page and hasattr(self, "top_bar_row"):
            self.top_bar_row.controls = self.build_top_bar_controls()
        if self.page:
            self.page.update()
            self.page.run_task(self.body.scroll_to, 0, None, None, 1)
        return self

    def add_page(self, name: str, builder):
        self.pages[name] = builder
        if self.current_page is None:
            self.current_page = name
            self.ui_builder = builder
        return self

    def navigate(self, name: str):
        if name not in self.pages:
            raise ValueError(f"Page '{name}' not found. Register it with add_page() first.")
        self.current_page = name
        self.ui_builder = self.pages[name]
        self.update()
        return self

    def alignment(self, align_type, *controls, **kwargs):
        match align_type:
            case "cstart": return tools.column_align_start(self, *controls, **kwargs)
            case "ccenter": return tools.column_align_center(self, *controls, **kwargs)
            case "cend": return tools.column_align_end(self, *controls, **kwargs)
            case "cspace_between": return tools.column_align_space_between(self, *controls, **kwargs)
            case "cspace_around": return tools.column_align_space_around(self, *controls, **kwargs)
            case "cspace_evenly": return tools.column_align_space_evenly(self, *controls, **kwargs)
            case "rstart": return tools.row_align_start(self, *controls, **kwargs)
            case "rcenter": return tools.row_align_center(self, *controls, **kwargs)
            case "rend": return tools.row_align_end(self, *controls, **kwargs)
            case "rspace_between": return tools.row_align_space_between(self, *controls, **kwargs)
            case "rspace_around": return tools.row_align_space_around(self, *controls, **kwargs)
            case "rspace_evenly": return tools.row_align_space_evenly(self, *controls, **kwargs)

    def set_ui(self, builder):
        self.ui_builder = builder
        return self
    
    def get_work_area(self) -> tuple[int, int]:
        s = utils.scale(self.size)
        if self.page and self.page.width:
            chrome_h = self.top_bar_height() + (DIVIDER_HEIGHT + DIVIDER_MARGIN * 2 + FOOTER_HEIGHT) * s
            return self.page.width - BODY_PADDING_X * 2, self.page.height - chrome_h - BODY_PADDING_Y * 2
        else:
            return utils.get_screen_resolution()
        
    def open_dialog(self, dialog):
        self.page.show_dialog(dialog)


    def show_logs(self, logger: Logger):
        s = utils.scale(self.size)

        raw_logs = logger.get()
        logs = []
        if raw_logs:
            for log in raw_logs:
                if log["type"] == "INFO":
                    c = self.theme.info_color
                elif log["type"] == "WARNING":
                    c = self.theme.warning_color
                elif log["type"] == "ERROR":
                    c = self.theme.error_color
                elif log["type"] == "FAIL":
                    c = self.theme.fail_color
                elif log["type"] == "SUCCESS":
                    c = self.theme.success_color

                logs.append(ft.Text(log["log"], color = c))

        logs_window = ft.AlertDialog(
                    bgcolor=self.theme.background,
                    title=ft.Text(
                        "Logs",
                        color=self.theme.primary,
                        weight=ft.FontWeight.BOLD,
                        font_family=self.theme.font_family,
                        size=int(24 * s)
                    ),
                    content = ft.Container(
                        bgcolor=self.theme.additional_color,
                        width=self.page.width - 300 * s,
                        height=self.page.height - 100 * s,
                        border_radius=self.theme.border_radius,
                        padding = 16*s,
                        content=ft.Column(
                            tight=True,
                            spacing=int(16 * s),
                            scroll=ft.ScrollMode.AUTO,
                            controls=logs
                    )),
                    actions=[
                        ft.FilledButton(
                            "Copy",
                            style=ft.ButtonStyle(
                            bgcolor=self.theme.button,
                            color=self.theme.background),
                            on_click=lambda: logger.copy(),
                        ),
                        ft.FilledButton(
                            "Close",
                            style=ft.ButtonStyle(
                            bgcolor=self.theme.cancel_button,
                            color=self.theme.background),
                            on_click=lambda: self.page.pop_dialog(),
                        )])
        self.open_dialog(logs_window)