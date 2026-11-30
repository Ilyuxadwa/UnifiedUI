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
    return font_size * app.get_scale()


def text_style(app, font_size, color, **kwargs):
    return ft.TextStyle(color=color, font_family=app.theme.font_family, size=adapt_font(app, font_size), **kwargs)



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



# ---------- Text ----------

def label(app, value, color, font_size, bold, **kwargs):
    return ft.Text(
        value,
        color=color,
        size=adapt_font(app, font_size),
        font_family=app.theme.font_family,
        weight=ft.FontWeight.BOLD if bold else None,
        **kwargs,
    )


def primary_text(app, value, font_size=DEFAULT_FONT_SIZE, bold=False, **kwargs):
    return label(app, value, app.theme.primary, font_size, bold, **kwargs)


def secondary_text(app, value, font_size=DEFAULT_FONT_SIZE, bold=False, **kwargs):
    return label(app, value, app.theme.secondary, font_size, bold, **kwargs)



# ---------- Buttons ----------

def button(app, text, bgcolor, color, w, h, font_size, icon, on_click, **kwargs):
    return ft.Button(
        content=label(app, text, color, font_size, False),
        icon=ft.Icon(icon, color=color, size=adapt_font(app, font_size) * 1.25) if icon else None,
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



# ---------- Inputs ----------

def entry(app, label=None, w=None, h=None, font_size=DEFAULT_FONT_SIZE, **kwargs):
    return ft.TextField(
        label=label,
        bgcolor=app.theme.entry,
        border_color=app.theme.outline,
        focused_border_color=app.theme.outline,
        border_radius=8,
        border_width=app.theme.outline_width,
        color=app.theme.primary,
        cursor_color=app.theme.primary,
        width=adapt_width(app, w),
        height=adapt_height(app, h),
        label_style=text_style(app, font_size, app.theme.secondary),
        text_style=text_style(app, font_size, app.theme.primary),
        hint_style=text_style(app, font_size * 0.75, app.theme.secondary),
        **kwargs,
    )


def doption(app, text, key=None, font_size=DEFAULT_FONT_SIZE):
    return ft.DropdownOption(key=key or text, content=secondary_text(app, text, font_size))


def dropdown(app, options, label=None, w=None, h=None, font_size=DEFAULT_FONT_SIZE, **kwargs):
    return ft.Dropdown(
        options=[doption(app, o, font_size=font_size) if isinstance(o, str) else o for o in options],
        label=label,
        bgcolor=app.theme.background,
        color=app.theme.primary,
        fill_color=app.theme.entry,
        border_width=app.theme.outline_width,
        border_color=app.theme.outline,
        filled=True,
        width=adapt_width(app, w),
        height=adapt_height(app, h),
        text_style=text_style(app, font_size, app.theme.primary),
        label_style=text_style(app, font_size, app.theme.secondary),
        **kwargs,
    )


def slider(app, w=None, **kwargs):
    return ft.Slider(
        active_color=app.theme.primary,
        inactive_color=app.theme.button_additional,
        thumb_color=app.theme.secondary,
        width=adapt_width(app, w),
        **kwargs,
    )


def checkbox(app, label=None, w=None, font_size=DEFAULT_FONT_SIZE, **kwargs):
    return ft.Checkbox(
        label=primary_text(app, label, font_size, width=adapt_width(app, w)) if label else None,
        fill_color=app.theme.entry,
        check_color=app.theme.primary,
        **kwargs,
    )


def radio(app, label=None, value=None, w=None, font_size=DEFAULT_FONT_SIZE, **kwargs):
    return ft.Radio(
        label=label,
        value=value,
        fill_color=app.theme.primary,
        width=adapt_width(app, w),
        label_style=text_style(app, font_size, app.theme.primary),
        **kwargs,
    )


def radio_group(app, *radios, **kwargs):
    return ft.RadioGroup(content=ft.Column(controls=list(radios)), **kwargs)


def switch(app, label=None, w=None, font_size=DEFAULT_FONT_SIZE, **kwargs):
    return ft.Switch(
        label=primary_text(app, label, font_size, width=adapt_width(app, w)) if label else None,
        active_color=app.theme.primary,
        active_track_color=app.theme.button_additional,
        inactive_thumb_color=app.theme.secondary,
        inactive_track_color=app.theme.additional_color,
        overlay_color={ft.ControlState.DEFAULT: app.theme.additional_color},
        track_outline_color={ft.ControlState.DEFAULT: app.theme.additional_color, ft.ControlState.SELECTED: app.theme.button_additional},
        track_outline_width={ft.ControlState.DEFAULT: 0, ft.ControlState.SELECTED: 0, ft.ControlState.HOVERED: 0},
        splash_radius=2,
        **kwargs,
    )



# ---------- Progress ----------

def progress_bar(app, w=None, h=None, **kwargs):
    return ft.ProgressBar(
        color=app.theme.primary,
        bgcolor=app.theme.entry,
        border_radius=8,
        width=adapt_width(app, w),
        bar_height=adapt_height(app, h),
        **kwargs,
    )


def progress_ring(app, size=None, **kwargs):
    return ft.ProgressRing(
        color=app.theme.primary,
        bgcolor=app.theme.entry,
        width=adapt_width(app, size),
        height=adapt_width(app, size),
        **kwargs,
    )



# ---------- Dialogs ----------

def dialog(app, title=None, content=None, actions=None, w=None, h=None, font_size=DEFAULT_FONT_SIZE, **kwargs):
    return ft.AlertDialog(
        bgcolor=app.theme.background,
        title=primary_text(app, title, font_size + 12, bold=True) if title else None,
        content=ft.Container(width=adapt_width(app, w), height=adapt_height(app, h), content=content),
        actions=actions or [],
        actions_alignment=ft.MainAxisAlignment.END,
        **kwargs,
    )



# ---------- Tables ----------

def data_cell(app, content, **kwargs):
    return ft.DataCell(content=content, **kwargs)


def data_column(app, text, font_size=DEFAULT_FONT_SIZE, **kwargs):
    return ft.DataColumn(label=primary_text(app, text, font_size, bold=True), **kwargs)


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
        if color is None:
            color = self.app.theme.additional_color if len(self.rows) % 2 == 0 else self.app.theme.entry
        self.rows.append(ft.DataRow(
            color=color,
            cells=[ft.DataCell(primary_text(self.app, str(v), self.font_size)) for v in values]
        ))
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
        table_kwargs = {}
        if self.heading_h is not None:
            table_kwargs["heading_row_height"] = self.heading_h
        if self.row_h is not None:
            table_kwargs["data_row_min_height"] = self.row_h
            table_kwargs["data_row_max_height"] = self.row_h

        self.table = ft.DataTable(
            columns=self.columns,
            rows=self.rows,
            bgcolor=self.app.theme.background,
            border_radius=8,
            border=ft.Border.all(2, self.app.theme.outline),
            divider_thickness=self.app.theme.outline_width,
            heading_row_color=self.app.theme.background,
            heading_text_style=text_style(self.app, self.font_size, self.app.theme.primary, weight=ft.FontWeight.BOLD),
            data_text_style=text_style(self.app, self.font_size, self.app.theme.primary),
            **table_kwargs,
            **kwargs,
        )

        content = ft.ListView(controls=[self.table], expand=True) if self.height is not None else self.table
        return ft.Container(width=self.width, height=self.height, bgcolor=self.app.theme.background, content=content)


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
