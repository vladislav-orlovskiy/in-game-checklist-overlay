"""Interface for loading and saving the overlay state."""

from abc import ABC, abstractmethod

from checklist_overlay.models import OverlayState


class StateStore(ABC):
    """Where the overlay keeps its state. Subclass to store it somewhere else."""

    @abstractmethod
    def load(self) -> OverlayState:
        """Return the saved state, or a fresh default state if none exists."""

    @abstractmethod
    def save(self, state: OverlayState) -> None:
        """Persist ``state``. Must not leave a half-written file behind."""
