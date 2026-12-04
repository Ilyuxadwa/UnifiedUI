import dataclasses
import inspect
from types import SimpleNamespace

import flet as ft



ALIGNMENTS = {
    "start": ft.MainAxisAlignment.START,
    "center": ft.MainAxisAlignment.CENTER,
    "end": ft.MainAxisAlignment.END,
    "space_between": ft.MainAxisAlignment.SPACE_BETWEEN,
    "space_around": ft.MainAxisAlignment.SPACE_AROUND,
    "space_evenly": ft.MainAxisAlignment.SPACE_EVENLY,
}

DEFAULT_FONT_SIZE = 16

BUTTON_KINDS = ("main", "additional", "ok", "cancel")

FIELD_HEIGHT = 56           # default height of text fields and dropdowns at full scale, in pixels
FIELD_MIN_HEIGHT = 48       # Flutter's dropdown cannot be drawn lower than this, so fields never go below it
FIELD_LINE_HEIGHT = 1.45    # one line of field text, as a multiple of the font size

CHAR_WIDTH = 0.56           # average width of a button text character, as a multiple of the font size
BUTTON_PADDING_X = 22       # horizontal button padding at full scale, the same as in the app theme

# Flutter draws these at a fixed size (with the app theme's compact density), in pixels
SELECTION_SIZES = {"switch": (60, 40), "checkbox": (40, 40), "radio": (32, 32)}



# ---------- Adapters ----------

def adapt_width(app, percent):
    if percent is None:
        return None
    return int(app.get_work_area()[0] * percent / 100)


def adapt_height(app, percent):
    if percent is None:
        return None
    return int(app.get_work_area()[1] * percent / 100)


def adapt_font(app, font_size):
    return font_size * app.get_font_scale()


def adapt_px(app, pixels):
    # fixed paddings and gaps follow the window size like everything else
    return pixels * app.get_scale()


def text_style(app, font_size, color, **kwargs):
    return ft.TextStyle(color=color, font_family=app.theme.font_family, size=adapt_font(app, font_size), **kwargs)



# ---------- Style helpers ----------

def alpha(color, opacity):
    return ft.Colors.with_opacity(opacity, color)


def radius(app, factor=1.0):
    return int(app.theme.border_radius * factor)


def kind_colors(app, kind):
    # button kind -> (background, content color)
    t = app.theme
    return {
        "main": (t.button, t.primary),
        "additional": (t.button_additional, t.secondary),
        "ok": (t.ok_button, t.background),
        "cancel": (t.cancel_button, t.background),
    }[kind]


def surface_border(app):
    return ft.Border.all(app.theme.outline_width, alpha(app.theme.outline, 0.9))


def soft_shadow(app):
    return ft.BoxShadow(blur_radius=30, spread_radius=-6, color=alpha("#000000", 0.35 if app.theme.dark else 0.12), offset=ft.Offset(0, 10))



# ---------- Layout ----------

def row(app, *controls, align="center", w=None, h=None, **kwargs):
    return ft.Row(
        controls=list(controls),
        alignment=ALIGNMENTS[align],
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        width=adapt_width(app, w),
        height=adapt_height(app, h),
        **kwargs,
    )


def column(app, *controls, align="start", w=None, h=None, **kwargs):
    return ft.Column(
        controls=list(controls),
        alignment=ALIGNMENTS[align],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        width=adapt_width(app, w),
        height=adapt_height(app, h),
        **kwargs,
    )


def card(app, content=None, w=None, h=None, padding=None, bgcolor=None, **kwargs):
    return ft.Container(
        content=content,
        bgcolor=bgcolor or app.theme.additional_color,
        border=surface_border(app),
        border_radius=radius(app, 1.5),
        shadow=soft_shadow(app),
        padding=padding if padding is not None else adapt_px(app, 28),
        width=adapt_width(app, w),
        height=adapt_height(app, h),
        **kwargs,
    )


