"""Makes the project's custom widgets available in Qt Designer.

Run Designer with this folder as the plugin path so promoted widgets render:

    PYSIDE_DESIGNER_PLUGINS=designer uv run pyside6-designer \
        src/checklist_overlay/form_sources/OverlayWindow.ui
"""

from PySide6.QtDesigner import QPyDesignerCustomWidgetCollection

from checklist_overlay.widgets.customqtwidgets.checklistview import ChecklistView
from checklist_overlay.widgets.customqtwidgets.tabstrip import TabStrip

QPyDesignerCustomWidgetCollection.registerCustomWidget(
    TabStrip, group="Checklist Overlay", tool_tip="Checklist tab strip"
)
QPyDesignerCustomWidgetCollection.registerCustomWidget(
    ChecklistView, group="Checklist Overlay", tool_tip="List of objectives"
)
