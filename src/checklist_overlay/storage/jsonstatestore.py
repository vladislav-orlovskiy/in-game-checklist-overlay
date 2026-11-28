"""State stored as a single JSON file."""

import os
from datetime import datetime
from pathlib import Path

from pydantic import ValidationError

from checklist_overlay.models import OverlayState
from checklist_overlay.storage.statestore import StateStore


class JsonStateStore(StateStore):
    """Reads and writes ``OverlayState`` as JSON at ``path``.

    A file that cannot be read is renamed to ``<name>.broken-<timestamp>``
    rather than overwritten, so the user's lists are never silently lost.
    """

    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> OverlayState:
        if not self.path.exists():
            return OverlayState()
        try:
            return OverlayState.model_validate_json(self.path.read_bytes())
        except ValidationError:
            self._set_aside_broken_file()
            return OverlayState()

    def save(self, state: OverlayState) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = self.path.with_suffix(self.path.suffix + ".tmp")
        temporary_path.write_text(state.model_dump_json(indent=2), encoding="utf-8")
        os.replace(temporary_path, self.path)

    def _set_aside_broken_file(self) -> None:
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        self.path.rename(self.path.with_name(f"{self.path.name}.broken-{timestamp}"))
