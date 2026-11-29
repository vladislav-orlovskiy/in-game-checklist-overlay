"""The overlay panel window: shows the controller's state and forwards input."""

from uuid import UUID

from PySide6.QtCore import QEvent, QObject, QPoint, QRect, Qt, QTimer
from PySide6.QtGui import QGuiApplication, QHideEvent, QMouseEvent, QMoveEvent, QShowEvent
from PySide6.QtWidgets import QApplication, QMenu, QMessageBox, QSizePolicy, QWidget

from checklist_overlay.core.overlaycontroller import OverlayController
from checklist_overlay.forms.OverlayWindow import Ui_OverlayWindow
from checklist_overlay.models import Checklist, ListStyle
from checklist_overlay.osintegration.overlaywindowcontrol import OverlayWindowControl
from checklist_overlay.widgets.restyle import set_style_property
from checklist_overlay.widgets.windows.unlockbuttonwindow import UnlockButtonWindow

_SCREEN_MARGIN = 24
_POSITION_SAVE_DELAY_MS = 300


class OverlayWindow(QWidget):
    """Frameless, translucent, always-on-top window holding the checklist panel."""

    def __init__(
        self,
        controller: OverlayController,
        window_control: OverlayWindowControl,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.ui = Ui_OverlayWindow()
        self.ui.setupUi(self)
        self._controller = controller
        self._window_control = window_control
        self._applied_click_through = False
        self._showing_completed_list = False
        self._drag_offset: QPoint | None = None

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

        self._position_timer = QTimer(self)
        self._position_timer.setSingleShot(True)
        self._position_timer.setInterval(_POSITION_SAVE_DELAY_MS)
        self._position_timer.timeout.connect(self._save_position)

        # While locked the panel is click-through, so the lock button is hidden
        # (keeping its space) and this separate window takes clicks in its place.
        self._unlock_window = UnlockButtonWindow(self)
        self._unlock_window.unlockRequested.connect(lambda: controller.set_locked(False))
        lock_policy = self.ui.lockButton.sizePolicy()
        lock_policy.setRetainSizeWhenHidden(True)
        self.ui.lockButton.setSizePolicy(lock_policy)

        self._connect_signals()
        self._place_initially()
        self.refresh()

    # Wiring ----------------------------------------------------------------

    def _connect_signals(self) -> None:
        ui = self.ui
        controller = self._controller
        controller.stateChanged.connect(self.refresh)

        ui.tabStrip.tabSelected.connect(self._select_checklist)
        ui.tabStrip.addRequested.connect(controller.add_checklist)
        ui.tabStrip.renameRequested.connect(controller.rename_checklist)
        ui.tabStrip.deleteRequested.connect(self._confirm_delete_checklist)
        ui.tabStrip.moveRequested.connect(controller.move_checklist)
        ui.tabStrip.resetPeriodRequested.connect(controller.set_reset_period)
        ui.tabStrip.uncheckAllRequested.connect(controller.uncheck_all)
        ui.notesTabButton.clicked.connect(controller.open_notes)

        ui.listStyleButton.clicked.connect(controller.toggle_list_style)
        ui.lockButton.clicked.connect(controller.set_locked)
        ui.collapseButton.clicked.connect(controller.set_collapsed)
        ui.showListButton.clicked.connect(self._show_completed_list)

        ui.checklistView.toggleRequested.connect(controller.toggle_item)
        ui.checklistView.editRequested.connect(controller.edit_item)
        ui.checklistView.deleteRequested.connect(controller.delete_item)
        ui.addObjectiveEdit.returnPressed.connect(self._add_objective)
        ui.notesEdit.textChanged.connect(lambda: controller.set_notes(ui.notesEdit.toPlainText()))

        ui.gripLabel.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        ui.gripLabel.customContextMenuRequested.connect(self._show_grip_menu)
        for drag_handle in (ui.gripLabel, ui.tabRow, ui.metaRow):
            drag_handle.installEventFilter(self)

    # Showing the state -----------------------------------------------------

    def refresh(self) -> None:
        """Bring every widget in line with the controller's state."""
        state = self._controller.state
        checklist = self._controller.active_checklist()
        notes_open = self._controller.notes_open or checklist is None
        ui = self.ui

        set_style_property(ui.overlayPanel, "locked", state.locked)
        ui.tabRow.setVisible(not state.locked)
        ui.tabStrip.set_tabs(state.checklists, None if notes_open else checklist.id)
        ui.notesTabButton.setChecked(notes_open)

        ui.listStyleButton.setVisible(not notes_open and not state.locked)
        ui.collapseButton.setVisible(not state.locked)
        ui.collapseButton.setChecked(state.collapsed)
        ui.lockButton.setChecked(state.locked)
        ui.lockButton.setVisible(not state.locked)

        if notes_open:
            self._show_notes(state.notes, state.collapsed)
        else:
            self._show_checklist(checklist, state.collapsed, state.locked)
        ui.bodyStack.setVisible(not state.collapsed)

        self._apply_click_through(state.locked)
        self.adjustSize()
        self._sync_unlock_window()
        # The layout settles after the resize is processed; place it again then.
        QTimer.singleShot(0, self._sync_unlock_window)

    def _show_notes(self, notes: str, collapsed: bool) -> None:
        ui = self.ui
        ui.progressLabel.hide()
        ui.progressRow.hide()
        ui.metaLabel.setText("Notes" if collapsed else "Plain text · saved automatically")
        self._show_page(ui.notesPage)
        if ui.notesEdit.toPlainText() != notes:
            ui.notesEdit.setPlainText(notes)

    def _show_checklist(self, checklist: Checklist, collapsed: bool, locked: bool) -> None:
        ui = self.ui
        done_count = sum(1 for item in checklist.items if item.done)
        total = len(checklist.items)
        all_done = total > 0 and done_count == total

        ui.progressLabel.show()
        ui.progressLabel.setText(f"{done_count}/{total}")
        ui.listStyleButton.setChecked(checklist.list_style is ListStyle.BULLET)
        ui.metaLabel.setText(self._meta_text(checklist, collapsed, locked))
        ui.progressRow.setVisible(not collapsed and total > 0)
        ui.tabProgress.setValue(round(100 * done_count / total) if total else 0)

        self._show_page(ui.checklistPage)
        hide_list = all_done and not self._showing_completed_list
        ui.emptyLabel.setVisible(total == 0)
        ui.allDoneRow.setVisible(hide_list)
        ui.allDoneLabel.setText(f"All {checklist.name.lower()} done")
        ui.checklistView.setVisible(total > 0 and not hide_list)
        ui.checklistView.show_checklist(checklist, include_done=not locked)
        ui.addRow.setVisible(not locked)

    def _show_page(self, page: QWidget) -> None:
        """Switch pages and size the stack to the visible page, not the tallest one."""
        stack = self.ui.bodyStack
        for index in range(stack.count()):
            other = stack.widget(index)
            policy = QSizePolicy.Policy.Preferred if other is page else QSizePolicy.Policy.Ignored
            other.setSizePolicy(policy, policy)
        stack.setCurrentWidget(page)

    def _meta_text(self, checklist: Checklist, collapsed: bool, locked: bool) -> str:
        if collapsed or locked:
            open_items = [item for item in checklist.items if not item.done]
            name = checklist.name
            return f"{name} · next: {open_items[0].text}" if open_items else f"{name} · all done"
        return f"· {self._controller.reset_text(checklist)}"

    def _apply_click_through(self, locked: bool) -> None:
        if locked == self._applied_click_through:
            return
        self._applied_click_through = locked
        self._window_control.set_click_through(self, locked)

    def _sync_unlock_window(self) -> None:
        """Show the unlock button over the lock button while locked and visible."""
        if not (self._controller.state.locked and self.isVisible()):
            self._unlock_window.hide()
            return
        button = self.ui.lockButton
        self._unlock_window.cover(QRect(button.mapToGlobal(QPoint(0, 0)), button.size()))

    def showEvent(self, event: QShowEvent) -> None:  # noqa: N802 (Qt override)
        super().showEvent(event)
        self._sync_unlock_window()

    def hideEvent(self, event: QHideEvent) -> None:  # noqa: N802 (Qt override)
        super().hideEvent(event)
        self._unlock_window.hide()

    # User actions ----------------------------------------------------------

    def _select_checklist(self, checklist_id: UUID) -> None:
        self._showing_completed_list = False
        self._controller.select_checklist(checklist_id)

    def _show_completed_list(self) -> None:
        self._showing_completed_list = True
        self.refresh()

    def _add_objective(self) -> None:
        if self._controller.add_item(self.ui.addObjectiveEdit.text()) is not None:
            self.ui.addObjectiveEdit.clear()

    def _confirm_delete_checklist(self, checklist_id: UUID) -> None:
        names = {checklist.id: checklist.name for checklist in self._controller.state.checklists}
        answer = QMessageBox.question(
            self,
            "Delete tab",
            f"Delete the tab “{names.get(checklist_id, '')}” and all its objectives?",
        )
        if answer == QMessageBox.StandardButton.Yes:
            self._controller.delete_checklist(checklist_id)

    def _show_grip_menu(self, position: QPoint) -> None:
        menu = QMenu(self)
        menu.addAction("Hide overlay", self.hide)
        menu.addAction("Quit", QApplication.quit)
        menu.exec(self.ui.gripLabel.mapToGlobal(position))

    # Position and dragging -------------------------------------------------

    def _place_initially(self) -> None:
        position = self._controller.state.position
        if position is not None:
            self.move(*position)
            return
        screen = QGuiApplication.primaryScreen()
        if screen is None:
            return
        area = screen.availableGeometry()
        self.adjustSize()
        self.move(area.right() - self.width() - _SCREEN_MARGIN, area.top() + _SCREEN_MARGIN)

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:  # noqa: N802 (Qt override)
        if not isinstance(event, QMouseEvent):
            return super().eventFilter(watched, event)
        if event.type() == QEvent.Type.MouseButtonPress:
            if event.button() == Qt.MouseButton.LeftButton:
                self._drag_offset = event.globalPosition().toPoint() - self.pos()
                return True
        elif event.type() == QEvent.Type.MouseMove and self._drag_offset is not None:
            self.move(event.globalPosition().toPoint() - self._drag_offset)
            return True
        elif event.type() == QEvent.Type.MouseButtonRelease:
            self._drag_offset = None
        return super().eventFilter(watched, event)

    def moveEvent(self, event: QMoveEvent) -> None:  # noqa: N802 (Qt override)
        self._position_timer.start()
        super().moveEvent(event)

    def _save_position(self) -> None:
        position = (self.x(), self.y())
        if position != self._controller.state.position:
            self._controller.set_position(*position)