def divider(app, margin=None, w=None, h=None):
    # h is the line thickness as a percent of the work area height, 1 px by default
    return ft.Container(height=adapt_height(app, h) if h is not None else 1, width=adapt_width(app, w),
                        bgcolor=app.theme.outline, margin=margin)



# ---------- Text ----------

def label(app, value, color, font_size, bold, w=None, h=None, **kwargs):
    kwargs.setdefault("weight", ft.FontWeight.W_700 if bold else None)
    if w is not None:
        kwargs.setdefault("width", adapt_width(app, w))
    if h is not None:
        kwargs.setdefault("height", adapt_height(app, h))
    return ft.Text(
        value,
        color=color,
        size=adapt_font(app, font_size),
        font_family=app.theme.font_family,
        **kwargs,
    )


def primary_text(app, value, font_size=DEFAULT_FONT_SIZE, bold=False, w=None, h=None, **kwargs):
    return label(app, value, app.theme.primary, font_size, bold, w, h, **kwargs)


def secondary_text(app, value, font_size=DEFAULT_FONT_SIZE, bold=False, w=None, h=None, **kwargs):
    return label(app, value, app.theme.secondary, font_size, bold, w, h, **kwargs)


def heading(app, value, font_size=32, w=None, h=None, **kwargs):
    return label(app, value, app.theme.primary, font_size, True, w, h, weight=ft.FontWeight.W_800, **kwargs)


def pill(app, text, color=None, icon=None, font_size=14, w=None, h=None, **kwargs):
    color = color or app.theme.accent
    size = adapt_font(app, font_size)
    controls = [ft.Icon(icon, color=color, size=size * 1.2)] if icon else []
    controls.append(label(app, text, color, font_size, False, weight=ft.FontWeight.W_600))
    return ft.Container(
        content=ft.Row(controls, spacing=size * 0.4, tight=True, vertical_alignment=ft.CrossAxisAlignment.CENTER),
        bgcolor=alpha(color, 0.14),
        border_radius=999,
        padding=ft.Padding.symmetric(horizontal=size * 0.9, vertical=size * 0.3),
        width=adapt_width(app, w),
        height=adapt_height(app, h),
        alignment=ft.Alignment(0, 0) if w is not None or h is not None else None,
        **kwargs,
    )



# ---------- Buttons ----------

def button_font(app, text, font_size, w, h, icon):
    # the biggest font up to the scaled size that keeps the text on one line inside the button
    size = adapt_font(app, font_size)
    if w is not None:
        space = adapt_width(app, w) - 2 * adapt_px(app, BUTTON_PADDING_X) - (size * 1.25 + adapt_px(app, 8) if icon else 0)
        size = min(size, space / (max(len(text), 1) * CHAR_WIDTH))
    if h is not None:
        size = min(size, adapt_height(app, h) * 0.5)
    return max(size, 6)


def button(app, text, bgcolor, color, w, h, font_size, icon, on_click, **kwargs):
    size = button_font(app, text, font_size, w, h, icon)
    return ft.Button(
        content=ft.Text(text, color=color, size=size, font_family=app.theme.font_family, weight=ft.FontWeight.W_600,
                        max_lines=1, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
        icon=ft.Icon(icon, color=color, size=size * 1.25) if icon else None,
        bgcolor=bgcolor,
        color=color,
        width=adapt_width(app, w),
        height=adapt_height(app, h),
        on_click=on_click,
        **kwargs,
    )


def main_button(app, text, w=None, h=None, font_size=DEFAULT_FONT_SIZE, icon=None, on_click=None, **kwargs):
    return button(app, text, app.theme.button, app.theme.primary, w, h, font_size, icon, on_click, **kwargs)


def additional_button(app, text, w=None, h=None, font_size=DEFAULT_FONT_SIZE, icon=None, on_click=None, **kwargs):
    return button(app, text, app.theme.button_additional, app.theme.secondary, w, h, font_size, icon, on_click, **kwargs)


def ok_button(app, text, w=None, h=None, font_size=DEFAULT_FONT_SIZE, icon=None, on_click=None, **kwargs):
    return button(app, text, app.theme.ok_button, app.theme.background, w, h, font_size, icon, on_click, **kwargs)


def cancel_button(app, text, w=None, h=None, font_size=DEFAULT_FONT_SIZE, icon=None, on_click=None, **kwargs):
    return button(app, text, app.theme.cancel_button, app.theme.background, w, h, font_size, icon, on_click, **kwargs)


def icon_button(app, icon, kind="additional", on_click=None, w=None, h=None, tooltip=None, **kwargs):
    # square button; its side is a percent of the work area width (w) or height (h)
    bgcolor, color = kind_colors(app, kind)
    side = adapt_width(app, w) if w is not None else adapt_height(app, h if h is not None else 8)
    return ft.IconButton(
        icon,
        bgcolor=bgcolor,
        icon_color=color,
        icon_size=side * 0.45,
        width=side,
        height=side,
        tooltip=tooltip,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=side * 0.3)),
        on_click=on_click,
        **kwargs,
    )



