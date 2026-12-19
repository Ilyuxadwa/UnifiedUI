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
app.set_size("50%")
app.set_version("1.0.0")
app.set_ui(ui)
app.run("My App")
```

`ui(app)` is a **builder function**. It is called every time the UI is (re)built — on start, after the settings are applied, and on `app.update()` / `app.navigate()`. Put all element creation inside it.

Every app starts on a built-in [loading screen](#loading-screen) and opens its first page once the start callback has run and all sounds are loaded.

---

## The `App` class

### Configuration

Call these before `app.run()`. All except `run` return `self`, so they can be chained.

| Method | Description |
| --- | --- |
| `run(title)` | Starts the app. The title is shown in the top bar and is used as the prefix for saved data. |
| `set_ui(builder)` | Sets the builder function for a single-page app. |
| `set_size(size)` | Window size on desktop. Default `"full"`. See [Window sizes](#window-sizes). An unknown size raises `ValueError` that lists every valid size. |
| `is_fixed_size(bool)` | If `True`, the user cannot change the size in settings. |
| `set_orientation(o)` | `"landscape"` or `"portrait"` (mobile only). |
| `set_version(str)` | Text shown in the footer (`v1.0.0`). |
| `set_icon(path)` | Window icon. |
| `set_theme(name)` | Default theme of the app (e.g. `"Midnight"`). A theme the user picked in settings still wins. Default `"Dark"`. |
| `set_logo(path)` | Image shown before the title in the top bar. |
| `custom_settings(settings)` | Uses your own `Settings` object (see below). |
| `set_next(callback)` | `callback(app)` runs on start while the [loading screen](#loading-screen) shows. The first page opens after it finishes. |
| `set_async_next(callback)` | Same, but for an `async` callback (awaited before the first page opens). |
| `set_loading_text(title, text=None)` | Heading and line of text of the loading screen. Default `"Getting things ready"` and `"Just a moment..."`. |
| `set_volume(value)` | Master volume of every sound of the app, `0` to `1`. The Volume slider in settings starts from it. See [Master volume](#master-volume). |
| `set_ui_sounds(enabled)` | Turns the [UI sounds](#ui-sounds) on or off. The UI sounds switch in settings starts from it. Default `True`. |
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
| `play_ui_sound(name)` | Plays one of the [UI sounds](#ui-sounds). An unknown name raises `KeyError` that lists the names. |
| `show_logs(logger)` | Opens a dialog with colored log entries from a `Logger`. |
| `update()` | Re-runs the current builder and refreshes the page. |

**Top bar buttons:**
- `dialog` can be a ready `ft.AlertDialog` or a function `f(app) -> dialog` (built on click).
- `icon_color` can be a color string or a function `f(theme) -> color`.
- `pages` limits the button to one page name or a list of names.

### Window sizes

`set_size(size)` and the Size dropdown in settings (desktop only) take these values:

| Size | Shown in settings as | Window |
| --- | --- | --- |
| `"full"` | 100% Full Screen | Full screen, no title bar. |
| `"full window"` | 100% Windowed | Fills the work area, no title bar. |
| `"50%"` | 50% | Screen size / 1.5, centered. |
| `"25%"` | 25% | Screen size / 2, centered. |
| `"phone portrait"` | Phone Portrait | 9:19.5 |
| `"phone landscape"` | Phone Landscape | 19.5:9 |
| `"tablet portrait"` | Tablet Portrait | 3:4 |
| `"tablet landscape"` | Tablet Landscape | 4:3 |
| `"square"` | Square | 1:1 |

The shaped sizes (phone, tablet, square) keep the title bar and are centered; their long side is 85% of the screen's short side. With them `get_scale()` is the window's short side / the screen's short side, so a phone-shaped window scales like a real phone.

The old names `"1/2"` and `"1/4"` still work and mean `"50%"` and `"25%"`, also in saved settings.

### Loading screen

Every app starts on a loading screen: a progress ring, a heading and a line of text. While it shows, UnifiedUI runs the start callback from `set_next()` / `set_async_next()` and waits until every sound is loaded: the UI sounds and every `AudioController` made by then. Then it opens the first page. It waits at most 10 seconds for the sounds, so a sound that fails to load can't keep the app on it.

```python
async def start(app):
    app.data = await app.load("data", default={})
    app.sounds = AudioController(app.page)


