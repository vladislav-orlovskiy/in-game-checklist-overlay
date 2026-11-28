# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'OverlayWindow.ui'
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
from PySide6.QtWidgets import (QApplication, QFrame, QHBoxLayout, QLabel,
    QLayout, QLineEdit, QPlainTextEdit, QProgressBar,
    QPushButton, QSizePolicy, QStackedWidget, QToolButton,
    QVBoxLayout, QWidget)

from checklist_overlay.widgets.customqtwidgets.checklistview import ChecklistView
from checklist_overlay.widgets.customqtwidgets.tabstrip import TabStrip

class Ui_OverlayWindow(object):
    def setupUi(self, OverlayWindow):
        if not OverlayWindow.objectName():
            OverlayWindow.setObjectName(u"OverlayWindow")
        OverlayWindow.resize(264, 320)
        self.windowLayout = QVBoxLayout(OverlayWindow)
        self.windowLayout.setSpacing(0)
        self.windowLayout.setObjectName(u"windowLayout")
        self.windowLayout.setSizeConstraint(QLayout.SizeConstraint.SetFixedSize)
        self.windowLayout.setContentsMargins(0, 0, 0, 0)
        self.overlayPanel = QFrame(OverlayWindow)
        self.overlayPanel.setObjectName(u"overlayPanel")
        self.overlayPanel.setMinimumSize(QSize(264, 0))
        self.overlayPanel.setMaximumSize(QSize(264, 16777215))
        self.panelLayout = QVBoxLayout(self.overlayPanel)
        self.panelLayout.setSpacing(0)
        self.panelLayout.setObjectName(u"panelLayout")
        self.panelLayout.setContentsMargins(0, 0, 0, 0)
        self.tabRow = QWidget(self.overlayPanel)
        self.tabRow.setObjectName(u"tabRow")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.tabRow.sizePolicy().hasHeightForWidth())
        self.tabRow.setSizePolicy(sizePolicy)
        self.tabRowLayout = QHBoxLayout(self.tabRow)
        self.tabRowLayout.setSpacing(8)
        self.tabRowLayout.setObjectName(u"tabRowLayout")
        self.tabRowLayout.setContentsMargins(10, 0, 10, 0)
        self.gripLabel = QLabel(self.tabRow)
        self.gripLabel.setObjectName(u"gripLabel")
        self.gripLabel.setPixmap(QPixmap(u":/icons/grip.svg"))

        self.tabRowLayout.addWidget(self.gripLabel)

        self.tabStrip = TabStrip(self.tabRow)
        self.tabStrip.setObjectName(u"tabStrip")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        sizePolicy1.setHorizontalStretch(1)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.tabStrip.sizePolicy().hasHeightForWidth())
        self.tabStrip.setSizePolicy(sizePolicy1)

        self.tabRowLayout.addWidget(self.tabStrip)

        self.tabDivider = QFrame(self.tabRow)
        self.tabDivider.setObjectName(u"tabDivider")
        self.tabDivider.setMinimumSize(QSize(1, 14))
        self.tabDivider.setMaximumSize(QSize(1, 14))

        self.tabRowLayout.addWidget(self.tabDivider)

        self.notesTabButton = QPushButton(self.tabRow)
        self.notesTabButton.setObjectName(u"notesTabButton")
        self.notesTabButton.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        icon = QIcon()
        icon.addFile(u":/icons/notes.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.notesTabButton.setIcon(icon)
        self.notesTabButton.setIconSize(QSize(11, 11))
        self.notesTabButton.setCheckable(True)
        self.notesTabButton.setProperty(u"class", u"tab")

        self.tabRowLayout.addWidget(self.notesTabButton)


        self.panelLayout.addWidget(self.tabRow)

        self.metaRow = QWidget(self.overlayPanel)
        self.metaRow.setObjectName(u"metaRow")
        self.metaRowLayout = QHBoxLayout(self.metaRow)
        self.metaRowLayout.setSpacing(4)
        self.metaRowLayout.setObjectName(u"metaRowLayout")
        self.metaRowLayout.setContentsMargins(12, 4, 6, 2)
        self.progressLabel = QLabel(self.metaRow)
        self.progressLabel.setObjectName(u"progressLabel")
        self.progressLabel.setText(u"0/0")
        self.progressLabel.setProperty(u"class", u"progressCount")

        self.metaRowLayout.addWidget(self.progressLabel)

        self.metaLabel = QLabel(self.metaRow)
        self.metaLabel.setObjectName(u"metaLabel")
        sizePolicy2 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        sizePolicy2.setHorizontalStretch(1)
        sizePolicy2.setVerticalStretch(0)
        sizePolicy2.setHeightForWidth(self.metaLabel.sizePolicy().hasHeightForWidth())
        self.metaLabel.setSizePolicy(sizePolicy2)
        self.metaLabel.setProperty(u"class", u"meta")

        self.metaRowLayout.addWidget(self.metaLabel)

        self.listStyleButton = QToolButton(self.metaRow)
        self.listStyleButton.setObjectName(u"listStyleButton")
        icon1 = QIcon()
        icon1.addFile(u":/icons/list-numbered.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        icon1.addFile(u":/icons/list-bullet.svg", QSize(), QIcon.Mode.Normal, QIcon.State.On)
        self.listStyleButton.setIcon(icon1)
        self.listStyleButton.setIconSize(QSize(15, 15))
        self.listStyleButton.setCheckable(True)
        self.listStyleButton.setProperty(u"class", u"iconButton")

        self.metaRowLayout.addWidget(self.listStyleButton)

        self.lockButton = QToolButton(self.metaRow)
        self.lockButton.setObjectName(u"lockButton")
        icon2 = QIcon()
        icon2.addFile(u":/icons/lock-open.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        icon2.addFile(u":/icons/lock-closed.svg", QSize(), QIcon.Mode.Normal, QIcon.State.On)
        self.lockButton.setIcon(icon2)
        self.lockButton.setIconSize(QSize(14, 14))
        self.lockButton.setCheckable(True)
        self.lockButton.setProperty(u"class", u"iconButton")

        self.metaRowLayout.addWidget(self.lockButton)

        self.collapseButton = QToolButton(self.metaRow)
        self.collapseButton.setObjectName(u"collapseButton")
        icon3 = QIcon()
        icon3.addFile(u":/icons/chevron-up.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        icon3.addFile(u":/icons/chevron-down.svg", QSize(), QIcon.Mode.Normal, QIcon.State.On)
        self.collapseButton.setIcon(icon3)
        self.collapseButton.setIconSize(QSize(14, 14))
        self.collapseButton.setCheckable(True)
        self.collapseButton.setProperty(u"class", u"iconButton")

        self.metaRowLayout.addWidget(self.collapseButton)


        self.panelLayout.addWidget(self.metaRow)

        self.progressRow = QWidget(self.overlayPanel)
        self.progressRow.setObjectName(u"progressRow")
        self.progressRowLayout = QVBoxLayout(self.progressRow)
        self.progressRowLayout.setObjectName(u"progressRowLayout")
        self.progressRowLayout.setContentsMargins(12, 0, 12, 0)
        self.tabProgress = QProgressBar(self.progressRow)
        self.tabProgress.setObjectName(u"tabProgress")
        self.tabProgress.setMaximum(100)
        self.tabProgress.setTextVisible(False)

        self.progressRowLayout.addWidget(self.tabProgress)


        self.panelLayout.addWidget(self.progressRow)

        self.bodyStack = QStackedWidget(self.overlayPanel)
        self.bodyStack.setObjectName(u"bodyStack")
        self.checklistPage = QWidget()
        self.checklistPage.setObjectName(u"checklistPage")
        self.checklistPageLayout = QVBoxLayout(self.checklistPage)
        self.checklistPageLayout.setSpacing(0)
        self.checklistPageLayout.setObjectName(u"checklistPageLayout")
        self.checklistPageLayout.setContentsMargins(0, 0, 0, 0)
        self.emptyLabel = QLabel(self.checklistPage)
        self.emptyLabel.setObjectName(u"emptyLabel")
        self.emptyLabel.setWordWrap(True)
        self.emptyLabel.setProperty(u"class", u"emptyHint")

        self.checklistPageLayout.addWidget(self.emptyLabel)

        self.allDoneRow = QWidget(self.checklistPage)
        self.allDoneRow.setObjectName(u"allDoneRow")
        self.allDoneRowLayout = QHBoxLayout(self.allDoneRow)
        self.allDoneRowLayout.setSpacing(10)
        self.allDoneRowLayout.setObjectName(u"allDoneRowLayout")
        self.allDoneRowLayout.setContentsMargins(12, 12, 8, 8)
        self.allDoneLabel = QLabel(self.allDoneRow)
        self.allDoneLabel.setObjectName(u"allDoneLabel")
        sizePolicy2.setHeightForWidth(self.allDoneLabel.sizePolicy().hasHeightForWidth())
        self.allDoneLabel.setSizePolicy(sizePolicy2)
        self.allDoneLabel.setProperty(u"class", u"allDone")

        self.allDoneRowLayout.addWidget(self.allDoneLabel)

        self.showListButton = QToolButton(self.allDoneRow)
        self.showListButton.setObjectName(u"showListButton")
        self.showListButton.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.showListButton.setProperty(u"class", u"rowAction")

        self.allDoneRowLayout.addWidget(self.showListButton)


        self.checklistPageLayout.addWidget(self.allDoneRow)

        self.checklistView = ChecklistView(self.checklistPage)
        self.checklistView.setObjectName(u"checklistView")

        self.checklistPageLayout.addWidget(self.checklistView)

        self.addRow = QWidget(self.checklistPage)
        self.addRow.setObjectName(u"addRow")
        self.addRowLayout = QVBoxLayout(self.addRow)
        self.addRowLayout.setObjectName(u"addRowLayout")
        self.addRowLayout.setContentsMargins(8, 2, 8, 10)
        self.addObjectiveEdit = QLineEdit(self.addRow)
        self.addObjectiveEdit.setObjectName(u"addObjectiveEdit")

        self.addRowLayout.addWidget(self.addObjectiveEdit)


        self.checklistPageLayout.addWidget(self.addRow)

        self.bodyStack.addWidget(self.checklistPage)
        self.notesPage = QWidget()
        self.notesPage.setObjectName(u"notesPage")
        self.notesPageLayout = QVBoxLayout(self.notesPage)
        self.notesPageLayout.setObjectName(u"notesPageLayout")
        self.notesPageLayout.setContentsMargins(8, 4, 8, 10)
        self.notesEdit = QPlainTextEdit(self.notesPage)
        self.notesEdit.setObjectName(u"notesEdit")
        self.notesEdit.setMinimumSize(QSize(0, 200))
        self.notesEdit.setMaximumSize(QSize(16777215, 200))

        self.notesPageLayout.addWidget(self.notesEdit)

        self.bodyStack.addWidget(self.notesPage)

        self.panelLayout.addWidget(self.bodyStack)


        self.windowLayout.addWidget(self.overlayPanel)


        self.retranslateUi(OverlayWindow)
    # setupUi

    def retranslateUi(self, OverlayWindow):
        OverlayWindow.setWindowTitle(QCoreApplication.translate("OverlayWindow", u"Checklist Overlay", None))
#if QT_CONFIG(tooltip)
        self.gripLabel.setToolTip(QCoreApplication.translate("OverlayWindow", u"Drag to move. Right-click for more.", None))
#endif // QT_CONFIG(tooltip)
        self.notesTabButton.setText(QCoreApplication.translate("OverlayWindow", u"NOTES", None))
#if QT_CONFIG(tooltip)
        self.listStyleButton.setToolTip(QCoreApplication.translate("OverlayWindow", u"Switch between numbered list and bullets", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.lockButton.setToolTip(QCoreApplication.translate("OverlayWindow", u"Lock: clicks pass through to the game. Unlock from the tray icon.", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.collapseButton.setToolTip(QCoreApplication.translate("OverlayWindow", u"Collapse or expand", None))
#endif // QT_CONFIG(tooltip)
        self.emptyLabel.setText(QCoreApplication.translate("OverlayWindow", u"No objectives yet. Add the first one below.", None))
        self.allDoneLabel.setText(QCoreApplication.translate("OverlayWindow", u"All done", None))
        self.showListButton.setText(QCoreApplication.translate("OverlayWindow", u"show list", None))
        self.addObjectiveEdit.setPlaceholderText(QCoreApplication.translate("OverlayWindow", u"+ Add objective, Enter to save", None))
        self.notesEdit.setPlaceholderText(QCoreApplication.translate("OverlayWindow", u"Anything: codes, coordinates, reminders\u2026", None))
    # retranslateUi

