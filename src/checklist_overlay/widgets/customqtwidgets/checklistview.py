"""The list of objectives for the open checklist tab."""

from uuid import UUID

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QVBoxLayout, QWidget

from checklist_overlay.models import Checklist
from checklist_overlay.widgets.customqtwidgets.checklistrow import ChecklistRow


class ChecklistView(QWidget):
    """Builds one ``ChecklistRow`` per objective and forwards their requests."""

    toggleRequested = Signal(UUID)  # noqa: N815 (Qt signal name)
    editRequested = Signal(UUID, str)  # noqa: N815
    deleteRequested = Signal(UUID)  # noqa: N815

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 4, 0, 4)
        self._layout.setSpacing(0)

    def show_checklist(self, checklist: Checklist, include_done: bool = True) -> None:
        """Replace the rows with ``checklist``'s objectives.

        Numbers stay those of the full list even when done items are hidden.
        """
        self._clear()
        for number, item in enumerate(checklist.items, start=1):
            if item.done and not include_done:
                continue
            row = ChecklistRow(item, number, checklist.list_style, self)
            row.toggleRequested.connect(self.toggleRequested)
            row.editRequested.connect(self.editRequested)
            row.deleteRequested.connect(self.deleteRequested)
            self._layout.addWidget(row)

    def _clear(self) -> None:
        while self._layout.count():
            widget = self._layout.takeAt(0).widget()
            if widget is not None:
                widget.hide()
                widget.deleteLater()
