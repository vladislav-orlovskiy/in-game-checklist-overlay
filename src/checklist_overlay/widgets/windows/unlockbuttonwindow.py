"""The lock button that stays clickable while the panel is click-through."""

from PySide6.QtCore import QRect, Qt, Signal
from PySide6.QtWidgets import QWidget

from checklist_overlay.forms.UnlockButtonWindow import Ui_UnlockButtonWindow


class UnlockButtonWindow(QWidget):
    """Tiny always-on-top window laid exactly over the panel's lock button.

    A locked panel lets every click through, including clicks on its own lock
    button. This separate window is not click-through, so pressing the lock
    button again unlocks. It never takes focus, so the game keeps it.
    """

    unlockRequested = Signal()  # noqa: N815 (Qt signal naming)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.ui = Ui_UnlockButtonWindow()
        self.ui.setupUi(self)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.ui.unlockButton.clicked.connect(self._on_clicked)

    def cover(self, global_rect: QRect) -> None:
        """Sit exactly over ``global_rect`` (the panel's lock button) and show."""
        self.setGeometry(global_rect)
        self.show()
        self.raise_()

    def _on_clicked(self) -> None:
        # Keep showing "locked" until the panel hides this window.
        self.ui.unlockButton.setChecked(True)
        self.unlockRequested.emit()