# ---------- Inputs ----------

def field_height(app, h=None):
    # text fields and dropdowns share one height: h percent of the work area, or the scaled default
    target = adapt_height(app, h) if h is not None else adapt_px(app, FIELD_HEIGHT)
    return max(target, FIELD_MIN_HEIGHT)


def field_padding(app, height, font_size):
    # padding that makes a one-line field exactly `height` tall
    vertical = max((height - adapt_font(app, font_size) * FIELD_LINE_HEIGHT) / 2, 2)
    return ft.Padding.symmetric(horizontal=max(adapt_px(app, 20), 10), vertical=vertical)


def input_border(app):
    # shared look of text fields and dropdowns
    return dict(
        filled=True,
        fill_color=app.theme.entry,
        border_color=alpha(app.theme.outline, 0.9),
        border_width=app.theme.outline_width,
        focused_border_color=app.theme.accent,
        focused_border_width=2,
        border_radius=radius(app),
    )


def entry(app, label=None, w=None, h=None, font_size=DEFAULT_FONT_SIZE, **kwargs):
    for key, value in input_border(app).items():
        kwargs.setdefault(key, value)
    kwargs.setdefault("dense", True)
    if not kwargs.get("multiline") and not kwargs.get("fit_parent_size"):
        # a one-line field ignores its height, so the padding sets it to the shared field height
        kwargs.setdefault("content_padding", field_padding(app, field_height(app, h), font_size))
        h = None
    else:
        kwargs.setdefault("content_padding", ft.Padding.symmetric(horizontal=max(adapt_px(app, 20), 10), vertical=max(adapt_px(app, 18), 8)))
    return ft.TextField(
        label=label,
        color=app.theme.primary,
        cursor_color=app.theme.accent,
        selection_color=alpha(app.theme.accent, 0.3),
        width=adapt_width(app, w),
        height=adapt_height(app, h),
        label_style=text_style(app, font_size, app.theme.secondary),
        text_style=text_style(app, font_size, app.theme.primary),
        hint_style=text_style(app, font_size * 0.85, alpha(app.theme.secondary, 0.7)),
        **kwargs,
    )


def doption(app, text, key=None, font_size=DEFAULT_FONT_SIZE):
    return ft.DropdownOption(key=key or text, text=text, content=primary_text(app, text, font_size))


