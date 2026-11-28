"""Windows implementation of the native window calls."""

from PySide6.QtWidgets import QWidget

from checklist_overlay.osintegration.overlaywindowcontrol import OverlayWindowControl


class WindowsOverlayWindowControl(OverlayWindowControl):
    """Not implemented yet.

    Planned: toggle the WS_EX_TRANSPARENT window style for click-through, and
    GetForegroundWindow / SetForegroundWindow to hand focus back to the game.
    Windows-only imports stay inside this module.
    """

    def set_click_through(self, window: QWidget, enabled: bool) -> None:
        raise NotImplementedError

    def remember_foreground_window(self) -> None:
        raise NotImplementedError

    def restore_foreground_window(self) -> None:
        raise NotImplementedError
