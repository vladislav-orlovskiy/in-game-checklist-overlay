from uuid import uuid4

import pytest
from pydantic import ValidationError

from checklist_overlay.models import Checklist, ChecklistItem, ListStyle, OverlayState


def test_default_state_has_daily_and_weekly_tabs():
    state = OverlayState()
    names = [checklist.name for checklist in state.checklists]
    assert names == ["Daily", "Weekly"]
    assert state.checklists[0].list_style is ListStyle.NUMBERED


def test_item_text_is_stripped_and_must_not_be_empty():
    assert ChecklistItem(text="  Craft potions  ").text == "Craft potions"
    with pytest.raises(ValidationError):
        ChecklistItem(text="   ")


def test_active_checklist_must_exist():
    with pytest.raises(ValidationError):
        OverlayState(checklists=[Checklist(name="Daily")], active_checklist_id=uuid4())
