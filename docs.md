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
| `set_size(size)` | Window size on desktop: `"full"`, `"full window"`, `"1/2"`, `"1/4"`. Default `"full"`. |
| `is_fixed_size(bool)` | If `True`, the user cannot change the size in settings. |
| `set_orientation(o)` | `"landscape"` or `"portrait"` (mobile only). |
| `set_version(str)` | Text shown in the footer (`v1.0.0`). |
| `set_icon(path)` | Window icon. |
| `custom_settings(settings)` | Uses your own `Settings` object (see below). |
| `set_next(callback)` | `callback(app)` is called after the UI is ready. |
| `set_async_next(callback)` | Same, but for an `async` callback (runs as a task). |
| `add_saved_keys(*keys)` | Registers storage keys that `delete_all()` should remove. |
| `allow_delete_saved()` | Adds a "Danger zone" button in settings that wipes registered keys and closes the app. |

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
| `app.get_scale()` | Scale factor (window width / screen width on desktop, `1.0` elsewhere). |
| `app.get_work_area()` | `(width, height)` of the body area in pixels. |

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

Widths and heights in `tools` (`w`, `h`, `size`) are **percentages of the body work area**, not pixels. `w=50` means half of the body width. Font sizes are multiplied by `app.get_scale()`, so the UI looks the same at any window size.

Helpers you can use with raw Flet controls:

| Function | Returns |
| --- | --- |
| `tools.adapt_width(app, percent)` | pixels |
| `tools.adapt_height(app, percent)` | pixels |
| `tools.adapt_font(app, size)` | scaled font size |
| `tools.text_style(app, size, color, **kwargs)` | `ft.TextStyle` with theme font |

---

## Tools (themed widgets)

Every function takes `app` first and accepts extra `**kwargs` that are passed to the underlying Flet control.

### Text

| Function | Description |
| --- | --- |
| `primary_text(app, value, font_size=16, bold=False)` | Main text color. |
| `secondary_text(app, value, font_size=16, bold=False)` | Muted text color. |

### Buttons

All take `(app, text, w=None, h=None, font_size=16, icon=None, on_click=None)`.

| Function | Style |
| --- | --- |
| `main_button` | Main button color. |
| `additional_button` | Secondary button color. |
| `ok_button` | Confirm (green-ish) button. |
| `cancel_button` | Cancel (red-ish) button. |

### Inputs

| Function | Description |
| --- | --- |
| `entry(app, label=None, w, h, font_size)` | Text field. |
| `dropdown(app, options, label=None, w, h, font_size)` | Options can be strings or `doption(...)`. |
| `doption(app, text, key=None, font_size)` | Single dropdown option. |
| `slider(app, w=None)` | Slider. |
| `checkbox(app, label=None, w, font_size)` | Checkbox. |
| `switch(app, label=None, w, font_size)` | Toggle switch. |
| `radio(app, label, value, w, font_size)` | Radio button. |
| `radio_group(app, *radios)` | Groups radio buttons in a column. |

### Progress

| Function | Description |
| --- | --- |
| `progress_bar(app, w=None, h=None)` | Linear progress. Pass `value=0..1` or leave empty for indeterminate. |
| `progress_ring(app, size=None)` | Circular progress. |

### Layout and dialogs

| Function | Description |
| --- | --- |
| `row(app, *controls, align="center", w, h)` | Themed `ft.Row`. |
| `column(app, *controls, align="start", w, h)` | Themed `ft.Column`. |
| `dialog(app, title=None, content=None, actions=None, w, h, font_size)` | Themed `ft.AlertDialog`. Show it with `app.open_dialog(...)`. |

### Table

A builder for themed data tables with striped rows.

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
| `add_dropdown(id, label, value, options, on_change=None)` | string |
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

Built-in themes: **Light**, **Dark**, **Deep Ocean**, **Desert**, **Limy**. The user switches them in settings; in code:

```python
from unified_ui import get_theme, available_themes

available_themes()        # ["Dark", "Deep Ocean", ...]
app.change_theme("Dark")
```

### Theme attributes

Use these through `app.theme` when styling your own controls:

| Group | Attributes |
| --- | --- |
| Surfaces | `background`, `additional_color`, `entry`, `shadow`, `outline` |
| Buttons | `button`, `button_additional`, `ok_button`, `cancel_button` |
| Text | `primary`, `secondary`, `font_family` |
| Log colors | `info_color`, `warning_color`, `error_color`, `fail_color`, `success_color` |
| Other | `outline_width`, `border_radius`, `elevation`, `name` |

### Adding a theme

Add a JSON file to `unified_ui/themes/`. It is picked up automatically.

```json
{
    "name": "My Theme",
    "colors": {
        "background": "#2e2e2e",
        "additional_color": "#404040",
        "button": "#525252",
        "button_additional": "#a8a8a8",
        "entry": "#4a4a4a",
        "ok_button": "#1ebd2b",
        "cancel_button": "#d42a2a",
        "primary": "#ffffff",
        "secondary": "#808080",
        "shadow": "#ffffff",
        "outline": "#404040",
        "error": "#be2020",
        "warning": "#c6a41e",
        "info": "#b2b2b2",
        "fail": "#b50000",
        "success": "#009500"
    },
    "font": { "family": "Arial" },
    "others": { "outline_width": 0, "border_radius": 10, "elevation": 0 }
}
```

Missing colors default to white. If a requested theme is not found, the first available one is used.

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

## Examples

See the [examples/](examples/) folder:

- [basic.py](examples/basic.py) — all widgets, custom settings, table, logger.
- [full_element.py](examples/full_element.py) — one element filling the whole work area.
