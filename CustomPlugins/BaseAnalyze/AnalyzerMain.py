# TODO:调试使用，后期取消引用
from functools import partial
from locale import windows_locale

from PyQt6.QtCore import QStringListModel
from PyQt6.QtGui import QStandardItemModel
from PyQt6.QtWidgets import QMainWindow, QAbstractItemView

from CustomPlugins.BaseAnalyze.AnalyzeMethods import Analyzer
from CustomPlugins.BaseAnalyze.BAUI.SheetHeadFilterForm import Ui_SheetHeadFilterForm

if __name__ == "__main__":
    from BAUI.BAMainUI import Ui_BaseAnalyzerWidget

class BaseAnalyzeUIController:
    def __init__(
            self,
            ShareData,
            Logger,
            UI
    ):
        # 参数
        self.ShareData = ShareData
        self.logger = Logger
        if __name__ != "__main__":
            self.UI = UI
        else:
            self.UI = Ui_BaseAnalyzerWidget()

        # 过滤器窗口
        self.SHFWindow = QMainWindow()
        self.SHFForm = Ui_SheetHeadFilterForm()
        self.SHFForm.setupUi(self.SHFWindow)
        lv_model = QStringListModel()
        lv_model.setStringList([])
        self.SHFForm.SheetHeadLV.setModel(lv_model)
        self.SHFForm.SheetHeadLV.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)

        #数据
        self.work_book = None
        self.sheet = None
        self.SheetList_QModel = QStringListModel()
        self.SheetHeadList_QModel = QStringListModel()
        self.SheetList_QModel.setStringList([])
        self.SheetHeadList_QModel.setStringList([])

        # 分析器
        self.analyzer = Analyzer(self.logger)


        # 公共数据
        self.ShareData["BAActive"] = True

        # 信号连接
        # self.UI.StartAnalyzePB.clicked.connect(self.analyze)
        self.UI.RefreshPB.clicked.connect(self.RefreshAllWorkbookContent)
        self.UI.SheetIndexChoicePB.clicked.connect(self.SHFWindow.show)
        self.UI.RefreshSheetsPB.clicked.connect(self.RefreshSheets)
        self.SHFForm.RefreshSheetHeadPB.clicked.connect(self.RefreshSheetHead)
        self.UI.SheetChoiceCoB.currentIndexChanged.connect(self.OnSheetChoiceChanged)
        self.SHFForm.AddSheetHeadPB.clicked.connect(self.AddSheetHeadFilter)
        self.SHFForm.DeletCBHeadPB.clicked.connect(self.DeleteSheetHeadFilter)
        self.SHFForm.DeleteLVSheetHeadPB.clicked.connect(self.DeleteSheetHeadFilterInListView)
        self.SHFForm.SheetHeadLV.doubleClicked.connect(self.DeleteSheetHeadFilterInListView)
        self.SHFForm.ClearSheetHeadPB.clicked.connect(self.ClearSheetHeadFilter)
        self.UI.StartAnalyzePB.clicked.connect(self.StartAnalyze)
        # self.UI.StartAnalyzePB.clicked.connect(self.debug)

    def StartAnalyze(self):
        if self.UI.AllSheetCB.isChecked():
            self.AnalyzeAllSheets()
        else:
            self.SingleAnalyze()

    def SingleAnalyze(self):
        self.analyzer.sheet_cell_list = []
        self.analyzer.sheet_heads = self.SHFForm.SheetHeadLV.model().stringList()
        self.analyzer.sheet = self.sheet
        result = self.analyzer.BaseAnalyze()

        self.analyzer.SetTableCell(result)
        self.table_size = self.analyzer.GetTableSize()
        self.UI.ResultTable.setColumnCount(self.table_size[0])
        self.UI.ResultTable.setRowCount(self.table_size[1])
        self.analyzer.ShowTable(self.UI.ResultTable)

        self.ShareData["TableSummarize"] = result
        self.ShareData["Table"] = self.analyzer.sheet_cell_list
        self.ShareData["sheetSize"] = self.table_size
        self.ShareData["updateTableView"](self.analyzer.sheet_cell_list,self.table_size)

    def AnalyzeAllSheets(self):
        self.analyzer.sheet_cell_list = []
        self.analyzer.sheet_heads = self.SHFForm.SheetHeadLV.model().stringList()
        result_tables = []

        for sheet in self.UI.SheetChoiceCoB.model().stringList():
            self.analyzer.sheet = self.work_book[sheet]
            try:
                result = self.analyzer.BaseAnalyze()
                self.analyzer.SetTableCell(result)
                result_tables.append(self.analyzer.sheet_cell_list.copy())
            except Exception as e:
                self.logger.logwarning(f"分析表格 {sheet} 出错: {e}")

        final_table = self.analyzer.MergeAnalyzeTable(result_tables,self.work_book.sheetnames)
        self.analyzer.sheet_cell_list = final_table
        self.table_size = self.analyzer.GetTableSize()
        self.UI.ResultTable.setColumnCount(self.table_size[0])
        self.UI.ResultTable.setRowCount(self.table_size[1])
        self.analyzer.ShowTable(self.UI.ResultTable)

        self.ShareData["TableSummarize"] = None
        self.ShareData["Table"] = self.analyzer.sheet_cell_list
        self.ShareData["sheetSize"] = self.table_size
        self.ShareData["updateTableView"](self.analyzer.sheet_cell_list,self.table_size)


    # 各种刷新
    # 刷新所有内容
    def RefreshAllWorkbookContent(self):
        self.work_book = self.ShareData["Workbook"](data_only=True)
        sheets = self.GetSheetList(self.work_book)
        self.sheet = self.work_book[sheets[0]]

        sheet_head = self.GetSheetHeadList()
        self.SheetList_QModel.setStringList(sheets)
        self.SheetHeadList_QModel.setStringList(sheet_head)
        self.UI.SheetChoiceCoB.setModel(self.SheetList_QModel)
        self.RefreshSheetHead()




    #工作薄表格选择改变
    def OnSheetChoiceChanged(self):
        self.sheet = self.work_book[self.UI.SheetChoiceCoB.currentText()]
        self.SheetHeadList_QModel.setStringList(self.GetSheetHeadList())
        self.RefreshSheetHead()


    # 刷新工作薄
    def RefreshSheets(self):
        self.SheetList_QModel.setStringList(self.GetSheetList(self.work_book))
        self.UI.SheetChoiceCoB.setModel(self.SheetList_QModel)

    # 刷新工作部表头
    def RefreshSheetHead(self):
        self.SHFForm.SheetHeadCB.setModel(self.SheetHeadList_QModel)


    # 获取工作薄基本数据的封装
    # 获取工作薄sheet列表
    def GetSheetList(self,wkb):
        sheet_names = wkb.sheetnames
        self.logger.loginfo(f"获取工作簿 {wkb} 的sheet列表: {sheet_names}")
        return sheet_names

    # 获取工作薄表头
    def GetSheetHeadList(self):
        sheetHead = [cell.value for cell in self.sheet["1"]]
        self.logger.loginfo(f"获取工作簿 {self.work_book}的{self.sheet} 的表头列表: {sheetHead}")
        return sheetHead

    # 表头选择事件
    # 添加表头过滤器
    def AddSheetHeadFilter(self):
        self.logger.loginfo(f"添加表头过滤器: {self.SHFForm.SheetHeadCB.currentText()}")
        if self.SHFForm.SheetHeadCB.currentText() in self.SHFForm.SheetHeadLV.model().stringList():
            self.logger.loginfo(f"表头 {self.SHFForm.SheetHeadCB.currentText()} 已存在")
            return
        else:
            self.logger.loginfo(f"添加表头 {self.SHFForm.SheetHeadCB.currentText()} ")
            lv_model_list = self.SHFForm.SheetHeadLV.model().stringList()
            lv_model_list.append(self.SHFForm.SheetHeadCB.currentText())
            new_model = QStringListModel()
            new_model.setStringList(lv_model_list)
            self.SHFForm.SheetHeadLV.setModel(new_model)


    # 删除表头过滤器
    def DeleteSheetHeadFilter(self):
        self.logger.loginfo(f"删除表头过滤器: {self.SHFForm.SheetHeadCB.currentText()}")
        lv_model_list = self.SHFForm.SheetHeadLV.model().stringList()
        try:lv_model_list.remove(self.SHFForm.SheetHeadCB.currentText())
        except ValueError:
            self.logger.loginfo(f"表头 {self.SHFForm.SheetHeadCB.currentText()} 不存在")
            return
        new_model = QStringListModel()
        new_model.setStringList(lv_model_list)
        self.SHFForm.SheetHeadLV.setModel(new_model)

    # 删除ListView中的选择项
    def DeleteSheetHeadFilterInListView(self):
        lv_model_list = self.SHFForm.SheetHeadLV.model().stringList()
        for sh in self.SHFForm.SheetHeadLV.selectedIndexes():
            lv_model_list.remove(sh.data())
        new_model = QStringListModel()
        new_model.setStringList(lv_model_list)
        self.SHFForm.SheetHeadLV.setModel(new_model)

    def ClearSheetHeadFilter(self):
        new_model = QStringListModel()
        new_model.setStringList([])
        self.SHFForm.SheetHeadLV.setModel(new_model)

    def debug(self):
        self.RefreshAllWorkbookContent()
        self.RefreshSheetHead()
        self.sheet = list(self.work_book)[0]
        headModel = QStringListModel()
        headModel.setStringList(
            ["商品名称",
            "商品数量"]
        )
        self.SHFForm.SheetHeadLV.setModel(headModel)
        self.StartAnalyze()