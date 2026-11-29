# CLAUDE.md

Guidance for Claude Code when working on projects. Follow these conventions for every change.

## Conventions

- **Config over code:** new tunable values (names, mappings, messages, thresholds) go to `config/*.json` and are read via `utils.py`.
- **Assets are read-only data:** add new resources under the proper `assets/<type>/` folder and reference them by relative path.
- **Naming:** files and functions `snake_case`, classes `PascalCase`, constants `UPPER_SNAKE_CASE`. Config keys are descriptive and kebab- or snake-case consistently within a file.
- **Encoding:** open text/JSON files with `encoding="utf-8"`.
- **Dependencies:** when adding a library, add it to `requirements.txt` in the same change.
- **Keep it small:** prefer extending an existing module over creating new ones, but create a new feature module when a file gets a second responsibility.
- **No unrequested extras:** don't add tests, docs, or refactors that were not asked for.

## Code Layout and Commenting Style

Code is organised with **category header comments** and fixed blank-line spacing. Follow this in every script. The functions are not descibed in any way. There are no '''comments''' or -> type explanations.

### Category headers (module level)
- Group related functions/classes into categories, each introduced by a header comment in the form `# ---------- Category name ----------`.
- Use short, descriptive names in Title case (e.g. `Shared helpers`, `Dialog builders`, `UI builders`).
- Don't add per-function docstring blocks or comment every line. Header comments plus clear names are the norm.

### Blank-line spacing
- **2 empty lines between functions** (and between top-level classes).
- **3 empty lines before a category header** (between categories). The header is followed by one empty line, then the first function.
- Inside a function, use single blank lines sparingly to separate logical steps.

### Inside classes
- The same category headers are used **inside a class body**, indented one level, directly after the class line (separated from it by one empty line).
- Within a category, group related fields together with a single empty line between groups.
- **2 empty lines between categories** inside a class (not 3).
- Short trailing `#` comments explain a field's meaning or how it changes right next to it. Used only in special cases, mainly there's no comments at all.

## When Adding a New Feature

1. Create `scripts/<feature>.py` with the implementation.
2. Add any tunable data to `config/` and loader/helper code to `utils.py`.
3. Put new static resources in `assets/<type>/`.