def dropdown(app, options, label=None, w=None, h=None, font_size=DEFAULT_FONT_SIZE, **kwargs):
    for key, value in input_border(app).items():
        kwargs.setdefault(key, value)
    height = field_height(app, h)
    kwargs.setdefault("content_padding", field_padding(app, height, font_size))
    kwargs.setdefault("dense", True)
    arrow = adapt_font(app, 22)
    kwargs.setdefault("trailing_icon", ft.Icon(ft.Icons.KEYBOARD_ARROW_DOWN_ROUNDED, size=arrow, color=app.theme.secondary))
    kwargs.setdefault("selected_trailing_icon", ft.Icon(ft.Icons.KEYBOARD_ARROW_UP_ROUNDED, size=arrow, color=app.theme.accent))
    return ft.Dropdown(
        options=[doption(app, o, font_size=font_size) if isinstance(o, str) else o for o in options],
        label=label,
        bgcolor=app.theme.additional_color,
        color=app.theme.primary,
        width=adapt_width(app, w),
        height=height,
        text_style=text_style(app, font_size, app.theme.primary),
        label_style=text_style(app, font_size, app.theme.secondary),
        menu_style=ft.MenuStyle(bgcolor=app.theme.additional_color, shape=ft.RoundedRectangleBorder(radius=radius(app)),
                                side=ft.BorderSide(app.theme.outline_width, app.theme.outline)),
        **kwargs,
    )


class SliderControl(ft.Container):
    # a slider in a box that sets its height; value, on_change and update() work as on the slider

    @property
    def core(self):
        return self.content

    @property
    def value(self):
        return self.core.value

    @value.setter
    def value(self, value):
        self.core.value = value


def slider(app, w=None, h=None, **kwargs):
    # h sets the slider's height; its track and thumb grow with it
    core = ft.Slider(
        active_color=app.theme.accent,
        inactive_color=alpha(app.theme.primary, 0.12),
        thumb_color=app.theme.accent,
        year_2023=False,    # the newer slider reads its track height and thumb size from the theme, so it can scale
        width=adapt_width(app, w),
        **kwargs,
    )
    if h is None:
        return SliderControl(content=core)      # sized by the app theme, which follows the window

    height = adapt_height(app, h)
    thumb = height * 0.6
    sizes = ft.SliderTheme(
        active_track_color=app.theme.accent, inactive_track_color=alpha(app.theme.primary, 0.12), thumb_color=app.theme.accent,
        track_height=max(height * 0.25, 2), thumb_size=ft.Size(thumb, thumb), track_gap=0, overlay_color=alpha(app.theme.accent, 0.12),
        padding=ft.Padding.symmetric(horizontal=thumb / 2))
    # the slider reads these sizes from a theme, so give it the app's theme with its own slider sizes
    base = app.page.theme if app.page and app.page.theme else ft.Theme()
    theme = dataclasses.replace(base, slider_theme=sizes)
    return SliderControl(content=core, height=height, theme=theme, dark_theme=theme, alignment=ft.Alignment(0, 0))


class SelectionControl(ft.Row):
    # a switch, checkbox or radio drawn at the window scale, with an optional clickable label;
    # value, on_change and update() work as on the wrapped control

    @property
    def core(self):
        return self.controls[0].controls[0]

    @property
    def value(self):
        return self.core.value

    @value.setter
    def value(self, value):
        self.core.value = value


def fire(handler, control):
    # calls an on_change handler the way Flet does, with or without the event argument
    if handler is None:
        return
    try:
        takes_event = len(inspect.signature(handler).parameters) > 0
    except (TypeError, ValueError):
        takes_event = True
    result = handler(SimpleNamespace(control=control, data=None, name="change")) if takes_event else handler()
    if inspect.iscoroutine(result):
        control.page.run_task(lambda: result)


def selection_control(app, kind, core, label=None, w=None, h=None, font_size=DEFAULT_FONT_SIZE, on_label_click=None):
    # h is the height of the drawn control, w the width of the whole control including its label
    width, height = SELECTION_SIZES[kind]
    if h is not None:
        k = adapt_height(app, h) / height
    elif w is not None and not label:
        k = adapt_width(app, w) / width
    else:
        k = min(max(app.get_scale(), 0.5), 1.5)     # follows the window like the rest of the layout
    core.left, core.top = 0, 0
    core.scale = ft.Scale(scale=k, alignment=ft.Alignment(-1, -1))
    # the stack takes the scaled size, so the layout shrinks together with the drawn control
    box = ft.Stack([core], width=width * k, height=height * k, clip_behavior=ft.ClipBehavior.NONE)
    controls = [box]
    spacing = adapt_px(app, 10)
    if label:
        label_width = max(adapt_width(app, w) - width * k - spacing, 0) if w is not None else None
        text = primary_text(app, label, font_size, width=label_width)
        controls.append(ft.Container(content=text, on_click=on_label_click) if on_label_click else text)
    return SelectionControl(controls=controls, spacing=spacing, tight=w is None, width=adapt_width(app, w) if label else None,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER)


