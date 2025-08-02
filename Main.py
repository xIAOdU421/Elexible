import sys
import random
from functools import partial

from PyQt6 import *
from PyQt6.QtWidgets import QMainWindow, QApplication, QMessageBox, QAbstractItemView
from PyQt6.QtGui import QIcon


from Excel import ExcelManager
from File import browseFilePushbutton
from PluginManager import PluginManager
from Settings.AboutThis import AboutThisWindow
from Settings.ConfigSettings import ConfigDataSettings
from Settings.LogWindow import LogWindow
from TextContents import error_tip, DEBUG_WORKBOOK_PATH
import UI.MainUI
import traceback
import Logging


sys.path.append("CustomPlugins")


class ElxMainApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.MainUI = UI.MainUI.Ui_ElxMainWindow()
        self.MainUI.setupUi(self)

        self.threads = []

        self.configableDataSettingsManager = ConfigDataSettings(self.MainUI)

        self.Logger = Logging.Logger(self,self.configableDataSettingsManager)
        self.LogWindow = LogWindow(self.Logger)

        self.default_tabs = [
            "设置"
        ]
        self.ExcelManager = ExcelManager(self)

        self.DEBUG_INIT()

        self.PluginManager = PluginManager(self)
        self.PluginManager.LoadPlugins()
        self.MainUI.PluginTab.setCurrentIndex(0)
        self.MainUI.PluginManageLB.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)



        self.MainUI.AboutThisPB.clicked.connect(AboutThisWindow)
        self.MainUI.OpenLogPB.clicked.connect(self.LogWindow.showWindow)
        self.MainUI.WorkbookBrowsePB.clicked.connect(
            self.WPPB_browse
        )
        self.MainUI.EnablePluginPB.clicked.connect(
            partial(self.PluginManager.SetPluginState,state=True)
        )
        self.MainUI.DisablePluginPB.clicked.connect(
            partial(self.PluginManager.SetPluginState,state=False)
        )
        self.MainUI.WorkbookPathLE.textChanged.connect(self.ExcelManager.OnWKBPathUpdate)





    def closeEvent(self, a0):
        for i in self.threads:
            i.terminate()

    def WPPB_browse(self):
        browseFilePushbutton(lineEdit=self.MainUI.WorkbookPathLE)
        self.ExcelManager.OnWKBPathUpdate()

    def DEBUG_INIT(self):
        self.MainUI.WorkbookPathLE.setText(DEBUG_WORKBOOK_PATH)
        self.ExcelManager.OnWKBPathUpdate()


def excepthook(exc_type, exc_value, exc_traceback):
    content = f'''一个严重错误导致了程序崩溃: {exc_type.__name__}

    错误原因: {exc_value}
    错误追踪
    {''.join(traceback.format_tb(exc_traceback))}
{random.choice(error_tip)}
    '''
    print(content)
    error_qb = QMessageBox.critical(
        None,
        "错误",
        content,
        QMessageBox.StandardButton.Ok,
    )
    if error_qb == QMessageBox.StandardButton.Ok:
        return
sys.excepthook = excepthook



ElxApp = QApplication(sys.argv)
ElxApp.setWindowIcon(QIcon("./ico/icon.png"))
MainElxAPPWindow = ElxMainApp()
MainElxAPPWindow.setFixedSize(
    MainElxAPPWindow.width(),
    MainElxAPPWindow.height()
)

MainElxAPPWindow.Logger.loginfo("就绪")
MainElxAPPWindow.show()
sys.exit(ElxApp.exec())