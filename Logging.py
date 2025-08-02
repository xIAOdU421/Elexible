import time
from functools import partial

from PyQt6.QtCore import QThread
import logging

class Logger:
    def __init__(self,app_self,settings):
        self.app_self = app_self

        self.log_content = []
        self.progress_bar = 0

        self.log = logging.getLogger()

        self.state_update_thread = UIUpdateThread(self.app_self, self)
        self.state_update_thread.start()


    def setUpdateInterval(self):
        self.state_update_thread.updateInterval = self.app_self.MainUI.LogUpdateIntervalDSB.value()

    def loginfo(self,content):
        self.log_content.append(f"[INFO][{self.progress_bar}] {content}")
        logging.basicConfig(
            level=logging.DEBUG,
            format=f'[%(levelname)s][{self.progress_bar}]%(message)s',
        )
        logging.info(content)

    def logwarning(self, content):
        self.log_content.append(f"[WARNING][{self.progress_bar}] {content}")
        logging.basicConfig(
            level=logging.DEBUG,
            format=f'[%(levelname)s][{self.progress_bar}]%(message)s',
        )
        logging.warning(content)

    def logerror(self, content):
        self.log_content.append(f"[ERROR][{self.progress_bar}] {content}")
        logging.basicConfig(
            level=logging.DEBUG,
            format=f'[%(levelname)s][{self.progress_bar}]%(message)s',
        )
        logging.error(content)

    def addProgress(self,val):
        self.progress_bar += val

    def setProgress(self, val):
        self.progress_bar = val

class UIUpdateThread(QThread):
    def __init__(self,parent,logger,**kwargs):
        super().__init__(parent)
        self.app_parent = parent

        self.app_parent.threads.append(self)

        self.logger = logger



    def run(self):
        while True:
            time.sleep(0.1)
            try:
                self.app_parent.MainUI.ProcessProgressBar.setValue(self.logger.progress_bar)
                self.app_parent.MainUI.StateText.setText(self.logger.log_content[-1])
            except Exception as e:
                print(f'状态栏错误: {e}')

