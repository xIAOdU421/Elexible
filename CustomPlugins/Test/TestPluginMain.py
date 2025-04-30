from PyQt6.QtWidgets import QMainWindow, QWidget

from CustomPlugins.Test.testAnaUI import Ui_Form


class AnaTest():
    def __init__(self,Logger,UI, ShareData):
        self.logger = Logger
        self.ShareData = ShareData
        self.logger.loginfo("TestPluginMain")
        UI.pushButton.clicked.connect(self.ShareDataTest)

    def analyze(self):
        self.logger.loginfo("TestAnalyze")

    def ShareDataTest(self):
        self.logger.loginfo(self.ShareData)

