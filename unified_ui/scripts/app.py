import asyncio
import os
from typing import Any

import flet as ft

from .theme import get_theme, available_themes, bundled_fonts, Theme
from .logger import Logger
from .settings import Settings, SettingsField
from .ui_sounds import UISounds
from . import audio
from . import utils
from . import tools



DESKTOP_PLATFORMS = {ft.PagePlatform.WINDOWS, ft.PagePlatform.MACOS, ft.PagePlatform.LINUX}
MOBILE_PLATFORMS  = {ft.PagePlatform.ANDROID, ft.PagePlatform.IOS}

LANDSCAPE = [ft.DeviceOrientation.LANDSCAPE_LEFT, ft.DeviceOrientation.LANDSCAPE_RIGHT]
PORTRAIT  = [ft.DeviceOrientation.PORTRAIT_UP,    ft.DeviceOrientation.PORTRAIT_DOWN]

TOP_BAR_PADDING = 20
TOP_BAR_ICON_SIZE = 56
TOP_BAR_TITLE_SIZE = 36
DIVIDER_HEIGHT = 1
DIVIDER_MARGIN = 12
FOOTER_HEIGHT = 40
FOOTER_FONT_SIZE = 16
BODY_PADDING_X = 16
BODY_PADDING_Y = 12
MIN_FONT_SCALE = 0.75
MOBILE_REFERENCE_SIDE = 1080
COMPACT_WIDTH = 600
MIN_TOUCH_SIZE = 44
TITLE_CHAR_WIDTH = 0.62
MIN_TITLE_SIZE = 14

SIZE_LABELS = {
    "full": "100% Full Screen",
    "full window": "100% Windowed",
    "50%": "50%",
    "25%": "25%",
    "phone portrait": "Phone Portrait",
    "phone landscape": "Phone Landscape",
    "tablet portrait": "Tablet Portrait",
    "tablet landscape": "Tablet Landscape",
    "square": "Square",
}

SIZE_SHAPES = {
    "phone portrait": (9, 19.5),
    "phone landscape": (19.5, 9),
    "tablet portrait": (3, 4),
    "tablet landscape": (4, 3),
    "square": (1, 1),
}
SHAPE_FILL = 0.85

SIZE_ALIASES = {"1/2": "50%", "1/4": "25%"}

LOADING_TITLE = "Getting things ready"
LOADING_TEXT = "Just a moment..."

LOG_STYLES = {
    "INFO": ("info_color", ft.Icons.INFO_OUTLINE_ROUNDED),
    "WARNING": ("warning_color", ft.Icons.WARNING_AMBER_ROUNDED),
    "ERROR": ("error_color", ft.Icons.ERROR_OUTLINE_ROUNDED),
    "FAIL": ("fail_color", ft.Icons.CANCEL_OUTLINED),
    "SUCCESS": ("success_color", ft.Icons.CHECK_CIRCLE_OUTLINE_ROUNDED),
}



def matching_option(value, options):
    wanted = str(value).replace(" ", "").lower()
    for option in options:
        if str(option).replace(" ", "").lower() == wanted:
            return option
    return None



