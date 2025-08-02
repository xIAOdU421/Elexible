import time
from functools import partial

from PyQt6.QtWidgets import QWidget, QTableWidgetItem, QMessageBox

from CustomPlugins.SummaryExport.SEUI.SEUIMain import *
from CustomPlugins.SummaryExport.ExporterMain import *
from File import browseFolderPushbutton


class SEUIController():
    def __init__(self,
                 ShareData,
                 Logger,
                 UI,
                 **kwargs):
        if __name__ != "__main__":
            self.SEUI = UI
            self.log = Logger
            self.shareData = ShareData
        else:
            self.SEUI = Ui_Form()
            self.SEUI.setupUi(QWidget())

        self.Exporter = TableExporter(self,self.log,self.shareData)

        self.writeMode = [
            "写入/覆盖 文件",
            "添加工作薄(没有工作薄自动创建)"
        ]
        for wm in self.writeMode:
            self.SEUI.ExportModeCB.addItem(wm)

        self.SEUI.BrowseExportPathPB.clicked.connect(
            partial(browseFolderPushbutton,
                    lineEdit=self.SEUI.ExportPathLE)
        )
        self.SEUI.ExportPB.clicked.connect(self.OnExportSheet)

    def OnExportSheet(self):
        if self.SEUI.ExportPathLE.text() != '':
            self.Exporter.workbookPath = self.SEUI.ExportPathLE.text()
        else:
            self.errorBox()
            return

        if self.SEUI.FileNameLE.text() != '':
            self.Exporter.workbookName = self.SEUI.FileNameLE.text()
        else:
            self.Exporter.workbookName = time.strftime("Workbook_%Y_%m%d_%H%M%S")
            self.SEUI.FileNameLE.setText(time.strftime("Workbook_%Y_%m%d_%H%M%S"))

        if self.SEUI.SheetName.text() != '':
            self.Exporter.sheetName = self.SEUI.SheetName.text()
        else:
            self.Exporter.sheetName = "Sheet"
            self.SEUI.SheetName.setText("Sheet")

        self.Exporter.writeMode = self.writeMode.index(self.SEUI.ExportModeCB.currentText())

        self.Exporter.exportSheet()



    def errorBox(self):
        return QMessageBox.warning(
            None,
            '',
            '请选择需要的导出的位置',
            QMessageBox.StandardButton.Ok
        )







