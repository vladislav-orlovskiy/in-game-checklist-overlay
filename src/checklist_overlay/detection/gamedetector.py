"""Interface for game detection."""

from abc import ABC, abstractmethod


class GameDetector(ABC):
    """Tells the overlay whether a game is the foreground window.

    The overlay polls this and shows itself while it returns ``True``.
    Subclass it to use a different detection source.
    """

    @abstractmethod
    def is_game_in_foreground(self) -> bool:
        """Return ``True`` when the foreground window belongs to a game."""
