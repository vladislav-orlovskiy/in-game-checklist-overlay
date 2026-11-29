"""The row of checklist tabs, the + button and the inline name field."""

from uuid import UUID

from PySide6.QtCore import QPoint, Qt, Signal
from PySide6.QtGui import QActionGroup, QIcon, QKeyEvent, QWheelEvent
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLineEdit,
    QMenu,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QToolButton,
    QWidget,
)

from checklist_overlay.models import Checklist, ResetPeriod

_RESET_LABELS = {
    ResetPeriod.NONE: "None",
    ResetPeriod.DAILY: "Daily",
    ResetPeriod.WEEKLY: "Weekly",
}


class _TabNameEdit(QLineEdit):
    """Name field for a new or renamed tab. Escape cancels."""

    cancelled = Signal()

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802 (Qt override)
        if event.key() == Qt.Key.Key_Escape:
            self.cancelled.emit()
            return
        super().keyPressEvent(event)


class _TabScrollArea(QScrollArea):
    """Scrolls sideways with the mouse wheel when the tabs do not fit."""

    def wheelEvent(self, event: QWheelEvent) -> None:  # noqa: N802 (Qt override)
        bar = self.horizontalScrollBar()
        bar.setValue(bar.value() - event.angleDelta().y())


class TabStrip(QWidget):
    """Checklist tabs. Right-click a tab for rename, reset period, move and delete."""

    tabSelected = Signal(UUID)  # noqa: N815 (Qt signal name)
    addRequested = Signal(str)  # noqa: N815
    renameRequested = Signal(UUID, str)  # noqa: N815
    deleteRequested = Signal(UUID)  # noqa: N815
    moveRequested = Signal(UUID, int)  # noqa: N815
    resetPeriodRequested = Signal(UUID, object)  # noqa: N815
    uncheckAllRequested = Signal(UUID)  # noqa: N815

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._checklists: list[Checklist] = []
        self._renaming_id: UUID | None = None

        self._scroll = _TabScrollArea(self)
        self._scroll.setObjectName("tabScroll")
        self._scroll.setWidgetResizable(True)
        self._scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        self._contents = QWidget()
        self._contents.setObjectName("tabScrollContents")
        self._tabs_layout = QHBoxLayout(self._contents)
        self._tabs_layout.setContentsMargins(0, 0, 0, 0)
        self._tabs_layout.setSpacing(12)
        self._scroll.setWidget(self._contents)

        self._name_edit = _TabNameEdit(self._contents)
        self._name_edit.setObjectName("tabNameEdit")
        self._name_edit.setPlaceholderText("Tab name")
        self._name_edit.setFixedWidth(76)
        self._name_edit.hide()
        self._name_edit.returnPressed.connect(self._commit_name)
        self._name_edit.cancelled.connect(self._close_name_edit)

        self._add_button = QToolButton(self._contents)
        self._add_button.setObjectName("addTabButton")
        self._add_button.setProperty("class", "iconButton")
        self._add_button.setIcon(QIcon(":/icons/plus.svg"))
        self._add_button.setToolTip("Add tab")
        self._add_button.clicked.connect(self._start_adding)

        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(self._scroll)

    def set_tabs(self, checklists: list[Checklist], active_id: UUID | None) -> None:
        """Rebuild the buttons. ``active_id`` is ``None`` while Notes is open."""
        self._checklists = list(checklists)
        while self._tabs_layout.count():
            widget = self._tabs_layout.takeAt(0).widget()
            if widget not in (None, self._name_edit, self._add_button):
                widget.hide()
                widget.deleteLater()
        active_button = None
        buttons: list[QWidget] = [self._add_button]
        for checklist in checklists:
            button = self._make_tab_button(checklist, checklist.id == active_id)
            self._tabs_layout.addWidget(button)
            buttons.append(button)
            if checklist.id == active_id:
                active_button = button
        self._tabs_layout.addWidget(self._name_edit)
        self._tabs_layout.addWidget(self._add_button)
        self._tabs_layout.addStretch(1)
        self._fit_height(buttons)
        if active_button is not None:
            self._scroll.ensureWidgetVisible(active_button, 8, 0)

    def _fit_height(self, buttons: list[QWidget]) -> None:
        """Size the strip to its tallest button.

        Measured per button: newly added buttons are only shown on the next
        event-loop pass, so the layout's own size hint would leave them out.
        """
        for button in buttons:
            button.ensurePolished()
        height = max(button.sizeHint().height() for button in buttons)
        self._scroll.setFixedHeight(height)
        self.setFixedHeight(height)

    def _make_tab_button(self, checklist: Checklist, active: bool) -> QPushButton:
        button = QPushButton(checklist.name.upper(), self._contents)
        button.setProperty("class", "tab")
        button.setCheckable(True)
        button.setChecked(active)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        button.clicked.connect(lambda: self._on_tab_clicked(button, checklist.id))
        button.customContextMenuRequested.connect(
            lambda position: self._show_menu(button, checklist, position)
        )
        return button

    def _on_tab_clicked(self, button: QPushButton, checklist_id: UUID) -> None:
        button.setChecked(True)
        self.tabSelected.emit(checklist_id)

    # Adding and renaming ---------------------------------------------------

    def _start_adding(self) -> None:
        self._renaming_id = None
        self._open_name_edit("")

    def _start_renaming(self, checklist: Checklist) -> None:
        self._renaming_id = checklist.id
        self._open_name_edit(checklist.name)

    def _open_name_edit(self, text: str) -> None:
        self._name_edit.setText(text)
        self._name_edit.show()
        self._add_button.hide()
        self._name_edit.setFocus()
        self._name_edit.selectAll()
        self._scroll.ensureWidgetVisible(self._name_edit, 8, 0)

    def _commit_name(self) -> None:
        name = self._name_edit.text()
        renaming_id = self._renaming_id
        self._close_name_edit()
        if not name.strip():
            return
        if renaming_id is None:
            self.addRequested.emit(name)
        else:
            self.renameRequested.emit(renaming_id, name)

    def _close_name_edit(self) -> None:
        self._renaming_id = None
        self._name_edit.hide()
        self._add_button.show()

    # Context menu ----------------------------------------------------------

    def _show_menu(self, button: QPushButton, checklist: Checklist, position: QPoint) -> None:
        menu = QMenu(self)
        menu.addAction("Rename", lambda: self._start_renaming(checklist))
        reset_menu = menu.addMenu("Auto-reset")
        reset_group = QActionGroup(reset_menu)
        for period, label in _RESET_LABELS.items():
            action = reset_menu.addAction(label)
            action.setCheckable(True)
            action.setChecked(checklist.reset_period is period)
            reset_group.addAction(action)
            action.triggered.connect(
                lambda _checked=False, chosen=period: self.resetPeriodRequested.emit(
                    checklist.id, chosen
                )
            )
        menu.addAction("Uncheck all", lambda: self.uncheckAllRequested.emit(checklist.id))
        index = self._checklists.index(checklist)
        move_left = menu.addAction("Move left", lambda: self.moveRequested.emit(checklist.id, -1))
        move_left.setEnabled(index > 0)
        move_right = menu.addAction("Move right", lambda: self.moveRequested.emit(checklist.id, 1))
        move_right.setEnabled(index < len(self._checklists) - 1)
        menu.addSeparator()
        menu.addAction("Delete tab…", lambda: self.deleteRequested.emit(checklist.id))
        menu.exec(button.mapToGlobal(position))
