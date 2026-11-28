"""The 18 px marker in front of an objective: a number, a dot, or a check."""

from PySide6.QtCore import Property, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPaintEvent, QPen
from PySide6.QtWidgets import QWidget

from checklist_overlay.models import ListStyle

_SIZE = 18
_CORNER_RADIUS = 4.0
_BORDER_WIDTH = 1.5
_DOT_DIAMETER = 6.0


class ItemMarker(QWidget):
    """Paints the marker for one objective. It is also the checkbox.

    Colours come from the stylesheet through ``qproperty-`` declarations, e.g.
    ``ItemMarker { qproperty-accentColor: #e3b341; }``.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedSize(_SIZE, _SIZE)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._number = 1
        self._list_style = ListStyle.NUMBERED
        self._done = False
        self._hovered = False
        self._accent_color = QColor()
        self._border_color = QColor()
        self._border_hover_color = QColor()
        self._text_color = QColor()
        self._check_color = QColor()

    def set_item(self, number: int, list_style: ListStyle, done: bool) -> None:
        self._number = number
        self._list_style = list_style
        self._done = done
        self.update()

    def set_hovered(self, hovered: bool) -> None:
        self._hovered = hovered
        self.update()

    def paintEvent(self, event: QPaintEvent) -> None:  # noqa: N802 (Qt override)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self._done:
            self._paint_done(painter)
        elif self._list_style is ListStyle.NUMBERED:
            self._paint_number(painter)
        else:
            self._paint_dot(painter)

    def _paint_done(self, painter: QPainter) -> None:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self._accent_color)
        box = QRectF(0, 0, _SIZE, _SIZE)
        if self._list_style is ListStyle.NUMBERED:
            painter.drawRoundedRect(box, _CORNER_RADIUS, _CORNER_RADIUS)
        else:
            painter.drawEllipse(box)
        check = QPainterPath(QPointF(5.2, 9.3))
        check.lineTo(QPointF(7.9, 12.0))
        check.lineTo(QPointF(12.9, 6.4))
        pen = QPen(self._check_color, 2.0)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(check)

    def _paint_number(self, painter: QPainter) -> None:
        border = self._border_hover_color if self._hovered else self._border_color
        painter.setPen(QPen(border, _BORDER_WIDTH))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        inset = _BORDER_WIDTH / 2
        painter.drawRoundedRect(
            QRectF(inset, inset, _SIZE - _BORDER_WIDTH, _SIZE - _BORDER_WIDTH),
            _CORNER_RADIUS,
            _CORNER_RADIUS,
        )
        painter.setPen(self._text_color)
        painter.setFont(self.font())
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, str(self._number))

    def _paint_dot(self, painter: QPainter) -> None:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self._text_color)
        offset = (_SIZE - _DOT_DIAMETER) / 2
        painter.drawEllipse(QRectF(offset, offset, _DOT_DIAMETER, _DOT_DIAMETER))

    # Stylesheet-settable colours ------------------------------------------

    def _get_accent(self) -> QColor:
        return self._accent_color

    def _set_accent(self, color: QColor) -> None:
        self._accent_color = QColor(color)
        self.update()

    def _get_border(self) -> QColor:
        return self._border_color

    def _set_border(self, color: QColor) -> None:
        self._border_color = QColor(color)
        self.update()

    def _get_border_hover(self) -> QColor:
        return self._border_hover_color

    def _set_border_hover(self, color: QColor) -> None:
        self._border_hover_color = QColor(color)
        self.update()

    def _get_text(self) -> QColor:
        return self._text_color

    def _set_text(self, color: QColor) -> None:
        self._text_color = QColor(color)
        self.update()

    def _get_check(self) -> QColor:
        return self._check_color

    def _set_check(self, color: QColor) -> None:
        self._check_color = QColor(color)
        self.update()

    accentColor = Property(QColor, _get_accent, _set_accent)  # noqa: N815 (Qt property name)
    borderColor = Property(QColor, _get_border, _set_border)  # noqa: N815
    borderHoverColor = Property(QColor, _get_border_hover, _set_border_hover)  # noqa: N815
    textColor = Property(QColor, _get_text, _set_text)  # noqa: N815
    checkColor = Property(QColor, _get_check, _set_check)  # noqa: N815
