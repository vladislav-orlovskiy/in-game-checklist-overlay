from datetime import datetime, timedelta

import pytest

from checklist_overlay.core.localmidnightresetschedule import LocalMidnightResetSchedule
from checklist_overlay.core.overlaycontroller import OverlayController
from checklist_overlay.models import ListStyle, ResetPeriod
from checklist_overlay.storage import JsonStateStore


class FakeClock:
    def __init__(self, now: datetime) -> None:
        self.now = now

    def __call__(self) -> datetime:
        return self.now


@pytest.fixture
def clock():
    return FakeClock(datetime(2026, 11, 26, 12, 0))


@pytest.fixture
def store(tmp_path):
    return JsonStateStore(tmp_path / "state.json")


@pytest.fixture
def controller(qapp, store, clock):
    return OverlayController(store, LocalMidnightResetSchedule(), clock=clock)


def test_starts_on_first_checklist(controller):
    assert controller.active_checklist().name == "Daily"
    assert not controller.notes_open


def test_add_item_strips_text_and_ignores_blank(controller):
    controller.add_item("  Craft potions ")
    controller.add_item("   ")
    assert [item.text for item in controller.active_checklist().items] == ["Craft potions"]


def test_toggle_edit_and_delete_item(controller):
    item = controller.add_item("Dungeon runs")
    controller.toggle_item(item.id)
    assert item.done
    controller.edit_item(item.id, "Dungeon runs (3)")
    controller.edit_item(item.id, "")
    assert item.text == "Dungeon runs (3)"
    controller.delete_item(item.id)
    assert controller.active_checklist().items == []


def test_add_checklist_opens_it(controller):
    controller.open_notes()
    event = controller.add_checklist("Event")
    assert controller.active_checklist() is event
    assert not controller.notes_open
    assert controller.add_checklist("  ") is None


def test_delete_active_checklist_selects_neighbour_then_notes(controller):
    daily, weekly = controller.state.checklists
    controller.delete_checklist(daily.id)
    assert controller.active_checklist() is weekly
    controller.delete_checklist(weekly.id)
    assert controller.notes_open
    assert controller.state.checklists == []


def test_move_checklist_is_clamped(controller):
    daily, weekly = controller.state.checklists
    controller.move_checklist(daily.id, +5)
    assert controller.state.checklists == [weekly, daily]
    controller.move_checklist(daily.id, -5)
    assert controller.state.checklists == [daily, weekly]


def test_toggle_list_style(controller):
    assert controller.active_checklist().list_style is ListStyle.NUMBERED
    controller.toggle_list_style()
    assert controller.active_checklist().list_style is ListStyle.BULLET


def test_daily_reset_unticks_after_midnight(controller, clock):
    item = controller.add_item("Login reward")
    controller.toggle_item(item.id)
    assert not controller.apply_due_resets()
    clock.now += timedelta(hours=13)
    assert controller.apply_due_resets()
    assert not item.done


def test_reset_text(controller, clock):
    daily, weekly = controller.state.checklists
    assert controller.reset_text(daily) == "resets in 12h 0m"
    assert controller.reset_text(weekly) == "resets in 3d 12h"
    controller.set_reset_period(daily.id, ResetPeriod.NONE)
    assert controller.reset_text(daily) == "no auto-reset"


def test_state_survives_restart(controller, store, clock):
    controller.add_item("Craft potions")
    controller.set_notes("Guild event Saturday")
    controller.open_notes()
    controller.flush()
    reopened = OverlayController(store, LocalMidnightResetSchedule(), clock=clock)
    assert reopened.notes_open
    assert reopened.state.notes == "Guild event Saturday"
    assert reopened.active_checklist().items[0].text == "Craft potions"


def test_changes_emit_state_changed(controller):
    calls = []
    controller.stateChanged.connect(lambda: calls.append(1))
    controller.add_item("x")
    controller.set_collapsed(True)
    assert len(calls) == 2
