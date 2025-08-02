import os.path

from PyQt6.QtWidgets import QTableWidgetItem
from openpyxl import Workbook
from openpyxl.reader.excel import load_workbook


class TableExporter:
    def __init__(self,uiController,logger,shareData):
        self.log = logger
        self.shareData = shareData

        self.uic = uiController

        self.shareData["updateTableView"] = self.updateTableView

        self.sheet = None
        self.sheetSize = None

        self.workbookPath = ''
        self.workbookName = ''
        self.sheetName = ''
        self.writeModes = {
            'DIRECT_WRITE':0,
            'ADD_SHEET':1
        }
        self.writeMode = None

    def updateTableView(self,sheetCells,sheetSize):
        self.log.loginfo(f"更新表格{sheetCells}")
        self.uic.SEUI.PreviewTableTW.setRowCount(sheetSize[1])
        self.uic.SEUI.PreviewTableTW.setColumnCount(sheetSize[0])
        for cell in sheetCells:
            self.uic.SEUI.PreviewTableTW.setItem(cell['row'],cell['col'],QTableWidgetItem(str(cell['value'])))

        self.sheet = sheetCells
        self.sheetSize = sheetSize

    def exportSheet(self):
        self.log.loginfo(f'''导出参数:
导出目录: {self.workbookPath}
工作簿名: {self.workbookName}
表格名: {self.sheetName}
写入模式: {self.writeMode}
''')

        if self.writeMode == self.writeModes["DIRECT_WRITE"]:
            work_book = Workbook()
            sheet = work_book.create_sheet(self.sheetName)


        elif self.writeMode == self.writeModes["ADD_SHEET"]:
            work_book = load_workbook(os.path.join(self.workbookPath,self.workbookName),data_only=True)
            sheet = work_book.create_sheet(self.sheetName,-1)

        self.writeCell(sheet)
        work_book.save(os.path.join(self.workbookPath, self.workbookName)+'.xlsx')



    def writeCell(self,sheet):
        for cell in self.sheet:
            sheet.cell(
                row=cell['row']+1,
                column=cell['col']+1,
                value=cell['value']
            )



