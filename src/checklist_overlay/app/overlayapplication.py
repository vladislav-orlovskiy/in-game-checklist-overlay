"""The QApplication subclass: resources, stylesheet and wiring of the parts."""

import sys
from pathlib import Path

from PySide6.QtCore import QFile, QIODevice, QResource, QStandardPaths, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QSystemTrayIcon

from checklist_overlay.app.overlaytrayicon import OverlayTrayIcon
from checklist_overlay.core.localmidnightresetschedule import LocalMidnightResetSchedule
from checklist_overlay.core.overlaycontroller import OverlayController
from checklist_overlay.osintegration.qtoverlaywindowcontrol import QtOverlayWindowControl
from checklist_overlay.resourcepaths import assets_dir
from checklist_overlay.storage import JsonStateStore
from checklist_overlay.widgets.windows.overlaywindow import OverlayWindow

_APP_NAME = "In-Game Checklist Overlay"
_STATE_FOLDER = "in-game-checklist-overlay"
_RESET_CHECK_INTERVAL_MS = 30_000


class OverlayApplication(QApplication):
    """Loads the resource bundle and stylesheet, then builds the overlay."""

    def __init__(self, argv: list[str]) -> None:
        super().__init__(argv)
        self.setApplicationName(_APP_NAME)
        self.setQuitOnLastWindowClosed(False)
        self._register_resources()
        self.setStyleSheet(self._read_stylesheet())
        self.setWindowIcon(QIcon(":/icons/app.svg"))

        self.controller = OverlayController(
            JsonStateStore(self._state_path()), LocalMidnightResetSchedule(), parent=self
        )
        tray_available = QSystemTrayIcon.isSystemTrayAvailable()
        self.window = OverlayWindow(
            self.controller, QtOverlayWindowControl(), can_unlock=tray_available
        )
        self.tray = OverlayTrayIcon(self.controller, self.window) if tray_available else None

        self._reset_timer = QTimer(self)
        self._reset_timer.setInterval(_RESET_CHECK_INTERVAL_MS)
        self._reset_timer.timeout.connect(self._on_reset_tick)
        self.aboutToQuit.connect(self.controller.flush)

    def start(self) -> None:
        self.controller.apply_due_resets()
        self.window.show()
        if self.tray is not None:
            self.tray.show()
        self._reset_timer.start()

    def _on_reset_tick(self) -> None:
        if not self.controller.apply_due_resets():
            self.window.refresh()

    @staticmethod
    def _register_resources() -> None:
        bundle = assets_dir() / "resources.rcc"
        if not QResource.registerResource(str(bundle)):
            raise RuntimeError(f"Could not load the resource bundle {bundle}")

    @staticmethod
    def _read_stylesheet() -> str:
        """The stylesheet from disk in a dev checkout, so edits show on restart."""
        on_disk = assets_dir() / "styles" / "overlay.qss"
        running_from_source = not getattr(sys, "frozen", False)
        if running_from_source and on_disk.exists():
            return on_disk.read_text(encoding="utf-8")
        bundled = QFile(":/styles/overlay.qss")
        bundled.open(QIODevice.OpenModeFlag.ReadOnly)
        return bytes(bundled.readAll().data()).decode("utf-8")

    @staticmethod
    def _state_path() -> Path:
        data_root = QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.GenericDataLocation
        )
        return Path(data_root) / _STATE_FOLDER / "state.json"
