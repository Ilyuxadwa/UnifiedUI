# UnifiedUI Documentation

UnifiedUI is a small UI layer on top of [Flet](https://flet.dev). It gives every app the same look and structure: a top bar with a title and buttons, a scrollable body, a version footer, a settings dialog, and switchable themes. All widgets come pre-styled from the current theme and scale with the window size.

- **Python:** 3.14+
- **Dependencies:** `flet`, `flet-audio`, `pyperclip` (for copying logs)

```bash
pip install -r requirements.txt
pip install .
```

---

## Quick start

```python
from unified_ui import App, tools


def ui(app):
    app.add_element(app.alignment("rcenter",
        tools.primary_text(app, "Hello!", font_size=32),
        tools.main_button(app, "Click me", w=15, h=8, on_click=lambda: print("clicked")),
    ))


app = App()
app.set_size("1/2")
app.set_version("1.0.0")
app.set_ui(ui)
app.run("My App")
```

`ui(app)` is a **builder function**. It is called every time the UI is (re)built — on start, after the settings are applied, and on `app.update()` / `app.navigate()`. Put all element creation inside it.

---

## The `App` class

### Configuration

Call these before `app.run()`. All except `run` return `self`, so they can be chained.

| Method | Description |
| --- | --- |
| `run(title)` | Starts the app. The title is shown in the top bar and is used as the prefix for saved data. |
| `set_ui(builder)` | Sets the builder function for a single-page app. |
| `set_size(size)` | Window size on desktop: `"full"`, `"full window"`, `"1/2"`, `"1/4"`. Default `"full"`. Settings show them as "100% Full Screen", "100% Windowed", "50%" and "25%". |
| `is_fixed_size(bool)` | If `True`, the user cannot change the size in settings. |
| `set_orientation(o)` | `"landscape"` or `"portrait"` (mobile only). |
| `set_version(str)` | Text shown in the footer (`v1.0.0`). |
| `set_icon(path)` | Window icon. |
| `set_theme(name)` | Default theme of the app (e.g. `"Midnight"`). A theme the user picked in settings still wins. Default `"Dark"`. |
| `set_logo(path)` | Image shown before the title in the top bar. |
| `custom_settings(settings)` | Uses your own `Settings` object (see below). |
| `set_next(callback)` | `callback(app)` is called after the UI is ready. |
| `set_async_next(callback)` | Same, but for an `async` callback (runs as a task). |
| `add_saved_keys(*keys)` | Registers storage keys that `delete_all()` should remove. |
| `allow_delete_saved()` | Adds a "Danger zone" button in settings that wipes the registered keys and all settings, so the next start uses the defaults, then closes the app. |

### Building the UI

| Method | Description |
| --- | --- |
| `add_element(*controls)` | Adds Flet controls to the body. |
| `alignment(type, *controls, **kwargs)` | Wraps controls in a row or column. See [Alignment](#alignment). |
| `add_devider()` | Adds a horizontal divider line. |
| `add_top_button(icon, dialog, tooltip, icon_color=None, pages=None)` | Adds an icon button to the top bar that opens a dialog. |
| `open_dialog(dialog)` | Shows a Flet dialog. |
| `show_logs(logger)` | Opens a dialog with colored log entries from a `Logger`. |
| `update()` | Re-runs the current builder and refreshes the page. |

**Top bar buttons:**
- `dialog` can be a ready `ft.AlertDialog` or a function `f(app) -> dialog` (built on click).
- `icon_color` can be a color string or a function `f(theme) -> color`.
- `pages` limits the button to one page name or a list of names.

### Multiple pages

```python
app.add_page("home", home_ui)        # the first page added is the start page
app.add_page("details", details_ui)

# inside a builder or a callback:
app.navigate("details")
```

### Storage

Values are kept with Flet `SharedPreferences` under the key `"<title>.<key>"`. All methods are `async`.

```python
await app.save("score", 10)
score = await app.load("score", default=0)
await app.delete("score")
```

Settings fields are saved and loaded automatically.

### Useful attributes

| Attribute | Description |
| --- | --- |
| `app.page` | The Flet `Page`. |
| `app.theme` | The active `Theme`. |
| `app.settings` | The `Settings` object. |
| `app.current_page` | Name of the current page. |
| `app.get_scale()` | Scale factor: window width / screen width on desktop, the short screen side / 1080 on phones and tablets, `1.0` elsewhere. |
| `app.get_font_scale()` | Scale used for text: like `get_scale()`, but never below `0.75`. |
| `app.get_work_area()` | `(width, height)` of the body area in pixels, without the status bar and notches. |
| `app.is_mobile()` | `True` on Android and iOS. |
| `app.is_compact()` | `True` when the window is narrower than 600 px (a phone in portrait). Use it to put fewer things side by side. |

---

## Alignment

`app.alignment()` takes a string: the first letter is the kind, the rest is the alignment.

- `r` — row, `c` — column
- alignments: `start`, `center`, `end`, `space_between`, `space_around`, `space_evenly`

```python
app.alignment("rspace_evenly", a, b, c, expand=True)
app.alignment("ccenter", a, b, h=50)
```

Extra keyword args go to `tools.row` / `tools.column` (`w`, `h` in percent, plus any Flet arguments).

---

## Sizing

Widths and heights in `tools` (`w`, `h`, `size`) are **percentages of the body work area**, not pixels. `w=50` means half of the body width. Font sizes are multiplied by `app.get_font_scale()`, and paddings, gaps and switches by `app.get_scale()`, so the UI keeps its proportions at any window size. Text never shrinks below 75% of its size, so small windows (like `"1/4"`) stay readable.

Text fields and dropdowns always have the same height: `h` percent of the work area if you pass it, otherwise a default that scales with the window. It never goes below 48 px, because Flutter cannot draw a dropdown lower than that. Sliders, switches, checkboxes and radio buttons scale with the window (down to half size), and clicking a label toggles its control. They are wrapped in a small row, but `value`, `on_change` and `update()` work as on the Flet control.

Button text always stays on one line. When a button has a fixed `w` or `h`, its font shrinks just enough to fit instead of wrapping.

On phones the app stays clear of the status bar and notches. The top bar title shrinks to fit next to the buttons (and ends with "..." if it still does not fit), and its buttons stay big enough to tap. On compact screens dialogs with a `w` are at least 88% wide.

Percent sizes shrink with the screen, but a phone is too narrow for four tiles in a row. Use `tools.grid` or `app.is_compact()` to lay out fewer, wider things there.

Helpers you can use with raw Flet controls:

| Function | Returns |
| --- | --- |
| `tools.adapt_width(app, percent)` | pixels |
| `tools.adapt_height(app, percent)` | pixels |
| `tools.adapt_font(app, size)` | scaled font size (at least 75%) |
| `tools.adapt_px(app, pixels)` | scaled padding or gap in pixels |
| `tools.text_style(app, size, color, **kwargs)` | `ft.TextStyle` with theme font |

---

## Tools (themed widgets)

Every function takes `app` first and accepts extra `**kwargs` that are passed to the underlying Flet control.

### Text

| Function | Description |
| --- | --- |
| `primary_text(app, value, font_size=16, bold=False, w=None, h=None)` | Main text color. |
| `secondary_text(app, value, font_size=16, bold=False, w=None, h=None)` | Muted text color. |
| `heading(app, value, font_size=32, w=None, h=None)` | Extra-bold title. |
| `pill(app, text, color=None, icon=None, font_size=14, w=None, h=None)` | Small rounded tag, e.g. a status. Color defaults to the theme accent. |

### Buttons

All take `(app, text, w=None, h=None, font_size=16, icon=None, on_click=None)`.

| Function | Style |
| --- | --- |
| `main_button` | Main button color. |
| `additional_button` | Secondary button color. |
| `ok_button` | Confirm (green-ish) button. |
| `cancel_button` | Cancel (red-ish) button. |

`icon_button(app, icon, kind="additional", on_click=None, w=None, h=None, tooltip=None)` is a square icon button; `kind` is `"main"`, `"additional"`, `"ok"` or `"cancel"`, and its side is `w` percent of the width or `h` percent of the height.

### Inputs

| Function | Description |
| --- | --- |
| `entry(app, label=None, w, h, font_size)` | Text field. |
| `dropdown(app, options, label=None, w, h, font_size)` | Options can be strings or `doption(...)`. |
| `doption(app, text, key=None, font_size)` | Single dropdown option. |
| `slider(app, w=None, h=None)` | Slider. `h` sets its height, and the track and thumb grow with it. |
| `checkbox(app, label=None, w, h, font_size)` | Checkbox. `h` is the height of the box, `w` the width of the whole control with its label. |
| `switch(app, label=None, w, h, font_size)` | Toggle switch. `w` and `h` as for `checkbox`. |
| `radio(app, label, value, w, h, font_size)` | Radio button. `w` and `h` as for `checkbox`. |
| `radio_group(app, *radios, w=None, h=None)` | Groups radio buttons in a column. |

### Progress

| Function | Description |
| --- | --- |
| `progress_bar(app, w=None, h=None)` | Linear progress. Pass `value=0..1` or leave empty for indeterminate. |
| `progress_ring(app, size=None, w=None, h=None)` | Circular progress. `size` sets both sides as a percent of the width; `w` and `h` set them separately. |

### Layout and dialogs

| Function | Description |
| --- | --- |
| `row(app, *controls, align="center", w, h)` | Themed `ft.Row`. |
| `column(app, *controls, align="start", w, h)` | Themed `ft.Column`. |
| `grid(app, *controls, columns=4, compact_columns=2, align="center", w=100, spacing=2)` | Rows of equally wide cells (it sets the controls' widths). Compact screens get `compact_columns` per row. `spacing` is a percent of the width. |
| `card(app, content=None, w, h, padding=None, bgcolor=None)` | Rounded surface with a border and soft shadow. |
| `divider(app, margin=None, w=None, h=None)` | Horizontal line; `h` is its thickness (1 px by default). |
| `dialog(app, title=None, content=None, actions=None, w, h, font_size)` | Themed `ft.AlertDialog`. Show it with `app.open_dialog(...)`. |

### Table

A builder for themed data tables on a rounded card with striped rows. A row value can also be a ready control, e.g. a `tools.pill(...)`.

```python
table = (tools.Table(app, font_size=12)
         .cols("Name", "Score")
         .add_row("Alice", 10)
         .add_row("Bob", 7)
         .size(w=80, h=50)
         .row_height(6))

app.add_element(table.build())

# later
table.clear().add_row("Carol", 12).update()
```

| Method | Description |
| --- | --- |
| `cols(*labels)` | Adds columns. |
| `add_row(*values, color=None)` | Adds a row (alternating colors by default). |
| `size(w=None, h=None)` | Table size in percent. With `h` set, the table scrolls. |
| `heading_height(percent)` / `row_height(percent)` | Row heights in percent. |
| `build(**kwargs)` | Returns the control to add to the page. |
| `clear()` / `update()` | Remove rows / push new rows to the screen. |

---

## Settings

The settings dialog opens from the gear icon in the top bar. A **System** category with `Theme` (and `Size` on desktop, unless the size is fixed) is always added first.

```python
from unified_ui import Settings

settings = Settings()
audio = settings.add_category("audio", "Audio")
audio.add_toggle("muted", "Mute", False, on_change=lambda v: print(v))
audio.add_slider("volume", "Volume", 0.5, min_value=0, max_value=1, divisions=10)

app.custom_settings(settings)
```

### Field types

| Method | Value |
| --- | --- |
| `add_dropdown(id, label, value, options, on_change=None, labels=None)` | string; `labels` maps an option to the text shown for it, e.g. `{"1/2": "50%"}` |
| `add_toggle(id, label, value, on_change=None)` | bool |
| `add_text(id, label, value="", on_change=None)` | string |
| `add_slider(id, label, value=0.0, min_value=0.0, max_value=1.0, divisions=None, on_change=None)` | float |
| `add_directory(id, label, value="", on_change=None)` | folder path (with a folder picker on desktop) |

These methods exist on a `SettingsCategory` and also on `Settings` (with `category_id` as the first argument).

- `on_change(value)` runs when the user presses **Apply** and the value changed, and also on start when a saved value is loaded.
- `settings.get(id)` returns the current value of a field.
- After **Apply**, values are saved and the whole UI is rebuilt.

---

## Themes

Built-in themes: **Dark** (default), **Light**, **Midnight**, **Emerald**, **Amethyst**, **Graphite**, **DeepOcean**, **Desert**, **Limy**. The user switches them in settings; in code:

```python
from unified_ui import get_theme, available_themes

available_themes()        # ["Dark", "Deep Ocean", ...]
app.set_theme("Midnight")    # default theme, call before run()
app.change_theme("Dark")     # switch at runtime
```

Besides the colors, the theme styles Flet's own widgets too (buttons, dialogs, menus, scrollbars, tooltips, pickers), so plain `ft` controls match the rest of the app. Text uses the bundled **Outfit** font and logs use **JetBrains Mono**.

### Theme attributes

Use these through `app.theme` when styling your own controls:

| Group | Attributes |
| --- | --- |
| Surfaces | `background`, `background_2` (second gradient color), `additional_color`, `entry`, `shadow`, `outline` |
| Buttons | `button`, `button_additional`, `ok_button`, `cancel_button` |
| Text | `primary`, `secondary`, `accent` (focus, progress, switches), `font_family`, `mono_font_family` |
| Log colors | `info_color`, `warning_color`, `error_color`, `fail_color`, `success_color` |
| Other | `outline_width`, `border_radius`, `elevation`, `dark`, `name` |

### Adding a theme

Add a JSON file to `unified_ui/themes/`. It is picked up automatically.

```json
{
    "name": "My Theme",
    "colors": {
        "background": "#121418",
        "background_2": "#1d222b",
        "additional_color": "#1b1f26",
        "button": "#525252",
        "button_additional": "#a8a8a8",
        "entry": "#4a4a4a",
        "ok_button": "#1ebd2b",
        "cancel_button": "#d42a2a",
        "primary": "#ffffff",
        "secondary": "#808080",
        "accent": "#60a5fa",
        "shadow": "#000000",
        "outline": "#404040",
        "error": "#be2020",
        "warning": "#c6a41e",
        "info": "#b2b2b2",
        "fail": "#b50000",
        "success": "#009500"
    },
    "font": { "family": "Outfit", "mono": "JetBrains Mono" },
    "others": { "outline_width": 1, "border_radius": 16, "elevation": 0, "dark": true }
}
```

Missing colors default to white; `background_2` falls back to `background` and `accent` to `ok_button`. Theme names are matched ignoring spaces and case. If a requested theme is not found, **Dark** is used.

---

## Logger

A simple in-memory log with colored output in a dialog.

```python
from unified_ui.logger import Logger

logger = Logger()
logger.info("Started")
logger.warn("Low disk space")
logger.error("Could not read file")
logger.fail("Task failed")
logger.success("Done")

app.show_logs(logger)   # dialog with "Copy" and "Close" buttons
```

Each entry is also printed to the console. Other methods: `get()`, `clear()`, `copy()` (copies all logs to the clipboard).

---

## Audio

`AudioController` plays sounds from the `assets/sounds/` folder of your app.

```python
from unified_ui.audio import AudioController

def start(app):
    sounds = AudioController(app.page, volume=0.8)
    sounds.add_sound("click", "click.wav")
    sounds.add_sound("music", "theme.mp3", volume=0.4, loop=True)
    sounds.on_ready(lambda: sounds.play("music"))

app.set_next(start)
```

| Method | Description |
| --- | --- |
| `add_sound(name, src, volume=None, loop=False)` | Loads a sound. |
| `on_ready(callback)` | Called when all added sounds are loaded. |
| `play(name)` / `stop(name)` / `stop_all()` | Playback control. Muted controllers do not play. |
| `set_volume(0..1)` / `get_volume()` | Volume for all sounds. |
| `set_muted(bool)` / `is_muted()` | Mute (also stops all sounds). |

---

## Paths

Where to keep content the user adds or the app writes (profiles, input folders, screenshots). Paths stay relative to the app folder when run from source; in an app packed into one `.exe` with `flet pack` they point next to the `.exe`, because the files packed inside it are unpacked to a temporary folder that is deleted on exit.

```python
from unified_ui.paths import user_path, user_copy

mods_dir = user_path("assets/mods")     # "assets/mods" from source, "<exe folder>/assets/mods" when packed
games_dir = user_copy("assets/games")   # same, and on first run copies the bundled folder there
```

| Function | Description |
| --- | --- |
| `user_path(path)` | Path for user content, next to the `.exe` in a packed app. |
| `user_copy(path)` | Like `user_path`, but first copies the bundled file or folder there if it is missing. |

---

## Examples

See the [examples/](examples/) folder:

- [basic.py](examples/basic.py) — all widgets, custom settings, table, logger.
- [full_element.py](examples/full_element.py) — one element filling the whole work area.
