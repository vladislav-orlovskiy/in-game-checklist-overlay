# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'UnlockButtonWindow.ui'
##
## Created by: Qt User Interface Compiler version 6.12.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QSizePolicy, QToolButton, QVBoxLayout,
    QWidget)

class Ui_UnlockButtonWindow(object):
    def setupUi(self, UnlockButtonWindow):
        if not UnlockButtonWindow.objectName():
            UnlockButtonWindow.setObjectName(u"UnlockButtonWindow")
        UnlockButtonWindow.resize(24, 24)
        self.windowLayout = QVBoxLayout(UnlockButtonWindow)
        self.windowLayout.setSpacing(0)
        self.windowLayout.setObjectName(u"windowLayout")
        self.windowLayout.setContentsMargins(0, 0, 0, 0)
        self.unlockButton = QToolButton(UnlockButtonWindow)
        self.unlockButton.setObjectName(u"unlockButton")
        icon = QIcon()
        icon.addFile(u":/icons/lock-open.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        icon.addFile(u":/icons/lock-closed.svg", QSize(), QIcon.Mode.Normal, QIcon.State.On)
        self.unlockButton.setIcon(icon)
        self.unlockButton.setIconSize(QSize(14, 14))
        self.unlockButton.setCheckable(True)
        self.unlockButton.setChecked(True)
        self.unlockButton.setProperty(u"class", u"iconButton")

        self.windowLayout.addWidget(self.unlockButton)


        self.retranslateUi(UnlockButtonWindow)
    # setupUi

    def retranslateUi(self, UnlockButtonWindow):
        UnlockButtonWindow.setWindowTitle(QCoreApplication.translate("UnlockButtonWindow", u"Unlock Checklist Overlay", None))
#if QT_CONFIG(tooltip)
        self.unlockButton.setToolTip(QCoreApplication.translate("UnlockButtonWindow", u"Unlock", None))
#endif // QT_CONFIG(tooltip)
    # retranslateUi

