"""Game detection using signals Windows already provides."""

from checklist_overlay.detection.gamedetector import GameDetector


class WindowsGameDetector(GameDetector):
    """Not implemented yet.

    Candidates to prototype (none verified on a real system yet):
    the games Xbox Game Bar has recorded, and SHQueryUserNotificationState,
    which reports QUNS_BUSY while a full-screen app runs. Windows-only
    imports (ctypes.windll, winreg) must stay inside this module so the
    package still imports on other platforms.
    """

    def is_game_in_foreground(self) -> bool:
        raise NotImplementedError("Windows game detection is not implemented yet")
