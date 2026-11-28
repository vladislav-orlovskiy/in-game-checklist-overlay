"""Everything the overlay remembers between runs. There are no user settings."""

from typing import Literal, Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from checklist_overlay.models.checklist import Checklist
from checklist_overlay.models.enums import ListStyle, ResetPeriod


def _default_checklists() -> list[Checklist]:
    return [
        Checklist(name="Daily", list_style=ListStyle.NUMBERED, reset_period=ResetPeriod.DAILY),
        Checklist(name="Weekly", list_style=ListStyle.BULLET, reset_period=ResetPeriod.WEEKLY),
    ]


class OverlayState(BaseModel):
    """Checklists, the fixed Notes tab and where the panel was left.

    ``active_checklist_id`` is the checklist tab last opened; ``notes_open`` says
    whether the Notes tab is showing instead.
    """

    model_config = ConfigDict(validate_assignment=True)

    schema_version: Literal[1] = 1
    checklists: list[Checklist] = Field(default_factory=_default_checklists)
    notes: str = ""
    active_checklist_id: UUID | None = None
    notes_open: bool = False
    position: tuple[int, int] | None = None
    collapsed: bool = False
    locked: bool = False

    @model_validator(mode="after")
    def _active_checklist_exists(self) -> Self:
        known_ids = {checklist.id for checklist in self.checklists}
        points_at_missing_tab = (
            self.active_checklist_id is not None and self.active_checklist_id not in known_ids
        )
        if points_at_missing_tab:
            raise ValueError("active_checklist_id does not match any checklist")
        return self
