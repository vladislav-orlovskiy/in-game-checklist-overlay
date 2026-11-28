"""All changes to the overlay state go through here; widgets only display it."""

from collections.abc import Callable
from datetime import datetime
from uuid import UUID

from pydantic import ValidationError
from PySide6.QtCore import QObject, QTimer, Signal

from checklist_overlay.core.resetschedule import ResetSchedule
from checklist_overlay.core.timeformat import format_remaining
from checklist_overlay.models import (
    Checklist,
    ChecklistItem,
    ListStyle,
    OverlayState,
    ResetPeriod,
)
from checklist_overlay.storage import StateStore

_SAVE_DELAY_MS = 400


class OverlayController(QObject):
    """Owns the ``OverlayState``, applies changes to it and saves it.

    Every change emits ``stateChanged``. Saving is delayed slightly so that
    typing in the Notes tab does not write the file on every key press; call
    ``flush`` before quitting.
    """

    stateChanged = Signal()  # noqa: N815 (Qt signal name)

    def __init__(
        self,
        store: StateStore,
        schedule: ResetSchedule,
        clock: Callable[[], datetime] = datetime.now,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._store = store
        self._schedule = schedule
        self._clock = clock
        self._state = store.load()
        self._save_timer = QTimer(self)
        self._save_timer.setSingleShot(True)
        self._save_timer.setInterval(_SAVE_DELAY_MS)
        self._save_timer.timeout.connect(self.flush)
        self._start_reset_tracking()
        self._select_first_checklist_if_none()

    # ------------------------------------------------------------------ reading

    @property
    def state(self) -> OverlayState:
        return self._state

    @property
    def notes_open(self) -> bool:
        return self._state.notes_open

    def active_checklist(self) -> Checklist | None:
        return self._find_checklist(self._state.active_checklist_id)

    def reset_text(self, checklist: Checklist) -> str:
        now = self._clock()
        next_reset = self._schedule.next_boundary(checklist.reset_period, now)
        if next_reset is None:
            return "no auto-reset"
        return f"resets in {format_remaining(next_reset - now)}"

    # ------------------------------------------------------------------- tabs

    def select_checklist(self, checklist_id: UUID) -> None:
        if self._find_checklist(checklist_id) is None:
            return
        self._state.active_checklist_id = checklist_id
        self._state.notes_open = False
        self._changed()

    def open_notes(self) -> None:
        self._state.notes_open = True
        self._changed()

    def add_checklist(self, name: str) -> Checklist | None:
        try:
            checklist = Checklist(name=name)
        except ValidationError:
            return None
        self._state.checklists.append(checklist)
        self._state.active_checklist_id = checklist.id
        self._state.notes_open = False
        self._changed()
        return checklist

    def rename_checklist(self, checklist_id: UUID, name: str) -> None:
        checklist = self._find_checklist(checklist_id)
        if checklist is None:
            return
        try:
            checklist.name = name
        except ValidationError:
            return
        self._changed()

    def delete_checklist(self, checklist_id: UUID) -> None:
        checklist = self._find_checklist(checklist_id)
        if checklist is None:
            return
        index = self._state.checklists.index(checklist)
        was_active = self._state.active_checklist_id == checklist_id
        if was_active:
            self._state.active_checklist_id = None
        self._state.checklists.remove(checklist)
        remaining = self._state.checklists
        if was_active and remaining:
            self._state.active_checklist_id = remaining[min(index, len(remaining) - 1)].id
        if not remaining:
            self._state.notes_open = True
        self._changed()

    def move_checklist(self, checklist_id: UUID, offset: int) -> None:
        checklist = self._find_checklist(checklist_id)
        if checklist is None:
            return
        checklists = self._state.checklists
        old_index = checklists.index(checklist)
        new_index = max(0, min(len(checklists) - 1, old_index + offset))
        if new_index == old_index:
            return
        checklists.insert(new_index, checklists.pop(old_index))
        self._changed()

    def set_reset_period(self, checklist_id: UUID, period: ResetPeriod) -> None:
        checklist = self._find_checklist(checklist_id)
        if checklist is None or checklist.reset_period is period:
            return
        checklist.reset_period = period
        checklist.last_reset = self._clock()
        self._changed()

    def uncheck_all(self, checklist_id: UUID) -> None:
        checklist = self._find_checklist(checklist_id)
        if checklist is None:
            return
        for item in checklist.items:
            item.done = False
        self._changed()

    def toggle_list_style(self) -> None:
        checklist = self.active_checklist()
        if checklist is None:
            return
        is_numbered = checklist.list_style is ListStyle.NUMBERED
        checklist.list_style = ListStyle.BULLET if is_numbered else ListStyle.NUMBERED
        self._changed()

    # ------------------------------------------------------------------ items

    def add_item(self, text: str) -> ChecklistItem | None:
        checklist = self.active_checklist()
        if checklist is None:
            return None
        try:
            item = ChecklistItem(text=text)
        except ValidationError:
            return None
        checklist.items.append(item)
        self._changed()
        return item

    def toggle_item(self, item_id: UUID) -> None:
        item = self._find_item(item_id)
        if item is None:
            return
        item.done = not item.done
        self._changed()

    def edit_item(self, item_id: UUID, text: str) -> None:
        item = self._find_item(item_id)
        if item is None:
            return
        try:
            item.text = text
        except ValidationError:
            return
        self._changed()

    def delete_item(self, item_id: UUID) -> None:
        checklist = self.active_checklist()
        item = self._find_item(item_id)
        if checklist is None or item is None:
            return
        checklist.items.remove(item)
        self._changed()

    # ---------------------------------------------------------- notes & panel

    def set_notes(self, text: str) -> None:
        if text == self._state.notes:
            return
        self._state.notes = text
        self._changed()

    def set_collapsed(self, collapsed: bool) -> None:
        self._state.collapsed = collapsed
        self._changed()

    def set_locked(self, locked: bool) -> None:
        self._state.locked = locked
        self._changed()

    def set_position(self, x: int, y: int) -> None:
        self._state.position = (x, y)
        self._changed()

    # ----------------------------------------------------------------- resets

    def apply_due_resets(self) -> bool:
        """Untick every checklist whose reset moment has passed. ``True`` if any did."""
        now = self._clock()
        any_reset = False
        for checklist in self._state.checklists:
            if not self._schedule.is_due(checklist, now):
                continue
            for item in checklist.items:
                item.done = False
            checklist.last_reset = now
            any_reset = True
        if any_reset:
            self._changed()
        return any_reset

    # ---------------------------------------------------------------- saving

    def flush(self) -> None:
        """Save now instead of waiting for the delayed save."""
        self._save_timer.stop()
        self._store.save(self._state)

    # --------------------------------------------------------------- helpers

    def _changed(self) -> None:
        self._save_timer.start()
        self.stateChanged.emit()

    def _find_checklist(self, checklist_id: UUID | None) -> Checklist | None:
        for checklist in self._state.checklists:
            if checklist.id == checklist_id:
                return checklist
        return None

    def _find_item(self, item_id: UUID) -> ChecklistItem | None:
        checklist = self.active_checklist()
        if checklist is None:
            return None
        for item in checklist.items:
            if item.id == item_id:
                return item
        return None

    def _start_reset_tracking(self) -> None:
        """Give checklists that have a reset period but no reset time a starting point."""
        now = self._clock()
        for checklist in self._state.checklists:
            has_period = checklist.reset_period is not ResetPeriod.NONE
            if has_period and checklist.last_reset is None:
                checklist.last_reset = now

    def _select_first_checklist_if_none(self) -> None:
        nothing_selected = self._state.active_checklist_id is None
        if nothing_selected and self._state.checklists:
            self._state.active_checklist_id = self._state.checklists[0].id
        if not self._state.checklists:
            self._state.notes_open = True
