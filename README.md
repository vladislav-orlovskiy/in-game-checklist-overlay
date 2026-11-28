# In-Game Checklist Overlay

A small, semi-transparent checklist that stays on top of your game, for the
dailies, weeklies and notes you would otherwise keep in your head.

> **Status: early boilerplate.** The project structure, design and data model
> are in place; the overlay window itself is not written yet.

![The checklist panel in the top-right corner of a game](docs/images/overlay-in-game.png)

![Numbered list, bullet list and the Notes tab](docs/images/overlay-tabs.png)

*Design mockups, not screenshots of the running app (it doesn't exist yet). The
game scene is a drawn placeholder. The images follow
[docs/design/DESIGN.md](docs/design/DESIGN.md).*

## What it will do

- A 264 px panel pinned over the game, dark and semi-transparent.
- Checklist tabs (Daily and Weekly to start, add your own), each shown as a
  numbered list or bullet points, switchable from the panel.
- A fixed **Notes** tab for plain text.
- Optional automatic reset per tab: daily or weekly.
- Ticking items does not take focus from the game. Typing a new objective does,
  and focus goes back to the game when you press Enter.
- Shows itself when a game is in front and hides when you switch away, using
  game detection that Windows already provides (planned, not yet prototyped).
- **No settings.** Everything is changed directly on the panel.

The design is described in [docs/design/DESIGN.md](docs/design/DESIGN.md).

## Supported platforms

**Windows 10 and 11 only.** Overlays on Linux (especially Wayland) and macOS
need a lot of platform-specific work, so they are out of scope. Nothing in the
build setup is Windows-specific, so this could change later.

Games must run in **windowed** or **borderless windowed** mode. In exclusive
fullscreen the game takes over the display and no normal window can appear on
top of it. The overlay does not inject anything into games.

## Development

### Requirements

- Windows 10 or 11 to run the overlay. Tests and linting also run on Linux and macOS.
- [uv](https://docs.astral.sh/uv/getting-started/installation/). It installs
  the right Python (3.13) and all dependencies for you.
- Git.

### First-time setup

```bash
git clone https://github.com/vladislav-orlovskiy/in-game-checklist-overlay.git
```

```bash
cd in-game-checklist-overlay
```

```bash
uv sync
```

```bash
uv run pre-commit install
```

`uv sync` creates `.venv` with the app and development dependencies.
`pre-commit install` runs the formatting and lint checks on every commit.

### Everyday commands

Run the app:

```bash
uv run checklist-overlay
```

Run the tests:

```bash
uv run pytest
```

Run all pre-commit checks on every file:

```bash
uv run pre-commit run --all-files
```

Add a dependency (use `--dev` for development-only tools):

```bash
uv add <package>
```

### Building the executable

```bash
uv run pyinstaller checklist-overlay.spec
```

The result is in `dist/ChecklistOverlay/`; run `ChecklistOverlay.exe` from
there. PyInstaller builds for the system it runs on, so build on Windows to get
a Windows executable.

### Project layout

```
src/checklist_overlay/
    models/          data model (Pydantic): checklists, items, overlay state
    storage/         StateStore interface and its JSON implementation
    detection/       GameDetector interface and the Windows implementation
    osintegration/   OverlayWindowControl interface: click-through, focus hand-back
assets/
    icons/           SVG icons
    styles/          overlay.qss, the single application stylesheet
docs/design/         design spec
tests/               pytest tests
checklist-overlay.spec   PyInstaller build
```

Extension points are abstract base classes (`StateStore`, `GameDetector`,
`OverlayWindowControl`). Subclass one to swap in a different behaviour.

## License

GPL-3.0. See [LICENSE](LICENSE).
