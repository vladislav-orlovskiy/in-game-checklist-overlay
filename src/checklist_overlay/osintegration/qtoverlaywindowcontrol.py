"""Window behaviour done with Qt's own window flags; works on any platform."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget

from checklist_overlay.osintegration.overlaywindowcontrol import OverlayWindowControl


class QtOverlayWindowControl(OverlayWindowControl):
    """Portable fallback until the native Windows version is written.

    Click-through uses ``Qt.WindowTransparentForInput``. Changing a window flag
    re-creates the native window, so the overlay may blink once when locking.
    Focus is not handed back to the game: that needs native calls.
    """

    def set_click_through(self, window: QWidget, enabled: bool) -> None:
        was_visible = window.isVisible()
        window.setWindowFlag(Qt.WindowType.WindowTransparentForInput, enabled)
        if was_visible:
            window.show()

    def remember_foreground_window(self) -> None:
        """Not possible with Qt alone; does nothing."""

    def restore_foreground_window(self) -> None:
        """Not possible with Qt alone; does nothing."""
