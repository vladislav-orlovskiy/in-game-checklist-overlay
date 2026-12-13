"""One objective: marker, text, and edit / delete links on hover."""

from uuid import UUID

from PySide6.QtCore import QEvent, Qt, Signal
from PySide6.QtGui import QEnterEvent, QKeyEvent, QMouseEvent
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QToolButton, QWidget

from checklist_overlay.models import ChecklistItem, ListStyle
from checklist_overlay.widgets.customqtwidgets.itemmarker import ItemMarker


class _InlineEdit(QLineEdit):
    """Line edit that reports Escape instead of swallowing it."""

    cancelled = Signal()

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802 (Qt override)
        if event.key() == Qt.Key.Key_Escape:
            self.cancelled.emit()
            return
        super().keyPressEvent(event)


class ChecklistRow(QWidget):
    """Clicking the row ticks the objective; double-click or "edit" renames it."""

    toggleRequested = Signal(UUID)  # noqa: N815 (Qt signal name)
    editRequested = Signal(UUID, str)  # noqa: N815
    deleteRequested = Signal(UUID)  # noqa: N815

    def __init__(
        self, item: ChecklistItem, number: int, list_style: ListStyle, parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self._item_id = item.id
        self._text = item.text
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self.setProperty("class", "objectiveRow")
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._marker = ItemMarker(self)
        self._marker.set_item(number, list_style, item.done)
        self._label = QLabel(item.text, self)
        self._label.setProperty("class", "objectiveText")
        self._label.setProperty("done", item.done)
        self._label.setWordWrap(True)
        self._editor = _InlineEdit(self)
        self._editor.setProperty("class", "inlineEdit")
        self._editor.hide()
        self._edit_link = self._make_link("edit", self._start_editing)
        self._delete_link = self._make_link(
            "delete", lambda: self.deleteRequested.emit(self._item_id)
        )

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 5, 12, 5)
        layout.setSpacing(10)
        layout.addWidget(self._marker)
        layout.addWidget(self._label, 1)
        layout.addWidget(self._editor, 1)
        layout.addWidget(self._edit_link)
        layout.addWidget(self._delete_link)

        self._editor.returnPressed.connect(self._finish_editing)
        self._editor.cancelled.connect(self._cancel_editing)
        self._editor.editingFinished.connect(self._finish_editing)

    def _make_link(self, text: str, slot) -> QToolButton:
        link = QToolButton(self)
        link.setText(text)
        link.setProperty("class", "rowAction")
        link.setCursor(Qt.CursorShape.PointingHandCursor)
        link.clicked.connect(slot)
        link.hide()
        return link

    # Hover and clicks ------------------------------------------------------

    def enterEvent(self, event: QEnterEvent) -> None:  # noqa: N802 (Qt override)
        self._set_hover(True)
        super().enterEvent(event)

    def leaveEvent(self, event: QEvent) -> None:  # noqa: N802 (Qt override)
        self._set_hover(False)
        super().leaveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802 (Qt override)
        is_left_click = event.button() == Qt.MouseButton.LeftButton
        if is_left_click and not self._editor.isVisible():
            self.toggleRequested.emit(self._item_id)
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:  # noqa: N802 (Qt override)
        self._start_editing()

    def _set_hover(self, hovered: bool) -> None:
        self._marker.set_hovered(hovered)
        show_links = hovered and not self._editor.isVisible()
        self._edit_link.setVisible(show_links)
        self._delete_link.setVisible(show_links)

    # Inline editing --------------------------------------------------------

    def _start_editing(self) -> None:
        self._editor.setText(self._text)
        self._label.hide()
        self._edit_link.hide()
        self._delete_link.hide()
        self._editor.show()
        self._editor.setFocus()
        self._editor.selectAll()

    def _finish_editing(self) -> None:
        if not self._editor.isVisible():
            return
        new_text = self._editor.text()
        self._close_editor()
        if new_text.strip() and new_text != self._text:
            self.editRequested.emit(self._item_id, new_text)

    def _cancel_editing(self) -> None:
        self._close_editor()

    def _close_editor(self) -> None:
        self._editor.hide()
        self._label.show()
