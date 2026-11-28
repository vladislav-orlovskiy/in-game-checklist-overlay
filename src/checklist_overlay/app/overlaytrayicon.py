"""Tray icon: the way back from locked mode, and the only way to quit."""

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon, QWidget

from checklist_overlay.core.overlaycontroller import OverlayController


class OverlayTrayIcon(QSystemTrayIcon):
    """Show or hide the overlay, unlock it, or quit."""

    def __init__(self, controller: OverlayController, window: QWidget) -> None:
        super().__init__(QIcon(":/icons/app.svg"), window)
        self._controller = controller
        self._window = window
        self.setToolTip("In-Game Checklist Overlay")

        self._menu = QMenu()
        self._toggle_action = self._menu.addAction("Hide overlay", self._toggle_window)
        self._unlock_action = self._menu.addAction("Unlock overlay", self._unlock)
        self._menu.addSeparator()
        self._menu.addAction("Quit", self._quit)
        self.setContextMenu(self._menu)

        self.activated.connect(self._on_activated)
        self._menu.aboutToShow.connect(self._refresh_menu)

    def _refresh_menu(self) -> None:
        self._toggle_action.setText("Hide overlay" if self._window.isVisible() else "Show overlay")
        self._unlock_action.setEnabled(self._controller.state.locked)

    def _on_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self._toggle_window()

    def _toggle_window(self) -> None:
        self._window.setVisible(not self._window.isVisible())

    def _unlock(self) -> None:
        self._controller.set_locked(False)
        self._window.show()

    def _quit(self) -> None:
        QApplication.quit()
