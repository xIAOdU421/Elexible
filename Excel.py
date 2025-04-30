import os.path

from PyQt6.QtWidgets import QMessageBox
from xls2xlsx import XLS2XLSX
import openpyxl,xlrd

class ExcelManager:
    def __init__(self,app_self):
        self.app_self = app_self

        self.excel_path = ""

    def ExcelWorkbook(self, **kwargs):
        self.app_self.Logger.loginfo(f"ExcelWorkbook 参数: {kwargs}")
        self.app_self.Logger.loginfo(f"ExcelWorkbook 格式: {os.path.splitext(self.excel_path)[-1]}")
        file_format = os.path.splitext(self.excel_path)[-1]

        if file_format == ".xlsx":
            work_book = openpyxl.load_workbook(self.excel_path, **kwargs)

        elif file_format == ".xls":
            if self.askConverMsgbox() != QMessageBox.StandardButton.Ok: return
            self.ExcelConvert2XLSX()
            work_book = openpyxl.load_workbook(
                f"./Temp/XlsToXlsx/{os.path.basename(self.excel_path).split('.')[0]}.xlsx",
                **kwargs
            )
        else:
            work_book = None
        return work_book

    def askConverMsgbox(self):
        warnBox = QMessageBox.warning(None, "XLS格式需要转换", "XLS格式需要转换为XLSX格式才能正常使用,是否转换?(可能时间较长,推荐手动转换)",
                            QMessageBox.StandardButton.Ok,
                            QMessageBox.StandardButton.Cancel)
        return warnBox

    def ExcelConvert2XLSX(self):
        self.app_self.Logger.loginfo(f"正在转换 {self.excel_path} 到 XLSX 格式,可能需要一段时间,请稍等")
        x2s = XLS2XLSX(self.excel_path)
        x2s.to_xlsx(f"./Temp/XlsToXlsx/{os.path.basename(self.excel_path).split('.')[0]}.xlsx")
        self.app_self.Logger.loginfo(f"正在转换 {self.excel_path} 到 XLSX 格式完成")

    def OnWKBPathUpdate(self):
        self.excel_path = self.app_self.MainUI.WorkbookPathLE.text()
