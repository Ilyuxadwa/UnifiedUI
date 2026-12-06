<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/unified_ui/banner.svg" alt="UnifiedUI — one modern look for every Python app built with Flet" width="100%">
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%">
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/about.svg" alt="About" width="100%">
</p>

UnifiedUI is a small UI layer on top of [Flet](https://flet.dev). It gives every app the same look and structure: a top bar with a title and buttons, a scrollable body, a version footer, a settings dialog and switchable themes. All widgets come pre-styled from the current theme and scale with the window size, so you only describe *what* goes on the screen.

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/unified_ui/uui_0.jpg" alt="UnifiedUI" width="48%">&nbsp;&nbsp;&nbsp;
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/unified_ui/uui_1.jpg" alt="Cross-platform" width="48%">
  <br><br>
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/unified_ui/uui_2.jpg" alt="Themes" width="48%">&nbsp;&nbsp;&nbsp;
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/unified_ui/uui_3.jpg" alt="Features" width="48%">
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%">
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/features.svg" alt="Features" width="100%">
</p>

- **Ready app shell** — top bar with title, logo and custom buttons, scrollable body and version footer.
- **Themed widgets** — buttons, text, inputs, dropdowns, sliders, switches, progress, tables and dialogs in one call.
- **9 built-in themes** — Dark, Light, Midnight, Emerald, Amethyst, Graphite, Deep Ocean, Desert, Limy; add your own with a JSON file.
- **Settings dialog** — dropdowns, toggles, text, sliders and folder pickers, saved and loaded automatically.
- **Responsive sizing** — sizes in percent of the work area, scaled with the window.
- **Multiple pages** — register pages and navigate between them.
- **Storage** — simple async `save` / `load` / `delete`.
- **Logger and audio** — colored log dialog with copy, and a sound controller with volume and mute.
- **Cross-platform** — desktop, web and mobile through Flet.

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%">
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/documentation.svg" alt="Documentation" width="100%">
</p>

- 📖 **[Documentation website](https://ilyuxadwa.github.io/UnifiedUI/)**
- 📄 **[docs.md](docs.md)** — the same reference inside the repository

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%">
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/installation.svg" alt="Installation" width="100%">
</p>

Requires **Python 3.14+**.

```bash
pip install git+https://github.com/Ilyuxadwa/UnifiedUI.git
```

Or from a local clone:

```bash
git clone https://github.com/Ilyuxadwa/UnifiedUI.git
cd UnifiedUI
pip install .
```

Quick start:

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

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%">
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/developers_guide.svg" alt="Developers Guide" width="100%">
</p>

### Setup

```bash
git clone https://github.com/Ilyuxadwa/UnifiedUI.git
cd UnifiedUI
pip install -r requirements.txt
pip install -e .
python examples/basic.py
```

`pip install -e .` installs the package in editable mode, so changes in `unified_ui/scripts/` are picked up without reinstalling.

### Repository layout

```
UnifiedUI/
├── unified_ui/
│   ├── scripts/        # package source (installed as `unified_ui`)
│   │   ├── __init__.py # public API: App, Settings, tools, get_theme, available_themes
│   │   ├── app.py      # App class: window, top bar, pages, storage, dialogs
│   │   ├── tools.py    # themed widgets (buttons, text, inputs, table, ...)
│   │   ├── settings.py # Settings, categories and field types
│   │   ├── theme.py    # theme loading and Flet theme styling
│   │   ├── logger.py   # Logger
│   │   ├── audio.py    # AudioController
│   │   └── utils.py    # shared helpers
│   ├── themes/         # theme JSON files
│   └── fonts/          # Outfit and JetBrains Mono
├── examples/           # runnable examples
├── docs.md             # full documentation
└── pyproject.toml
```

### Adding features

- **New widget** — add a function to `tools.py` that takes `app` first and reads its colors from `app.theme`, so it follows the active theme and scaling like the other widgets.
- **New theme** — drop a JSON file into `unified_ui/themes/` (see [Adding a theme](docs.md#adding-a-theme)). It is picked up automatically.
- **New settings field** — add the field type in `settings.py` next to the existing `add_*` methods.
- **New `App` option** — add a chainable `set_*` method to `app.py` that returns `self`.
- **Public API** — export anything new from `unified_ui/scripts/__init__.py`.
- Update [docs.md](docs.md) and, if it helps, add an example to `examples/`.

### Building

```bash
pip install build
python -m build      # writes the wheel and sdist to dist/
```

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%">
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/stay_with_us.svg" alt="Stay with us" width="100%">
</p>

<p align="center">
  <a href="https://discord.gg/AHPcRheFX9"><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/button/discord.svg" alt="Join the Discord" height="56"></a>&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://ko-fi.com/IleafDevelopment"><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/button/kofi.svg" alt="Support me on Ko-fi" height="56"></a>&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://github.com/Ilyuxadwa/UnifiedUI"><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/button/github.svg" alt="Leave a star on GitHub" height="56"></a>
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%">
</p>

<p align="center">
  <img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/license.svg" alt="License" width="100%">
</p>

UnifiedUI is released under the [MIT License](LICENSE). © 2026 Ilyuxadwa

The bundled fonts, Outfit and JetBrains Mono, are licensed under the SIL Open Font License (see `unified_ui/fonts/`).
