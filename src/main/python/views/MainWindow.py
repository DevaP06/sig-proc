"""
MainWindow.py
Created November 7, 2020

Primary window of the application
"""
import sys

from PyQt5 import QtCore, QtGui, QtWidgets

from views.EditorWidget import Editor
from model.Lead import LeadId
import QtWrapper as Qt


class MainWindow(QtWidgets.QMainWindow):

    def __init__(self):
        super().__init__()

        self.applyDarkMode()
        self.buildUI()

    def applyDarkMode(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
                color: #e0e0e0;
            }
            QWidget {
                background-color: #1e1e1e;
                color: #e0e0e0;
                font-family: 'Segoe UI', sans-serif;
            }
            QMenuBar {
                background-color: #252526;
                color: #e0e0e0;
                border-bottom: 1px solid #333333;
            }
            QMenuBar::item:selected {
                background-color: #3e3e3e;
            }
            QMenu {
                background-color: #252526;
                color: #e0e0e0;
                border: 1px solid #454545;
            }
            QMenu::item:selected {
                background-color: #094771;
            }
            QToolBar {
                background-color: #2d2d2d;
                border-bottom: 1px solid #454545;
            }
            QStatusBar {
                background-color: #007acc;
                color: #ffffff;
            }
            QPushButton {
                background-color: #333333;
                border: 1px solid #454545;
                color: #ffffff;
                padding: 5px 15px;
                border-radius: 2px;
            }
            QPushButton:hover {
                background-color: #454545;
            }
            QPushButton:pressed {
                background-color: #094771;
            }
            QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
                background-color: #3c3c3c;
                border: 1px solid #454545;
                color: #ffffff;
                padding: 3px;
            }
            QTabWidget::pane {
                border: 1px solid #454545;
            }
            QTabBar::tab {
                background-color: #2d2d2d;
                padding: 8px 12px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #1e1e1e;
                border-bottom: 2px solid #007acc;
            }
            QScrollBar:vertical {
                border: none;
                background: #1e1e1e;
                width: 14px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #3e3e3e;
                min-height: 20px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

    def buildUI(self):
        self.buildMenuBar()
        self.buildLeadButtonDictionary()

        self.editor = Editor(self)
        self.setCentralWidget(self.editor)
        self.setContentsMargins(0,0,0,0)

        self.setWindowTitle("ECGenius")
        # self.setWindowIcon(QtGui.QIcon('pythonlogo.png'))

        if sys.platform == "darwin" or sys.platform.startswith('linux'):
            self.resize(1000, 600)
            self.show()
        else:
            self.showMaximized()


    def buildMenuBar(self):
        Qt.MenuBar(
            owner=self,
            name='bar',
            menus=[
                self.buildFileMenu(),
                self.buildLeadMenu(),
                self.buildHelpMenu()
            ]
        )

    def buildFileMenu(self):
        return Qt.Menu(
            owner=self,
            name='fileMenu',
            displayName='File',
            items=[
                Qt.MenuAction(
                    owner=self,
                    name="fileMenuOpen",
                    displayName="Open",
                    shortcut=QtGui.QKeySequence.Open,
                    statusTip="Open an image file"
                ),
                Qt.MenuAction(
                    owner=self,
                    name="fileMenuClose",
                    displayName="Close",
                    shortcut=QtGui.QKeySequence.Close,
                    statusTip="Close image file"
                )
            ]
        )

    def buildLeadMenu(self):
        return Qt.Menu(
            owner=self,
            name='leadMenu',
            displayName='Leads',
            items=[
               Qt.MenuAction(
                    owner=self,
                    name="addLead1",
                    displayName="Add Lead I",
                    shortcut=QtGui.QKeySequence('Ctrl+1'),
                    statusTip="Add Lead I"
                ),
                Qt.MenuAction(
                    owner=self,
                    name="addLead2",
                    displayName="Add Lead II",
                    shortcut=QtGui.QKeySequence('Ctrl+2'),
                    statusTip="Add Lead II"
                ),
                Qt.MenuAction(
                    owner=self,
                    name="addLead3",
                    displayName="Add Lead III",
                    shortcut=QtGui.QKeySequence('Ctrl+3'),
                    statusTip="Add Lead III"
                ),
                Qt.MenuAction(
                    owner=self,
                    name="addLeadaVR",
                    displayName="Add Lead aVR",
                    shortcut=QtGui.QKeySequence('Ctrl+4'),
                    statusTip="Add Lead aVR"
                ),
                Qt.MenuAction(
                    owner=self,
                    name="addLeadaVL",
                    displayName="Add Lead aVL",
                    shortcut=QtGui.QKeySequence('Ctrl+5'),
                    statusTip="Add Lead aVL"
                ),
                Qt.MenuAction(
                    owner=self,
                    name="addLeadaVF",
                    displayName="Add Lead aVF",
                    shortcut=QtGui.QKeySequence('Ctrl+6'),
                    statusTip="Add Lead aVF"
                ),
                Qt.MenuAction(
                    owner=self,
                    name="addLeadV1",
                    displayName="Add Lead V1",
                    shortcut=QtGui.QKeySequence('Ctrl+7'),
                    statusTip="Add Lead V1"
                ),
                Qt.MenuAction(
                    owner=self,
                    name="addLeadV2",
                    displayName="Add Lead V2",
                    shortcut=QtGui.QKeySequence('Ctrl+8'),
                    statusTip="Add Lead V2"
                ),
                Qt.MenuAction(
                    owner=self,
                    name="addLeadV3",
                    displayName="Add Lead V3",
                    shortcut=QtGui.QKeySequence('Ctrl+9'),
                    statusTip="Add Lead V3"
                ),
                Qt.MenuAction(
                    owner=self,
                    name="addLeadV4",
                    displayName="Add Lead V4",
                    shortcut=QtGui.QKeySequence('Ctrl+0'),
                    statusTip="Add Lead V4"
                ),
                Qt.MenuAction(
                    owner=self,
                    name="addLeadV5",
                    displayName="Add Lead V5",
                    shortcut=QtGui.QKeySequence('Ctrl+['),
                    statusTip="Add Lead V5"
                ),
                Qt.MenuAction(
                    owner=self,
                    name="addLeadV6",
                    displayName="Add Lead V6",
                    shortcut=QtGui.QKeySequence('Ctrl+]'),
                    statusTip="Add Lead V6"
                )
            ]
        )

    def buildHelpMenu(self):
        return Qt.Menu(
            owner=self,
            name='helpMenu',
            displayName='Help',
            items=[
               Qt.MenuAction(
                    owner=self,
                    name="userGuideButton",
                    displayName="User Guide",
                    shortcut=None,
                    statusTip="View User Guide"
                ),
                Qt.MenuAction(
                    owner=self,
                    name="reportIssueButton",
                    displayName="About",
                    shortcut=None,
                    statusTip="About ECGenius"
                )
            ]
        )

    def resizeEvent(self, event):
        QtWidgets.QMainWindow.resizeEvent(self, event)

    def buildLeadButtonDictionary(self):
        # Creates relationship between lead ID and the menu button used to add that lead
        self.leadButtons = {
            LeadId.I: self.addLead1,
            LeadId.II: self.addLead2,
            LeadId.III: self.addLead3,
            LeadId.aVR: self.addLeadaVR,
            LeadId.aVL: self.addLeadaVL,
            LeadId.aVF: self.addLeadaVF,
            LeadId.V1: self.addLeadV1,
            LeadId.V2: self.addLeadV2,
            LeadId.V3: self.addLeadV3,
            LeadId.V4: self.addLeadV4,
            LeadId.V5: self.addLeadV5,
            LeadId.V6: self.addLeadV6
        }