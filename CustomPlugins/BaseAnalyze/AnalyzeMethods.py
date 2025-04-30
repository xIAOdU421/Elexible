import time
from venv import logger
import json
import openpyxl
import openpyxl.worksheet.worksheet
from PyQt6.QtGui import QStandardItemModel, QStandardItem
from openpyxl.workbook import Workbook
from openpyxl.worksheet.worksheet import Worksheet




class Analyzer:
    def __init__(self,logger):
        self.logger = logger
        self.sheet = Worksheet(Workbook())
        self.sheet_heads = []
        self.sheet_head_indexes = []


    '''
    :argument target: 目标值
    :argument target_index: 目标所在列或行索引
    :argument find_type: 查找根据，row为行，col为列
    '''
    def GetCellIndexes(             # 获取单元格索引
            self,
            target,
            target_index,
            find_type="col",
    ):
        final = []
        for i in self.sheet[target_index]:
            if i.value == target and find_type == "row":
                final.append(i.row)
            elif i.value == target and find_type == "col":
                final.append(i.column)
        return final

    def isFloatable(self,string):
        try:
            float(string)
            return True
        except ValueError:
            return False

    # def ExtendData(self,original_data_unit,data_list,cur_idx=0):
    #     if cur_idx == len(data_list) - 2:
    #         return [0,{}]
    #     else:
    #         if self.isFloatable(data_list[cur_idx+1]):
    #             original_data_unit[0] += float(data_list[cur_idx + 1])
    #         else:
    #             original_data_unit[1][data_list[cur_idx + 1]] = [0,{}]
    #             original_data_unit[1][data_list[cur_idx + 1]] = self.ExtendData(original_data_unit, data_list, cur_idx + 1)
    #     return original_data_unit

    # 脑子写烧了让deepseek烧一烧(思考过程5170词小论文)
    def ExtendData(self, original_data_unit, data_list, cur_idx=0):
        # 边界检查：确保下一个元素存在
        if cur_idx + 1 >= len(data_list):
            return original_data_unit

        next_element = data_list[cur_idx + 1]  # 获取下一个待处理元素

        if self.isFloatable(next_element):
            # 如果是数值，累加到当前节点的数值部分
            original_data_unit[0] += float(next_element)
        else:
            # 如果是键，获取或创建对应的子节点
            key = next_element
            if key not in original_data_unit[1]:
                # 初始化子节点为 [累计值, 嵌套字典]
                original_data_unit[1][key] = [0, {}]
            # 递归处理子节点
            self.ExtendData(original_data_unit[1][key], data_list, cur_idx + 1)

        return original_data_unit


    def BaseAnalyze(self):
        # 鸽一段时间吧（
        pass





                










if __name__ == "__main__":
    from CustomPlugins.BaseAnalyze.logger_debug import Logger

    # 商品名称、商品数量、会员名称
    sample = {
        "苹果":100,
    }
    analyzer = Analyzer(Logger())
    a = ["A","B","C","D",1,"E",3]
    print(analyzer.ExtendData([0,{}],data_list=a))



    from PyQt6.QtWidgets import QApplication, QMainWindow
    import CustomPlugins.BaseAnalyze.BAUI.table_debug_ui
    app = QApplication([])
    ui = CustomPlugins.BaseAnalyze.BAUI.table_debug_ui.Ui_Form()
    window = QMainWindow()
    ui.setupUi(window)

    qim = QStandardItemModel()
    ui.tableView.setModel(qim)

    qim.appendColumn([QStandardItem("a"),QStandardItem("c"),QStandardItem("c")])
    qim.appendRow([QStandardItem("d"), QStandardItem("e"), QStandardItem("f")])



    window.show()
    app.exec()

    # import logger_debug
    # logger = logger_debug.Logger()
    # analyzer = Analyzer(logger)
    #
    # wb = openpyxl.load_workbook("../../Temp/XlsToXlsx/订单数据-2022-10-24 17_34.xlsx")
    # sh = list(wb)[0]
    # analyzer.sheet = sh
    # analyzer.sheet_heads = [
    #     # "订单编号",
    #     "团长姓名",
    #     "商品名称",
    #     "商品数量",
    #     "会员昵称"
    # ]
    #
    # ori_dict = {
    #     "a": [],
    #     "b": [],
    #     "c": [],
    #     "d": [],
    #     "e": [],
    #     "f": [],
    #     "g": [],
    #     "h": [],
    #     "i": [],
    #     "j": [],
    # }
    #
    # # idx1 = analyzer.GetAllDataIndexSetBySheetHead(analyzer.sheet_heads[0])
    # #
    # # print(json.dumps(analyzer.Base_analyze(isJson=True),indent=2,ensure_ascii=False))


