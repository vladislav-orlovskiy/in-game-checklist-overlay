"""Entry point: ``python -m checklist_overlay`` or the ``checklist-overlay`` script."""

import sys

from checklist_overlay.app.overlayapplication import OverlayApplication


def main() -> int:
    app = OverlayApplication(sys.argv)
    app.start()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