class App:

    #=====- Main -=====#

    def __init__(self):
        self.page: ft.Page = None
        self.settings: Settings | None = None
        self.body: ft.ListView = self.new_body()
        self.version: str = "0.99"
        self.theme: Theme = get_theme()
        self.orientation: str = "landscape"
        self.title: str = ""
        self.size: str = "full"
        self.screen_width: int | None = None
        self.screen_height: int | None = None
        self.fixed_size: bool = False
        self.initialized: bool = False
        self.allow_deleting: bool = False
        self.icon: str | None = None
        self.logo: bytes | None = None
        self.ui_builder = None
        self.pages: dict = {}
        self.top_bar_controls: list = []
        self.saved_keys: list = []
        self.current_page: str | None = None
        self.on_ready = None
        self.on_ready_async = None
        self.ui_sounds = UISounds()
        self.loading: bool = False
        self.loading_title: str = LOADING_TITLE
        self.loading_text: str = LOADING_TEXT
        self.next_page: str | None = None


    def run(self, title: str = ""):
        self.title = title
        ft.run(self.build)


    async def build(self, page: ft.Page):
        self.page = page
        self.ui_sounds.attach(page)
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
            system.fields.insert(1, SettingsField(
                id="volume",
                label="Volume",
                type="slider",
                value=audio.get_master_volume(),
                divisions=20,
                on_change=lambda val: self.set_volume(val)
            ))
            system.fields.insert(2, SettingsField(
                id="ui_sounds",
                label="UI sounds",
                type="toggle",
                value=self.ui_sounds.enabled,
                on_change=lambda val: self.set_ui_sounds(val)
            ))

            if not self.fixed_size and self.page.platform in DESKTOP_PLATFORMS:
                system.fields.insert(0, SettingsField(
                    id="size",
                    label="Size",
                    type="dropdown",
                    value=self.size,
                    options=list(SIZE_LABELS),
                    option_labels=SIZE_LABELS,
                    on_change=lambda val: self.set_size(val)
                ))

            self.settings.categories.remove(system)
            self.settings.categories.insert(0, system)

        

        self.page.title = self.title
        self.page.padding = 0
        self.page.fonts = self.font_sources()

        if self.icon:
            self.page.window.icon = self.icon

        await self.load_settings()

        self.page.bgcolor = self.theme.background

        if self.page.platform in MOBILE_PLATFORMS:
            if not self.initialized:
                orientations = LANDSCAPE if self.orientation == "landscape" else PORTRAIT
                await self.page.set_allowed_device_orientations(orientations)

        elif self.page.platform in DESKTOP_PLATFORMS and not self.page.web:
            await self.apply_window_size()

        self.initialized = True

        self.apply_flet_theme()

        app_builder = self.ui_builder
        self.loading = True
        self.next_page = None
        self.ui_builder = self.loading_ui
        self.app_ui()

        self.page.window.disabled = False
        self.page.update()

        self.page.run_task(self.start_up, app_builder)


    async def start_up(self, app_builder):
        try:
            if self.on_ready:
                self.on_ready(self)
            if self.on_ready_async:
                await self.on_ready_async(self)
            await audio.wait_until_ready()
        finally:
            self.loading = False
            if self.next_page is not None:
                self.navigate(self.next_page)
            elif self.current_page is not None:
                self.navigate(self.current_page)
            else:
                self.ui_builder = app_builder
                self.update()


    def loading_ui(self, app):
        self.add_element(self.alignment("ccenter",
                             tools.progress_ring(self, 6),
                             tools.heading(self, self.loading_title, 48, text_align=ft.TextAlign.CENTER),
                             tools.secondary_text(self, self.loading_text, 20, text_align=ft.TextAlign.CENTER),
                             w=100, h=85, spacing=tools.adapt_height(self, 3)))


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
        elif self.size in SIZE_SHAPES:
            ratio_w, ratio_h = SIZE_SHAPES[self.size]
            long_side = min(area_w, area_h) * SHAPE_FILL
            unit = long_side / max(ratio_w, ratio_h)
            width, height = int(ratio_w * unit), int(ratio_h * unit)
            self.set_window_bounds(width, height)
            await self.fit_visible_bounds(width, height)
            await window.center()
        else:
            divisor = 1.5 if self.size == "50%" else 2.0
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


    def font_sources(self):
        fonts = bundled_fonts()
        if self.page.web:
            return {family: "fonts/" + os.path.basename(path) for family, path in fonts.items()}
        return fonts


    def apply_flet_theme(self):
        t = self.theme
        a = tools.alpha
        s = self.get_scale()
        button_style = ft.ButtonStyle(
            shape=ft.StadiumBorder(),
            elevation=0,
            padding=ft.Padding.symmetric(horizontal=22 * s, vertical=12 * s),
            overlay_color=a(t.primary, 0.08),
            text_style=ft.TextStyle(font_family=t.font_family, weight=ft.FontWeight.W_600),
            animation_duration=150,
        )

        theme = ft.Theme(
            font_family=t.font_family,
            color_scheme=ft.ColorScheme(
                primary=t.accent, on_primary=t.background, secondary=t.accent, on_secondary=t.background,
                surface=t.additional_color, on_surface=t.primary, on_surface_variant=t.secondary,
                surface_container=t.additional_color, surface_container_high=t.additional_color,
                surface_container_highest=t.entry, outline=t.outline, outline_variant=t.outline,
                error=t.cancel_button, on_error=t.background, shadow="#000000",
            ),
            button_theme=ft.ButtonTheme(style=button_style),
            filled_button_theme=ft.FilledButtonTheme(style=button_style),
            icon_button_theme=ft.IconButtonTheme(style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=tools.radius(self, 0.9)), overlay_color=a(t.primary, 0.08))),
            dialog_theme=ft.DialogTheme(
                bgcolor=t.additional_color,
                elevation=0,
                shape=ft.RoundedRectangleBorder(radius=tools.radius(self, 1.5)),
                barrier_color=a("#000000", 0.55),
                title_text_style=ft.TextStyle(color=t.primary, font_family=t.font_family, weight=ft.FontWeight.W_800),
                content_text_style=ft.TextStyle(color=t.secondary, font_family=t.font_family),
            ),
            divider_theme=ft.DividerTheme(color=t.outline, thickness=1, space=1),
            scrollbar_theme=ft.ScrollbarTheme(thickness=6, radius=6, thumb_color=a(t.secondary, 0.35), cross_axis_margin=2),
            tooltip_theme=ft.TooltipTheme(
                decoration=ft.BoxDecoration(bgcolor=t.button, border_radius=8),
                text_style=ft.TextStyle(color=t.primary, font_family=t.font_family, size=tools.adapt_font(self, 14)),
            ),
            progress_indicator_theme=ft.ProgressIndicatorTheme(color=t.accent, linear_track_color=a(t.primary, 0.1), circular_track_color=a(t.primary, 0.1)),
            slider_theme=ft.SliderTheme(
                active_track_color=t.accent, inactive_track_color=a(t.primary, 0.12), thumb_color=t.accent,
                track_height=max(8 * s, 3), thumb_size=ft.Size(max(22 * s, 10), max(22 * s, 10)), track_gap=0,
                overlay_color=a(t.accent, 0.12)),
            visual_density=ft.VisualDensity.COMPACT,
            material_tap_target_size=ft.MaterialTapTargetSize.SHRINK_WRAP,
            popup_menu_theme=ft.PopupMenuTheme(color=t.additional_color, shape=ft.RoundedRectangleBorder(radius=tools.radius(self))),
            canvas_color=t.additional_color,
            hover_color=a(t.primary, 0.06),
            splash_color=a(t.primary, 0.08),
            time_picker_theme=ft.TimePickerTheme(
                bgcolor=t.additional_color,
                dial_bgcolor=t.entry,
                dial_hand_color=t.accent,
                dial_text_color=t.primary,
                hour_minute_color=t.entry,
                hour_minute_text_color=t.primary,
                day_period_color=t.entry,
                day_period_text_color=t.secondary,
                entry_mode_icon_color=t.secondary,
                cancel_button_style=ft.ButtonStyle(color=t.secondary),
                confirm_button_style=ft.ButtonStyle(color=t.accent),
            ),
            date_picker_theme=ft.DatePickerTheme(
                bgcolor=t.additional_color,
                header_bgcolor=t.entry,
                header_foreground_color=t.primary,
                day_foreground_color=t.primary,
                today_foreground_color=t.accent,
                today_bgcolor={ft.ControlState.DEFAULT: a(t.accent, 0.15)},
                year_foreground_color=t.primary,
                weekday_text_style=tools.text_style(self, 16, t.secondary),
                year_text_style=tools.text_style(self, 22, t.secondary),
                divider_color=t.outline,
                cancel_button_style=ft.ButtonStyle(bgcolor=t.cancel_button, color=t.background, text_style=tools.text_style(self, 14, t.background)),
                confirm_button_style=ft.ButtonStyle(bgcolor=t.ok_button, color=t.background, text_style=tools.text_style(self, 14, t.background)),
            ),
        )

        self.page.theme = theme
        self.page.dark_theme = theme
        self.page.theme_mode = ft.ThemeMode.DARK if t.dark else ft.ThemeMode.LIGHT


    def new_body(self):
        return ft.ListView(expand=True, spacing=0, padding=ft.Padding(left=BODY_PADDING_X, right=BODY_PADDING_X, top=BODY_PADDING_Y, bottom=BODY_PADDING_Y))


    def top_bar_height(self):
        s = self.get_scale()
        content = max(self.top_bar_button_size(), tools.adapt_font(self, TOP_BAR_TITLE_SIZE) * 1.3)
        return int(TOP_BAR_PADDING * 2 * s + content)


    def footer_height(self):
        s = self.get_scale()
        return max(FOOTER_HEIGHT * s, tools.adapt_font(self, FOOTER_FONT_SIZE) * 1.4 + 10 * s)


    def top_bar_button_size(self):
        side = TOP_BAR_ICON_SIZE * self.get_scale()
        if self.is_mobile():
            side = max(side, MIN_TOUCH_SIZE)
        return int(side)


    def top_bar_title_size(self):
        size = tools.adapt_font(self, TOP_BAR_TITLE_SIZE)
        if self.page and self.page.width and self.title:
            s = self.get_scale()
            side = self.top_bar_button_size()
            buttons = len(self.top_bar_controls) + 2
            space = self.page.width - self.safe_insets()[0] - TOP_BAR_PADDING * 3 * s - buttons * (side + 10 * s)
            if self.logo:
                space -= side + 14 * s
            size = min(size, space / (len(self.title) * TITLE_CHAR_WIDTH))
        return max(size, MIN_TITLE_SIZE)


    def safe_insets(self):
        padding = getattr(getattr(self.page, "media", None), "padding", None)
        if padding is None or not self.is_mobile():
            return 0, 0
        return (padding.left or 0) + (padding.right or 0), (padding.top or 0) + (padding.bottom or 0)


    def app_ui(self):
        s = self.get_scale()
        t = self.theme

        if self.ui_builder:
            self.body = self.new_body()
            self.ui_builder(self)

        right_controls = self.build_top_bar_controls()
        self.top_bar_row = ft.Row(spacing=int(10 * s), controls=right_controls)

        title = [ft.Text(
            self.title,
            color=t.primary,
            size=self.top_bar_title_size(),
            weight=ft.FontWeight.W_800,
            font_family=t.font_family,
            max_lines=1,
            no_wrap=True,
            overflow=ft.TextOverflow.ELLIPSIS,
            expand=True,
        )]
        if self.logo:
            logo_size = self.top_bar_button_size()
            title.insert(0, ft.Image(src=self.logo, width=logo_size, height=logo_size, border_radius=logo_size * 0.28))

        chrome = ft.Column(
            expand=True,
            spacing=0,
            controls=[
                ft.Container(
                    height=self.top_bar_height(),
                    padding=ft.Padding.symmetric(horizontal=TOP_BAR_PADDING * 1.5 * s, vertical=TOP_BAR_PADDING * s),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Row(title, spacing=int(14 * s), vertical_alignment=ft.CrossAxisAlignment.CENTER, expand=True),
                            self.top_bar_row
                        ]
                    )
                ),
                ft.Container(
                    height=DIVIDER_HEIGHT,
                    bgcolor=t.outline,
                    margin=ft.Margin.only(bottom=DIVIDER_MARGIN * s),
                ),
                self.body,
                ft.Container(
                    height=self.footer_height(),
                    padding=ft.Padding.only(right=20 * s, bottom=10 * s),
                    alignment=ft.Alignment(1, 1),
                    content=ft.Text(
                        f"v{self.version}",
                        color=tools.alpha(t.secondary, 0.6),
                        size=tools.adapt_font(self, FOOTER_FONT_SIZE),
                        weight=ft.FontWeight.W_600,
                        font_family=t.mono_font_family,
                    )
                )
            ]
        )

        return self.page.add(ft.Container(
            expand=True,
            gradient=ft.LinearGradient(begin=ft.Alignment(-1, -1), end=ft.Alignment(1, 1), colors=[t.background_2, t.background, t.background]),
            content=ft.Container(
                expand=True,
                gradient=ft.RadialGradient(center=ft.Alignment(1, -1), radius=1.2, colors=[tools.alpha(t.accent, 0.1), tools.alpha(t.accent, 0)]),
                content=ft.SafeArea(content=chrome, expand=True),
            ),
        ))


    def top_button(self, icon, color, tooltip, on_click, sound="open"):
        side = self.top_bar_button_size()
        return ft.IconButton(
            icon=icon,
            icon_color=color,
            icon_size=side * 0.55,
            padding=0, 
            width=side,
            height=side,
            bgcolor=tools.alpha(self.theme.primary, 0.05),
            tooltip=tooltip,
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=side * 0.3), padding=0, alignment=ft.Alignment(0, 0),
                                 side=ft.BorderSide(self.theme.outline_width, self.theme.outline)),
            on_click=tools.with_sound(self, sound, on_click),
        )


    def build_top_bar_controls(self):
        right_controls = []

        if self.top_bar_controls and not self.loading:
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

                right_controls.append(self.top_button(c[0], color, c[3], lambda e, d=c[1]: self.open_app_dialog(d)))

        if not self.loading:
            right_controls.append(self.top_button(ft.Icons.SETTINGS_ROUNDED, self.theme.secondary, "Settings", lambda e: self.open_settings()))

        if self.size in ("full", "full window") and self.page.platform in DESKTOP_PLATFORMS and not self.page.web:
            right_controls.append(self.top_button(ft.Icons.CLOSE_ROUNDED, self.theme.cancel_button, "Close",
                                                  lambda e: self.page.run_task(self.page.window.close), sound="cancel"))

        return right_controls


    def open_settings(self):
        if self.settings is None:
            controls, refs = [], {}
        else:
            controls, refs = self.settings.build_controls(self, self.allow_deleting)

        def apply(e):
            if self.settings:
                self.settings.apply(refs)
                self.page.run_task(self.save_settings)
            self.page.pop_dialog()

        dialog = tools.dialog(self,
            title="Settings",
            content=ft.Column(tight=True, spacing=int(18 * self.get_scale()), scroll=ft.ScrollMode.AUTO, controls=controls,
                              horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            actions=[
                tools.cancel_button(self, "Close", on_click=lambda e: self.page.pop_dialog()),
                tools.ok_button(self, "Apply", icon=ft.Icons.CHECK_ROUNDED, on_click=apply),
            ],
            w=60, h=80)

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
                if f.id == "size":
                    val = SIZE_ALIASES.get(val, val)
                if val is not None and f.type == "dropdown":
                    val = matching_option(val, f.options)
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
            self.apply_flet_theme()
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
            keys = list(self.saved_keys)
            if self.settings:
                keys += [f.id for f in self.settings.fields]
            for key in keys:
                await ft.SharedPreferences().remove(f"{self.title}.{key}")
            if self.settings:
                for f in self.settings.fields:
                    f.reset()
            if self.page.web:
                self.page.pop_dialog()
                self.page.controls.clear()
                await self.build(self.page)
            else:
                await self.page.window.close()



    #=====- Configuration -=====#

    def set_icon(self, path: str):
        self.icon = path
        return self

    def set_theme(self, name: str):
        self.theme = get_theme(name)
        return self

    def set_logo(self, path: str):
        with open(path, "rb") as file:
            self.logo = file.read()
        return self

    def set_orientation(self, orientation: str):
        if orientation not in ("landscape", "portrait"):
            raise ValueError(f"Invalid orientation '{orientation}'. Use 'landscape' or 'portrait'.")
        self.orientation = orientation
        return self

    def set_size(self, size: str):
        size = SIZE_ALIASES.get(size, size)
        if size not in SIZE_LABELS:
            raise ValueError(f"Invalid size '{size}'. Use one of: {', '.join(repr(s) for s in SIZE_LABELS)}.")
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
        return self

    def allow_delete_saved(self):
        self.allow_deleting = True
        return self

    def set_ui_sounds(self, enabled: bool):
        self.ui_sounds.enabled = bool(enabled)
        return self

    def set_volume(self, value: float):
        audio.set_master_volume(value)
        return self

    def set_loading_text(self, title: str, text: str | None = None):
        self.loading_title = title
        if text is not None:
            self.loading_text = text
        return self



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
        s = self.get_scale()
        self.body.controls.append(tools.divider(self, margin=ft.Margin.symmetric(horizontal=50 * s, vertical=30 * s)))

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
        if self.loading:
            self.next_page = name
            return self
        self.current_page = name
        self.ui_builder = self.pages[name]
        self.update()
        return self

    def alignment(self, align_type, *controls, **kwargs):
        kind, align = align_type[0], align_type[1:]
        if kind not in ("r", "c") or align not in tools.ALIGNMENTS:
            raise ValueError(f"Invalid alignment '{align_type}'. Use 'r' or 'c' followed by one of: {', '.join(tools.ALIGNMENTS)}.")
        if kind == "r":
            return tools.row(self, *controls, align=align, **kwargs)
        return tools.column(self, *controls, align=align, **kwargs)

    def set_ui(self, builder):
        self.ui_builder = builder
        return self
    
    def get_scale(self):
        if not (self.page and self.page.width and self.page.height):
            return 1.0
        if self.page.platform in DESKTOP_PLATFORMS:
            if self.screen_width is None:
                self.screen_width, self.screen_height = utils.get_screen_resolution()
            if self.size in SIZE_SHAPES and not self.page.web:
                return min(self.page.width, self.page.height) / min(self.screen_width, self.screen_height)
            return self.page.width / self.screen_width
        if self.is_mobile():
            return min(self.page.width, self.page.height) / MOBILE_REFERENCE_SIDE
        return 1.0

    def get_font_scale(self):
        return max(self.get_scale(), MIN_FONT_SCALE)

    def is_mobile(self):
        return bool(self.page) and self.page.platform in MOBILE_PLATFORMS

    def is_compact(self):
        return bool(self.page and self.page.width) and self.page.width < COMPACT_WIDTH

    def get_work_area(self) -> tuple[int, int]:
        s = self.get_scale()
        if self.page and self.page.width:
            inset_w, inset_h = self.safe_insets()
            chrome_h = self.top_bar_height() + DIVIDER_HEIGHT + DIVIDER_MARGIN * s + self.footer_height() + inset_h
            return self.page.width - inset_w - BODY_PADDING_X * 2, self.page.height - chrome_h - BODY_PADDING_Y * 2
        else:
            return utils.get_screen_resolution()
        
    def open_dialog(self, dialog):
        self.page.show_dialog(dialog)

    def play_ui_sound(self, name: str):
        self.ui_sounds.play(name)


    def show_logs(self, logger: Logger):
        s = self.get_scale()
        t = self.theme

        rows = []
        for log in logger.get() or []:
            color_attr, icon = LOG_STYLES.get(log["type"], LOG_STYLES["INFO"])
            color = getattr(t, color_attr)
            time = log["time"].strftime("%H:%M:%S") if "time" in log else ""
            rows.append(ft.Row(
                spacing=int(14 * s),
                vertical_alignment=ft.CrossAxisAlignment.START,
                controls=[
                    ft.Icon(icon, color=color, size=tools.adapt_font(self, 22)),
                    ft.Text(time, color=tools.alpha(t.secondary, 0.7), font_family=t.mono_font_family, size=tools.adapt_font(self, 18)),
                    ft.Text(log.get("message", log["log"]), color=color, font_family=t.mono_font_family, size=tools.adapt_font(self, 18), expand=True, selectable=True),
                ]))

        logs_window = tools.dialog(self,
            title="Logs",
            content=ft.Container(
                bgcolor=tools.alpha("#000000", 0.25 if t.dark else 0.04),
                border=tools.surface_border(self),
                border_radius=tools.radius(self),
                padding=int(22 * s),
                content=ft.Column(tight=True, spacing=int(12 * s), scroll=ft.ScrollMode.AUTO, controls=rows)),
            actions=[
                tools.additional_button(self, "Copy", icon=ft.Icons.CONTENT_COPY_ROUNDED, on_click=lambda: logger.copy()),
                tools.cancel_button(self, "Close", on_click=lambda: self.page.pop_dialog()),
            ],
            w=70, h=75)
        self.open_dialog(logs_window)
