<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/unified_ui/banner.svg" alt="UnifiedUI — one modern look for every Python app built with Flet" width="100%"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/about.svg" alt="About" width="100%"></a>
</p>

UnifiedUI is a small UI layer on top of [Flet](https://flet.dev). It gives every app the same look and structure: a top bar with a title and buttons, a scrollable body, a version footer, a settings dialog and switchable themes. All widgets come pre-styled from the current theme and scale with the window size, so you only describe *what* goes on the screen.

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/unified_ui/uui_1.jpg" alt="Cross-platform" width="32%"></a>&nbsp;
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/unified_ui/uui_2.jpg" alt="Themes" width="32%"></a>&nbsp;
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/project/unified_ui/uui_3.jpg" alt="Features" width="32%"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/features.svg" alt="Features" width="100%"></a>
</p>

- **Ready app shell** — top bar with title, logo and custom buttons, scrollable body and version footer.
- **Themed widgets** — buttons, text, inputs, dropdowns, sliders, switches, progress, tables and dialogs in one call.
- **9 built-in themes** — Dark, Light, Midnight, Emerald, Amethyst, Graphite, Deep Ocean, Desert, Limy; add your own with a JSON file.
- **Settings dialog** — dropdowns, toggles, text, sliders and folder pickers, saved and loaded automatically.
- **Responsive sizing** — sizes in percent of the work area, scaled with the window. On phones the app stays clear of the status bar and notches, and `tools.grid` puts fewer, wider cells in a row. On desktop, phone, tablet and square window shapes let you try mobile layouts.
- **Loading screen** — every app starts on one while your start callback runs and its sounds load.
- **Multiple pages** — register pages and navigate between them.
- **Storage** — simple async `save` / `load` / `delete`.
- **Sounds** — widgets play built-in UI sounds, and a sound controller loads every file in `assets/sounds/` by itself, with a master volume in settings.
- **Icons by name** — map names to Flet icons in `config/icons.json` and use `icon("save")`.
- **Logger** — colored log dialog with copy.
- **User content paths** — `user_path` / `user_copy` keep files the user adds next to the `.exe` of a packed app.
- **Cross-platform** — desktop, web and mobile through Flet.

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/documentation.svg" alt="Documentation" width="100%"></a>
</p>

- **[Documentation website](https://ilyuxadwa.github.io/UnifiedUI/)** — pick the library version at the top right.
- **[docs.md](docs.md)** — the same reference inside the repository.

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/installation.svg" alt="Installation" width="100%"></a>
</p>

Requires **Python 3.14+**. UnifiedUI is installed from its GitHub releases; [Flet](https://flet.dev) and the other dependencies are installed with it.

1. Open the **[latest release](https://github.com/Ilyuxadwa/UnifiedUI/releases/latest)** and copy the link of the `.whl` file under **Assets**.
2. Install it with pip:

```bash
pip install https://github.com/Ilyuxadwa/UnifiedUI/releases/download/v<version>/unified_ui-<version>-py3-none-any.whl
```

To use it in your own project, add the same link to its `requirements.txt`:

```
unified-ui @ https://github.com/Ilyuxadwa/UnifiedUI/releases/download/v<version>/unified_ui-<version>-py3-none-any.whl
```

### Quick start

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

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/developers_guide.svg" alt="Developers Guide" width="100%"></a>
</p>

Want to add a widget, a theme or fix a bug? Contributions are welcome.

### Setup

Requires **Python 3.14+** and **Git**.

1. **Fork** this repository on GitHub (the **Fork** button at the top right).
2. Clone your fork and install it in editable mode:

```bash
git clone https://github.com/<your-username>/UnifiedUI.git
cd UnifiedUI
pip install -e .
```

Editable mode means changes in `unified_ui/scripts/` are picked up without reinstalling.

3. Run an example to check your setup:

```bash
python examples/basic.py
```

### Making a change

1. Create a branch for your change:

```bash
git checkout -b my-change
```

2. Make your changes and try them with the examples in `examples/`.
3. Commit and push them to your fork:

```bash
git add .
git commit -m "Add a date picker widget"
git push origin my-change
```

4. On GitHub, open a **pull request** from your branch to `main` of [Ilyuxadwa/UnifiedUI](https://github.com/Ilyuxadwa/UnifiedUI). Describe what you changed and why, and add a screenshot if the look changed.

### Repository layout

```
UnifiedUI/
├── unified_ui/
│   ├── scripts/        # package source (installed as `unified_ui`)
│   │   ├── __init__.py # public API: App, Settings, tools, get_theme, available_themes, icon, icon_names
│   │   ├── app.py      # App class: window, top bar, loading screen, pages, storage, dialogs
│   │   ├── tools.py    # themed widgets (buttons, text, inputs, table, ...)
│   │   ├── settings.py # Settings, categories and field types
│   │   ├── theme.py    # theme loading and Flet theme styling
│   │   ├── paths.py    # user_path and user_copy
│   │   ├── logger.py   # Logger
│   │   ├── audio.py    # AudioController and master volume
│   │   ├── ui_sounds.py # built-in UI sounds
│   │   ├── icons.py    # icon and icon_names
│   │   └── utils.py    # config loading and shared helpers
│   ├── config/         # package config (paths.json)
│   ├── sounds/         # UI sound files
│   ├── themes/         # theme JSON files
│   └── fonts/          # Outfit and JetBrains Mono
├── examples/           # runnable examples
├── docs.md             # full documentation
└── pyproject.toml      # package info and dependencies
```

### Adding features

- **New widget** — add a function to `tools.py` that takes `app` first and reads its colors from `app.theme`, so it follows the active theme and scaling like the other widgets.
- **New theme** — drop a JSON file into `unified_ui/themes/` (see [Adding a theme](docs.md#adding-a-theme)). It is picked up automatically.
- **New settings field** — add the field type in `settings.py` next to the existing `add_*` methods.
- **New `App` option** — add a chainable `set_*` method to `app.py` that returns `self`.
- **Public API** — export anything new from `unified_ui/scripts/__init__.py`.
- Describe new public names in your pull request so they can be added to the documentation. If it helps, add an example to `examples/`.

### Building

To check that the package builds:

```bash
pip install build
python -m build      # writes the wheel and sdist to dist/
```

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/stay_with_us.svg" alt="Stay with us" width="100%"></a>
</p>

<p align="center">
  <a href="https://discord.gg/AHPcRheFX9"><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/button/discord.svg" alt="Join the Discord" height="56"></a>&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://ko-fi.com/IleafDevelopment"><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/button/kofi.svg" alt="Support me on Ko-fi" height="56"></a>&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://github.com/Ilyuxadwa/UnifiedUI"><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/button/github.svg" alt="Leave a star on GitHub" height="56"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/divider.svg" alt="" width="100%"></a>
</p>

<p align="center">
  <a><img src="https://ilyuxadwa.github.io/Pages-Design-Assets/repositories_assets/section/license.svg" alt="License" width="100%"></a>
</p>

UnifiedUI is released under the [MIT License](LICENSE). © 2026 Ilyuxadwa

The bundled fonts, Outfit and JetBrains Mono, are licensed under the SIL Open Font License (see `unified_ui/fonts/`).