def checkbox(app, label=None, w=None, h=None, font_size=DEFAULT_FONT_SIZE, **kwargs):
    core = ft.Checkbox(
        fill_color={ft.ControlState.SELECTED: app.theme.accent, ft.ControlState.DEFAULT: ft.Colors.TRANSPARENT},
        check_color=app.theme.background,
        border_side=ft.BorderSide(2, app.theme.secondary),
        shape=ft.RoundedRectangleBorder(radius=6),
        **kwargs,
    )

    def toggle(e):
        if not core.disabled:
            core.value = not core.value
            core.update()
            fire(core.on_change, core)

    return selection_control(app, "checkbox", core, label, w, h, font_size, toggle)


def radio(app, label=None, value=None, w=None, h=None, font_size=DEFAULT_FONT_SIZE, **kwargs):
    core = ft.Radio(
        value=value,
        fill_color={ft.ControlState.SELECTED: app.theme.accent, ft.ControlState.DEFAULT: app.theme.secondary},
        **kwargs,
    )
    control = None

    def pick(e):
        group = getattr(control, "group", None)
        if group is not None and not core.disabled:
            group.value = core.value
            group.update()
            fire(group.on_change, group)

    control = selection_control(app, "radio", core, label, w, h, font_size, pick)
    return control


def radio_group(app, *radios, w=None, h=None, **kwargs):
    group = ft.RadioGroup(content=ft.Column(controls=list(radios), width=adapt_width(app, w), height=adapt_height(app, h)), **kwargs)
    for item in radios:
        if isinstance(item, SelectionControl):
            item.group = group      # lets a click on the radio's label select it
    return group


def switch(app, label=None, w=None, h=None, font_size=DEFAULT_FONT_SIZE, **kwargs):
    core = ft.Switch(
        active_color="#ffffff",
        active_track_color=app.theme.accent,
        inactive_thumb_color=app.theme.secondary,
        inactive_track_color=app.theme.button_additional,
        overlay_color={ft.ControlState.DEFAULT: ft.Colors.TRANSPARENT},
        track_outline_color={ft.ControlState.DEFAULT: alpha(app.theme.outline, 0.9), ft.ControlState.SELECTED: ft.Colors.TRANSPARENT},
        track_outline_width={ft.ControlState.DEFAULT: 1, ft.ControlState.SELECTED: 0},
        splash_radius=2,
        **kwargs,
    )

    def toggle(e):
        if not core.disabled:
            core.value = not core.value
            core.update()
            fire(core.on_change, core)

    return selection_control(app, "switch", core, label, w, h, font_size, toggle)



# ---------- Progress ----------

def progress_bar(app, w=None, h=None, color=None, **kwargs):
    return ft.ProgressBar(
        color=color or app.theme.accent,
        bgcolor=alpha(app.theme.primary, 0.1),
        border_radius=999,
        width=adapt_width(app, w),
        bar_height=adapt_height(app, h),
        year_2023=True,     # one continuous bar, without the gap and stop dot of the newer style
        **kwargs,
    )


def progress_ring(app, size=None, color=None, w=None, h=None, **kwargs):
    # size is a percent of the work area width for both sides; w and h set the sides separately
    return ft.ProgressRing(
        color=color or app.theme.accent,
        bgcolor=alpha(app.theme.primary, 0.1),
        stroke_cap=ft.StrokeCap.ROUND,
        year_2023=True,
        width=adapt_width(app, w) if w is not None else adapt_width(app, size),
        height=adapt_height(app, h) if h is not None else adapt_width(app, size),
        **kwargs,
    )



