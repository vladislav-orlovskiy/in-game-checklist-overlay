# In-Game Checklist Overlay

A small, semi-transparent checklist that stays on top of your game, for the
dailies, weeklies and notes you would otherwise keep in your head.

> **Status: first working version, not yet tested on Windows.** The panel,
> tabs, lists, Notes, resets, saving and tray icon work. Handing focus back to
> the game and automatic show/hide on game detection are not done yet.

![The checklist panel in the top-right corner of a game](docs/images/overlay-in-game.png)

![Numbered list, bullet list and the Notes tab](docs/images/overlay-tabs.png)

*Captured from the running app (rendered offscreen on Linux with the Inter
font; on Windows it falls back to Segoe UI if Inter is not installed). The game
scene behind the panel is a drawn placeholder.*

## What it does

- A 264 px panel pinned over the game, dark and semi-transparent.
- Checklist tabs (Daily and Weekly to start, add your own), each shown as a
  numbered list or bullet points, switchable from the panel.
- A fixed **Notes** tab for plain text.
- Optional automatic reset per tab: daily at local midnight, weekly at
  midnight on Monday (right-click a tab).
- Lock mode: clicks pass through the panel to the game, except on the lock
  button: press it again to unlock. The tray icon can also unlock, and shows,
  hides and quits the overlay.
- **No settings.** Everything is changed directly on the panel.

Planned, not built yet:

- Ticking items without taking focus from the game, and handing focus back
  after typing (needs native Windows calls).
- Showing itself when a game is in front and hiding when you switch away,
  using game detection that Windows already provides.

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

### After changing a form, an icon or the stylesheet

Forms (`src/checklist_overlay/form_sources/*.ui`) compile to
`src/checklist_overlay/forms/*.py`, and everything in `assets/` compiles into
`assets/resources.rcc`. Both outputs are committed; never edit them by hand.

With Claude Code and the `qt-ui-standards` plugin, run `/qt-compile-ui` and
`/qt-compile-resources`. By hand, the equivalent commands are:

```bash
uv run pyside6-uic --no-autoconnection src/checklist_overlay/form_sources/OverlayWindow.ui -o src/checklist_overlay/forms/OverlayWindow.py
```

Then delete the `import resources_rc` line from the generated file.

```bash
uv run pyside6-rcc assets/resources.qrc -o assets/resources.rcc --binary --compress 9 --compress-algo zlib --threshold 0
```

`assets/resources.qrc` lists every file under `assets/`; add new files to it
(or regenerate it with the plugin) before compiling.

In a dev checkout the stylesheet is read straight from
`assets/styles/overlay.qss`, so style edits show on the next start without
recompiling. The built executable uses the copy in the bundle.

To open the form in Qt Designer with the custom widgets:

```bash
PYSIDE_DESIGNER_PLUGINS=designer uv run pyside6-designer src/checklist_overlay/form_sources/OverlayWindow.ui
```

### Building the executable

```bash
uv run pyinstaller checklist-overlay.spec
```

The result is in `dist/ChecklistOverlay/`; run `ChecklistOverlay.exe` from
there. PyInstaller builds for the system it runs on, so build on Windows to get
a Windows executable.

### CI and forks

CI runs only on the maintainer's **self-hosted** runner
(`runs-on: [self-hosted, linux, unraid]`), not on GitHub-hosted runners. Setup
is in [docs/ci/self-hosted-runner.md](docs/ci/self-hosted-runner.md).

If you fork this repository, its CI jobs will wait in the queue forever, because
your fork has no runner with those labels. Either:

- **run your own self-hosted runner** with the label `unraid` (or any label you
  then put in `runs-on`), following the same guide; or
- **switch to GitHub-hosted runners** by changing `runs-on` in
  `.github/workflows/ci.yml`, for example to `windows-latest` or
  `ubuntu-latest`. On Linux, the tests need `QT_QPA_PLATFORM=offscreen`.

Pull requests from forks to this repository do not run CI automatically; the
maintainer runs the checks.

### Project layout

```
src/checklist_overlay/
    app/             QApplication subclass (start-up wiring) and the tray icon
    core/            OverlayController (all state changes), reset schedules
    models/          data model (Pydantic): checklists, items, overlay state
    storage/         StateStore interface and its JSON implementation
    detection/       GameDetector interface and the Windows implementation (stub)
    osintegration/   OverlayWindowControl interface; Qt version and Windows stub
    widgets/
        customqtwidgets/  TabStrip, ChecklistView, ChecklistRow, ItemMarker
        windows/          OverlayWindow
    form_sources/    Qt Designer .ui files
    forms/           generated from form_sources/ (do not edit)
assets/
    icons/           SVG icons
    styles/          overlay.qss, the single application stylesheet
    resources.qrc    list of bundled files (generated)
    resources.rcc    compiled bundle (generated)
designer/            registers the custom widgets with Qt Designer
docs/design/         design spec
tests/               pytest tests, including offscreen window tests
checklist-overlay.spec   PyInstaller build
```

Extension points are abstract base classes (`StateStore`, `ResetSchedule`,
`GameDetector`, `OverlayWindowControl`). Subclass one to swap in a different
behaviour.

Your lists are saved to `state.json` in the per-user data folder
(`%LOCALAPPDATA%\in-game-checklist-overlay\` on Windows).

## License

GPL-3.0. See [LICENSE](LICENSE).