app.set_loading_text("Loading your library", "This takes a few seconds...")
app.set_async_next(start)
```

- The loading screen also shows when the app is rebuilt after **Apply** in settings, and then returns to the page that was open.
- `app.navigate(name)` during loading (for example from the start callback) opens that page when loading ends, in place of the first page. An unknown name still raises `ValueError` right away.
- While it shows, the top bar has no buttons except Close.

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
| `app.get_scale()` | Scale factor: window width / screen width on desktop (window short side / screen short side with a [shaped size](#window-sizes)), the short screen side / 1080 on phones and tablets, `1.0` elsewhere. |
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

Widths and heights in `tools` (`w`, `h`, `size`) are **percentages of the body work area**, not pixels. `w=50` means half of the body width. Font sizes are multiplied by `app.get_font_scale()`, and paddings, gaps and switches by `app.get_scale()`, so the UI keeps its proportions at any window size. Text never shrinks below 75% of its size, so small windows (like `"25%"`) stay readable.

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

Buttons play a [UI sound](#ui-sounds) when clicked. A button without `on_click` stays silent.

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

### UI sounds

The package ships short interface sounds, and the controls from `tools` play them on interaction with no setup:

| Control | Sound |
| --- | --- |
| `main_button`, `additional_button` | `click` |
| `ok_button` | `confirm` |
| `cancel_button` | `cancel` |
| `icon_button` | `tap` (`confirm` for `kind="ok"`, `cancel` for `kind="cancel"`) |
| `switch`, `checkbox` | `toggle_on` or `toggle_off` |
| `dropdown`, `radio_group` | `select` |
| `slider` | `slide`, when the thumb is let go |
| Top bar buttons | `open` (`cancel` for Close) |

All names: `click`, `tap`, `confirm`, `cancel`, `toggle_on`, `toggle_off`, `select`, `slide`, `open`. Your own handlers still run as before, sync or async, with or without the event argument. UI sounds play at half the [master volume](#master-volume). The user turns them off with the **UI sounds** switch in settings; in code use `app.set_ui_sounds(False)`.

For controls you build yourself, wrap the handler with `tools.with_sound`:

```python
ft.Button("Next", on_click=tools.with_sound(app, "click", on_next))
app.play_ui_sound("open")
```

| Function | Description |
| --- | --- |
| `with_sound(app, sound, handler=None)` | Returns a handler that plays the UI sound `sound`, then calls `handler`. `sound` can also be a function that returns the name when the event happens. |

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

The settings dialog opens from the gear icon in the top bar. A **System** category is always added first. It has `Size` (on desktop, unless the size is fixed), `Theme`, `Volume` (the [master volume](#master-volume), `0` to `1`) and `UI sounds` (on by default).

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
| `add_dropdown(id, label, value, options, on_change=None, labels=None)` | string; `labels` maps an option to the text shown for it, e.g. `{"full": "100% Full Screen"}` |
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

`AudioController` plays the sound files of your app. It loads every file in `assets/sounds/` and its subfolders (`.mp3`, `.wav`, `.ogg`, `.m4a`, `.aac`, `.flac`) by itself.

```python
from unified_ui.audio import AudioController

def start(app):
    app.sounds = AudioController(app.page, volume=0.8)
    app.sounds.add_sound("music", "theme.mp3", volume=0.4, loop=True)

app.set_next(start)

# later, e.g. in a button handler:
app.sounds.play("click")          # assets/sounds/click.wav
app.sounds.play("english/done")   # assets/sounds/english/done.mp3
```

A sound's name is its path inside `assets/sounds/` without the extension (`"click"`, `"english/done"`). A sound in a subfolder can also be played by its file name alone (`play("done")`) when no other file has that name. Create the controller in the start callback: the [loading screen](#loading-screen) then waits until its sounds are loaded.

| Method | Description |
| --- | --- |
| `AudioController(page, volume=1.0, muted=False)` | Creates the controller and loads every sound file. |
| `add_sound(name, src, volume=None, loop=False)` | Optional: loads a sound that needs its own volume or looping. `src` is relative to `assets/sounds/`. Using a name that already exists replaces that sound. |
| `on_ready(callback)` | Called when all sounds are loaded. |
| `is_ready()` | `True` when all sounds are loaded. |
| `play(name)` / `stop(name)` / `stop_all()` | Playback control. `stop` pauses the sound and rewinds it to the start. Muted controllers do not play. |
| `get_sound(name)` | The `flet_audio.Audio` control of a sound. |
| `sound_names()` | Full names of all loaded sounds. |
| `set_volume(0..1)` / `get_volume()` | Volume for all sounds that have no volume of their own from `add_sound()`. |
| `set_muted(bool)` / `is_muted()` | Mute (also stops all sounds). |

`play`, `stop` and `get_sound` raise `KeyError` for an unknown name, or for a file name that several subfolders share (the message lists the full names).

### Master volume

The **Volume** slider in settings is the master volume for every sound of the app: the [UI sounds](#ui-sounds) and the sounds of every `AudioController`. A sound plays at its own volume × the master volume. Set it with `app.set_volume(value)`, or from code that has no `App` at hand:

| Function (`unified_ui.audio`) | Description |
| --- | --- |
| `set_master_volume(value)` / `get_master_volume()` | Master volume, `0` to `1`. Changing it updates sounds that are already loaded. |
| `all_ready()` | `True` when every `AudioController` and the UI sounds are loaded. |
| `await wait_until_ready(timeout=10)` | Waits until they are all loaded, at most `timeout` seconds. |

---

## Icons

`icon(name)` returns the `ft.Icons` value mapped to `name` in your app's `config/icons.json`. The file is a JSON object of name → `ft.Icons` member name, read the first time an icon is asked for.

```json
{
    "save": "SAVE_ROUNDED",
    "delete": "DELETE_OUTLINE_ROUNDED"
}
```

```python
from unified_ui import icon

tools.ok_button(app, "Save", icon=icon("save"))
```

| Function | Description |
| --- | --- |
| `icon(name)` | The `ft.Icons` value for `name`. Raises `KeyError` for a name that is not in the file (or when the file is missing) and `AttributeError` when the mapped value is not an `ft.Icons` member. |
| `icon_names()` | All names in `config/icons.json`. |

Both are also in the `unified_ui.icons` module.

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

### Asset folders

UnifiedUI reads the sounds folder and the icons file from paths relative to your app's root, set in the package's `config/paths.json`:

| Name | Path |
| --- | --- |
| `"sounds"` | `assets/sounds` |
| `"icons"` | `config/icons.json` |

`unified_ui.utils.asset_dir(name)` returns the path for a name, e.g. `asset_dir("sounds")` is `"assets/sounds"`. An unknown name raises `KeyError`.

---

## Examples

See the [examples/](examples/) folder:

- [basic.py](examples/basic.py) — all widgets, custom settings, table, logger.
- [full_element.py](examples/full_element.py) — one element filling the whole work area.
