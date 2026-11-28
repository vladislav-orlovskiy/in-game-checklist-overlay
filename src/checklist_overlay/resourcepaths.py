"""Where the bundled assets are, in a dev checkout and in a PyInstaller build."""

import sys
from pathlib import Path


def assets_dir() -> Path:
    """``assets/`` next to the frozen executable, or at the repository root."""
    frozen_root = getattr(sys, "_MEIPASS", None)
    if frozen_root is not None:
        return Path(frozen_root) / "assets"
    return Path(__file__).resolve().parents[2] / "assets"
