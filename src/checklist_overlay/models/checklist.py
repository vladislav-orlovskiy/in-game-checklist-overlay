"""A checklist tab and its items."""

from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field

from checklist_overlay.models.enums import ListStyle, ResetPeriod


class ChecklistItem(BaseModel):
    """One objective in a checklist."""

    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)

    id: UUID = Field(default_factory=uuid4)
    text: str = Field(min_length=1)
    done: bool = False


class Checklist(BaseModel):
    """A user-created checklist tab, such as "Daily" or "Weekly"."""

    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)

    id: UUID = Field(default_factory=uuid4)
    name: str = Field(min_length=1)
    list_style: ListStyle = ListStyle.BULLET
    reset_period: ResetPeriod = ResetPeriod.NONE
    last_reset: datetime | None = None
    items: list[ChecklistItem] = Field(default_factory=list)
