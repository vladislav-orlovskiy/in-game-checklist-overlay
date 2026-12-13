"""Drives the real overlay window offscreen, the way a user would click and type."""

import pytest
from PySide6.QtCore import QEvent, QPoint, QResource, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QWidget

from checklist_overlay.core.localmidnightresetschedule import LocalMidnightResetSchedule
from checklist_overlay.core.overlaycontroller import OverlayController
from checklist_overlay.models import ListStyle
from checklist_overlay.osintegration.overlaywindowcontrol import OverlayWindowControl
from checklist_overlay.resourcepaths import assets_dir
from checklist_overlay.storage import JsonStateStore
from checklist_overlay.widgets.customqtwidgets.checklistrow import ChecklistRow
from checklist_overlay.widgets.customqtwidgets.itemmarker import ItemMarker
from checklist_overlay.widgets.windows.overlaywindow import OverlayWindow


class RecordingWindowControl(OverlayWindowControl):
    def __init__(self) -> None:
        self.click_through_calls: list[bool] = []

    def set_click_through(self, window: QWidget, enabled: bool) -> None:
        self.click_through_calls.append(enabled)

    def remember_foreground_window(self) -> None:
        pass

    def restore_foreground_window(self) -> None:
        pass


@pytest.fixture(scope="module")
def styled_app(qapp):
    QResource.registerResource(str(assets_dir() / "resources.rcc"))
    qapp.setStyleSheet((assets_dir() / "styles" / "overlay.qss").read_text(encoding="utf-8"))
    return qapp


@pytest.fixture
def window_control():
    return RecordingWindowControl()


@pytest.fixture
def window(styled_app, tmp_path, window_control):
    controller = OverlayController(
        JsonStateStore(tmp_path / "state.json"), LocalMidnightResetSchedule()
    )
    overlay = OverlayWindow(controller, window_control)
    overlay.show()
    yield overlay
    overlay.close()
    overlay.deleteLater()


def settle() -> None:
    app = QApplication.instance()
    app.sendPostedEvents(None, QEvent.Type.DeferredDelete.value)
    app.processEvents()


def rows(window: OverlayWindow) -> list[ChecklistRow]:
    settle()
    found = window.ui.checklistView.findChildren(ChecklistRow)
    return [row for row in found if row.isVisible()]


def add_objective(window: OverlayWindow, text: str) -> None:
    window.ui.addObjectiveEdit.setText(text)
    QTest.keyClick(window.ui.addObjectiveEdit, Qt.Key.Key_Return)


def test_typing_an_objective_adds_a_row_and_clears_the_field(window):
    add_objective(window, "Craft potions")
    assert len(rows(window)) == 1
    assert window.ui.addObjectiveEdit.text() == ""
    assert window.ui.progressLabel.text() == "0/1"


def test_clicking_a_row_ticks_it(window):
    add_objective(window, "Craft potions")
    QTest.mouseClick(rows(window)[0], Qt.MouseButton.LeftButton)
    controller = window._controller
    assert controller.active_checklist().items[0].done
    assert window.ui.progressLabel.text() == "1/1"


def test_all_done_hides_the_list_until_show_list(window):
    add_objective(window, "Craft potions")
    QTest.mouseClick(rows(window)[0], Qt.MouseButton.LeftButton)
    assert window.ui.allDoneRow.isVisible()
    assert not window.ui.checklistView.isVisible()
    QTest.mouseClick(window.ui.showListButton, Qt.MouseButton.LeftButton)
    assert window.ui.checklistView.isVisible()


def test_list_style_button_switches_the_open_tab(window):
    QTest.mouseClick(window.ui.listStyleButton, Qt.MouseButton.LeftButton)
    assert window._controller.active_checklist().list_style is ListStyle.BULLET
    assert window.ui.listStyleButton.isChecked()


def test_notes_tab_shows_and_keeps_text(window):
    QTest.mouseClick(window.ui.notesTabButton, Qt.MouseButton.LeftButton)
    assert window.ui.bodyStack.currentWidget() is window.ui.notesPage
    window.ui.notesEdit.setPlainText("Guild event Saturday")
    assert window._controller.state.notes == "Guild event Saturday"
    assert not window.ui.listStyleButton.isVisible()


def test_adding_a_tab_from_the_strip(window):
    strip = window.ui.tabStrip
    strip.addRequested.emit("Event")
    settle()
    assert window._controller.active_checklist().name == "Event"
    assert window.ui.emptyLabel.isVisible()


def test_locking_turns_on_click_through_and_hides_editing(window, window_control):
    add_objective(window, "Craft potions")
    QTest.mouseClick(window.ui.lockButton, Qt.MouseButton.LeftButton)
    assert window_control.click_through_calls == [True]
    assert not window.ui.tabRow.isVisible()
    assert not window.ui.addRow.isVisible()
    window._controller.set_locked(False)
    assert window_control.click_through_calls == [True, False]


def test_pressing_the_lock_button_again_unlocks(window, window_control):
    QTest.mouseClick(window.ui.lockButton, Qt.MouseButton.LeftButton)
    settle()
    unlock_window = window._unlock_window
    lock_button = window.ui.lockButton
    assert unlock_window.isVisible()
    assert not lock_button.isVisible()
    assert unlock_window.geometry().topLeft() == lock_button.mapToGlobal(QPoint(0, 0))
    assert unlock_window.size() == lock_button.size()

    QTest.mouseClick(unlock_window.ui.unlockButton, Qt.MouseButton.LeftButton)
    settle()
    assert not window._controller.state.locked
    assert window_control.click_through_calls == [True, False]
    assert not unlock_window.isVisible()
    assert lock_button.isVisible()
    assert not lock_button.isChecked()


def test_hiding_the_locked_overlay_hides_the_unlock_button(window):
    window._controller.set_locked(True)
    settle()
    window.hide()
    assert not window._unlock_window.isVisible()
    window.show()
    settle()
    assert window._unlock_window.isVisible()


def test_collapse_hides_the_body(window):
    QTest.mouseClick(window.ui.collapseButton, Qt.MouseButton.LeftButton)
    assert window._controller.state.collapsed
    assert not window.ui.bodyStack.isVisible()


def test_stylesheet_reaches_the_item_marker(window):
    add_objective(window, "Craft potions")
    marker = rows(window)[0].findChild(ItemMarker)
    assert marker.accentColor.name() == "#e3b341"
    assert marker.textColor.name() == "#c9ccd2"
