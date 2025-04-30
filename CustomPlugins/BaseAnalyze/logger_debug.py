
import logging

class Logger:
    def __init__(self,app_self = None):
        self.app_self = app_self

        self.log_content = []
        self.progress_bar = 0
        self.log = logging.getLogger()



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
