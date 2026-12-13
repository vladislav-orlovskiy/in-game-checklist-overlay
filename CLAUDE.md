# CLAUDE.md

Guidance for Claude Code and contributors working in this repository.

## Product rules (settled; don't reopen without new information)

- **Minimal and simple. No settings screen.** Every change the user makes
  happens directly on the panel: tabs, list style, lock, collapse, position.
  Don't add preferences, options dialogs or config files for users.
- **Windows 10/11 only.** Don't add Linux or macOS code paths, but don't block
  them either (see Portability).
- **Games in windowed or borderless mode only.** Exclusive fullscreen can't be
  supported without injecting into the game, which we never do: no DLL
  injection, no graphics API hooks.
- **No global hotkeys or keyboard/mouse hooks.** Anti-cheat may flag them.
  The way back from locked (click-through) mode is pressing the lock button
  again: while locked it is a separate, non-click-through window
  (`UnlockButtonWindow`) laid over its slot. The tray icon can also unlock.
  (Owner's decision, 2026-11-29, after testing on Windows.)
- **Game detection uses what Windows already provides**, and the overlay shows
  while a game is in front and hides otherwise. Which Windows signal to use is
  not decided yet. Candidates are the games Xbox Game Bar has recorded and
  `SHQueryUserNotificationState`; prototype before committing to one.
- **Focus:** ticking items must not take focus from the game
  (`Qt.WindowDoesNotAcceptFocus`, which Qt maps to `WS_EX_NOACTIVATE`). Typing
  takes focus; give it back to the game on Enter or Esc.
- The design spec is `docs/design/DESIGN.md`. Follow it; update it when the
  design changes.

## Stack

- Python 3.13, managed with **uv** (`pyproject.toml`, `uv.lock`). Use
  `uv add` / `uv run`; don't use pip or requirements files.
- **PySide6** (LGPL) for the UI, not PyQt.
- **Pydantic** for every model that is read from or written to disk.
- **PyInstaller** via `checklist-overlay.spec`, one-folder build.
- **ruff** for linting and formatting, run through **pre-commit**.
- **pytest** for tests.

## Code structure

### Extension points are abstract base classes

The user asked for interfaces in an OOP style so behaviour can be extended or
replaced. Each extension point is an `abc.ABC` subclass with abstract methods;
implementations subclass it:

| Interface | Module | Implementations |
| --- | --- | --- |
| `StateStore` | `storage/statestore.py` | `JsonStateStore` |
| `ResetSchedule` | `core/resetschedule.py` | `LocalMidnightResetSchedule` |
| `GameDetector` | `detection/gamedetector.py` | `WindowsGameDetector` (stub) |
| `OverlayWindowControl` | `osintegration/overlaywindowcontrol.py` | `QtOverlayWindowControl` (in use), `WindowsOverlayWindowControl` (stub) |

Code depends on the interface, and the concrete class is chosen in one place
at startup: `app/overlayapplication.py`.

### State flows one way

`OverlayController` (`core/overlaycontroller.py`) owns the `OverlayState`.
Every change goes through one of its methods, which emits `stateChanged` and
schedules a save. `OverlayWindow.refresh()` redraws from the state. Widgets
never edit the models directly; they emit signals that the window connects to
controller methods. New behaviour that someone may want to swap gets its own
interface the same way.

### One class per module

Name the module after the class (`JsonStateStore` → `jsonstatestore.py`).
Small private helpers may share a module with the class they serve. Closed sets
of values are enums (`models/enums.py`), not string constants.

### Qt UI (follows the qt-ui-standards plugin)

- Windows, dialogs and panels are Qt Designer `.ui` forms in `form_sources/`,
  compiled into `forms/` with the plugin's `compile-ui` skill. Never hand-edit
  generated modules.
- Reusable custom widgets are Python classes in `widgets/`, one per module.
- **One stylesheet**: `assets/styles/overlay.qss`, applied to the
  `QApplication`. Select rules by `objectName` or a `class` property. Never
  call `setStyleSheet` with a literal.
- Bundled assets go through the `compile-resources` skill
  (`--resources assets`); `assets/resources.qrc` and `assets/resources.rcc` are
  generated, never edited by hand. Forms compile with the `compile-ui` skill.
  README.md lists the equivalent manual commands.
- Custom widgets expose colours to the stylesheet as `qproperty-` properties
  (see `ItemMarker`).
- Widgets wire signals and display models. Logic (resets, storage, detection)
  lives outside the widget classes.

### Portability

Windows-only imports (`ctypes.windll`, `winreg`, `pywin32`) live only inside
the `windows*.py` implementation modules and are imported lazily, so the
package still imports, tests run and PyInstaller builds on other systems.

## Commands

```bash
uv sync
```

```bash
uv run pytest
```

```bash
uv run pre-commit run --all-files
```

```bash
uv run pyinstaller checklist-overlay.spec
```

## Working rules

- Verify before stating something works; say how you checked it. This
  repository is often edited from a Linux container, which cannot show the
  overlay over a real game. Say so when behaviour is untested on Windows.
- Keep what is verified separate from what is assumed, especially for Windows
  API behaviour.
- CI (`.github/workflows/ci.yml`) is a placeholder. The checks it will run
  are listed in the file. It runs on a self-hosted runner on the owner's Unraid
  server (`runs-on: [self-hosted, linux, unraid]`); setup, labels and the
  fork-PR safety rules are in `docs/ci/self-hosted-runner.md`. Cloud sessions
  cannot reach the GitHub Actions runner API, so runner registration and label
  changes are done by the owner.
