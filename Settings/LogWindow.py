from PyQt6.QtWidgets import QWidget, QMainWindow

import UI.LogWindow

class LogWindow(QMainWindow):
    def __init__(self,logger):
        super().__init__()
        self.logWindow = UI.LogWindow.Ui_LogWindow()
        self.logWindow.setupUi(self)
        self.logger = logger

    def showWindow(self):
        self.logWindow.LogArea.setText(
            ''.join([content+"\n" for content in self.logger.log_content])
        )
        self.setFixedSize(self.width(), self.height())
        self.show()