# ---------- Dialogs ----------

def dialog(app, title=None, content=None, actions=None, w=None, h=None, font_size=DEFAULT_FONT_SIZE, **kwargs):
    return ft.AlertDialog(
        bgcolor=app.theme.additional_color,
        shape=ft.RoundedRectangleBorder(radius=radius(app, 1.5)),
        title=heading(app, title, font_size + 12) if title else None,
        content=ft.Container(width=adapt_width(app, w), height=adapt_height(app, h), content=content),
        actions=actions or [],
        actions_alignment=ft.MainAxisAlignment.END,
        **kwargs,
    )



# ---------- Tables ----------

def data_cell(app, content, **kwargs):
    return ft.DataCell(content=content, **kwargs)


def data_column(app, text, font_size=DEFAULT_FONT_SIZE, **kwargs):
    return ft.DataColumn(label=secondary_text(app, text.upper(), font_size * 0.7, bold=True, style=ft.TextStyle(letter_spacing=1.5)), **kwargs)


class Table:

    # ---------- Main ----------


    def __init__(self, app, font_size=DEFAULT_FONT_SIZE):
        self.app = app
        self.font_size = font_size
        self.columns = []
        self.rows = []
        self.width = None
        self.height = None
        self.table = None
        self.heading_h = None
        self.row_h = None


    # ---------- Configuration ----------


    def cols(self, *labels):
        for text in labels:
            self.columns.append(data_column(self.app, text, self.font_size))
        return self


    def add_row(self, *values, color=None):
        # values may be plain values or ready controls (e.g. tools.pill)
        if color is None:
            color = alpha(self.app.theme.primary, 0.03) if len(self.rows) % 2 else ft.Colors.TRANSPARENT
        cells = [ft.DataCell(v if isinstance(v, ft.Control) else primary_text(self.app, str(v), self.font_size)) for v in values]
        self.rows.append(ft.DataRow(color=color, cells=cells))
        return self


    def heading_height(self, percent):
        self.heading_h = adapt_height(self.app, percent)
        return self


    def row_height(self, percent):
        self.row_h = adapt_height(self.app, percent)
        return self


    def size(self, w=None, h=None):
        self.width = adapt_width(self.app, w)
        self.height = adapt_height(self.app, h)
        return self


    # ---------- Building ----------


    def build(self, **kwargs):
        app = self.app
        table_kwargs = {}
        if self.heading_h is not None:
            table_kwargs["heading_row_height"] = self.heading_h
        if self.row_h is not None:
            table_kwargs["data_row_min_height"] = self.row_h
            table_kwargs["data_row_max_height"] = self.row_h

        self.table = ft.DataTable(
            columns=self.columns,
            rows=self.rows,
            bgcolor=ft.Colors.TRANSPARENT,
            divider_thickness=1,
            horizontal_lines=ft.BorderSide(1, alpha(app.theme.outline, 0.8)),
            heading_row_color=alpha(app.theme.primary, 0.03),
            heading_text_style=text_style(app, self.font_size * 0.7, app.theme.secondary, weight=ft.FontWeight.W_700),
            data_text_style=text_style(app, self.font_size, app.theme.primary),
            **table_kwargs,
            **kwargs,
        )

        content = ft.ListView(controls=[self.table], expand=True) if self.height is not None else self.table
        return ft.Container(
            width=self.width,
            height=self.height,
            bgcolor=app.theme.additional_color,
            border=surface_border(app),
            border_radius=radius(app, 1.5),
            shadow=soft_shadow(app),
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            content=content,
        )


    def clear(self):
        self.rows.clear()
        if self.table is not None:
            self.table.rows.clear()
        return self


    def update(self):
        if self.table is not None:
            self.table.rows = self.rows
            self.table.update()
        return self
