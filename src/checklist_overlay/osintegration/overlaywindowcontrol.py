"""Interface for OS-level window behaviour."""

from abc import ABC, abstractmethod

from PySide6.QtWidgets import QWidget


class OverlayWindowControl(ABC):
    """Window behaviour that needs native calls. Subclass per platform."""

    @abstractmethod
    def set_click_through(self, window: QWidget, enabled: bool) -> None:
        """Let mouse clicks pass through ``window`` to the game (locked mode)."""

    @abstractmethod
    def remember_foreground_window(self) -> None:
        """Note which window (the game) is in front before the overlay takes focus."""

    @abstractmethod
    def restore_foreground_window(self) -> None:
        """Give focus back to the remembered window, e.g. after typing an objective."""
