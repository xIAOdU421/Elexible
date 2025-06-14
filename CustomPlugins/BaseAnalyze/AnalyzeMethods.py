import time
from PyQt6.QtWidgets import QApplication, QMainWindow, QTableWidgetItem
import json
from dataclasses import asdict
from typing import final
import copy
import openpyxl
import openpyxl.worksheet.worksheet
from PyQt6.QtGui import QStandardItemModel, QStandardItem
from openpyxl.workbook import Workbook
from openpyxl.worksheet.worksheet import Worksheet


class DataNode:
    def __init__(self, str_value, float_value,layer,parent,children=set(),isRoot=False):
        self.str_value = str_value
        self.float_value = float_value
        self.children = children

        self.isRoot = isRoot
        if self.isRoot:
            self.child_cells = []

        self.layer = layer
        self.parent = parent
    def AddChildSheetPos(self,parent_index,child_cells_list):
        for i in self.children:
            if self.isRoot:
                if i.index == parent_index:
                    i.child_cells = child_cells_list
                    break
            else:
                i.AddChildSheetPos(parent_index, child_cells_list)

    def __eq__(self, other):
        # if self.str_value == other.str_value\
        #         and self.float_value == other.float_value\
        #         and self.children == other.children:
        if self.str_value == other.str_value:
            return True
        else:
            return False

    def __hash__(self):
        if not (self.str_value is None):
            return hash(self.str_value)
        else:
            return hash(self.float_value)



class Analyzer:
    def __init__(self,logger):
        self.logger = logger
        self.sheet = Worksheet(Workbook())
        self.sheet_heads = []
        self.sheet_head_indexes = []

        self.sheet_cell_list = []
        self.share_table_row_num_index = 0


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

    def ExtendNode(self,original_data_node:dict, data_list, cur_idx=0):
        current_data_node = original_data_node
        if cur_idx >= len(data_list):       # 边界检查
            return current_data_node

        current_element = data_list[cur_idx]  # 当前的元素
        self.logger.loginfo("当前元素: " + str(current_element))
        if self.isFloatable(current_element):                      # 如果是数值，累加到当前节点的数值部分
            if "数量总计" in current_data_node.keys():
                current_data_node["数量总计"] += float(current_element)
            else:
                current_data_node["数量总计"] = float(current_element)
        else:                                                      # 如果是键，获取或创建对应的子节点
            if current_element not in current_data_node.keys():
                current_data_node[current_element] = {}
            current_data_node[current_element] = self.ExtendNode(
                current_data_node[current_element],
                data_list,
                cur_idx + 1
            )

        return current_data_node

    # def ExtendNode(self,original_data_node:DataNode, data_list, cur_idx=0):
    #     current_data_node = original_data_node
    #     if cur_idx >= len(data_list):       # 边界检查
    #         return current_data_node
    #
    #     current_element = data_list[cur_idx]  # 当前的元素
    #     self.logger.loginfo("当前元素: " + str(current_element))
    #     if self.isFloatable(current_element):                      # 如果是数值，累加到当前节点的数值部分
    #         if current_data_node.float_value is None:
    #             current_data_node.float_value = float(current_element)
    #         else:
    #             current_data_node.float_value += float(current_element)
    #     else: # 如果是键，获取或创建对应的子节点
    #         child_node = DataNode(
    #                 str_value=current_element,
    #                 float_value=None,
    #                 layer=current_data_node.layer + 1,
    #                 parent=current_data_node,
    #                 isRoot=False,
    #         )
    #         child_node.children.add(
    #             self.ExtendNode(
    #             child_node,
    #             data_list,
    #             cur_idx + 1
    #         ))
    #
    #         current_data_node.children.add(
    #             child_node
    #         )
    #         # if current_element not in current_data_node.keys():
    #         #     current_data_node[current_element] = {}
    #         # current_data_node[current_element] = self.ExtendNode(
    #         #     current_data_node[current_element],
    #         #     data_list,
    #         #     cur_idx + 1
    #         # )
    #
    #     return current_data_node


    # def Node2QModel(self,original_dict:dict,layer=0):
    #     qitem = QStandardItem()
    #     self.logger.loginfo("layer: " + str(layer))
    #     self.logger.loginfo("original_dict: " + str(original_dict))
    #     for i in original_dict.keys():
    #         if isinstance(original_dict[i], dict):
    #             print(i + " - "+ str(original_dict[i]))
    #             self.final_table_model.appendRow([QStandardItem(str(i)), self.Node2QModel(original_dict[i], layer=layer + 1)])
    #         else:
    #             qitem.appendRow([QStandardItem(str(i)), QStandardItem(str(original_dict[i]))])
    #     return qitem

    # by deepseek
    def SetTableCell(self, original_dict: dict, current_row=0, layer=0):
        """
        递归遍历字典，生成表格单元格坐标列表
        :param original_dict: 当前层级的字典数据
        :param current_row: 当前起始行号（全局累加）
        :param layer: 当前层级深度（决定列号）
        :return: 当前子树占用的总行数
        """
        start_row = current_row  # 记录当前层级的起始行号
        for key, value in original_dict.items():
            # 添加键节点
            self.sheet_cell_list.append({
                "row": current_row,
                "col": layer,
                "value": key
            })

            # 处理值节点
            if isinstance(value, dict):
                # 递归处理子字典，返回占用的行数
                child_rows = self.SetTableCell(value, current_row, layer + 1)
                current_row += child_rows
            else:
                # 添加数值节点到下一列
                self.sheet_cell_list.append({
                    "row": current_row,
                    "col": layer + 1,
                    "value": value
                })
                current_row += 1  # 数值节点占一行

        # 返回当前子树占用的总行数
        return current_row - start_row







    def ShowTable(self,table_widget):
        for cell in self.sheet_cell_list:
            table_widget.setItem(
                cell["row"],
                cell["col"],
                QTableWidgetItem(str(cell["value"]))
            )


    def BaseAnalyze(self):
        # 获取表头索引
        sheet_head_indexes = []
        for i in self.sheet_heads:
            sheet_head_indexes.append(self.GetCellIndexes(i, "1")[0])

        # final = DataNode(
        #     str_value=None,
        #     float_value=None,
        #     layer=0,
        #     parent=None,
        #     isRoot=True
        # )
        final = {}


        for i in range(2, self.sheet.max_row):
            data_list = []
            for j in sheet_head_indexes:
                val = self.sheet.cell(row=i, column=j).value
                if val is None:
                    val = 0
                data_list.append(val)
            self.logger.loginfo(f"获取到数据: {data_list}")
            final = self.ExtendNode(final, data_list)
            # final.children.add(self.ExtendNode(final, data_list))

        return final

    def GetTableSize(self):
        return (
            max([i["col"] for i in self.sheet_cell_list]),
            max([i["row"] for i in self.sheet_cell_list])
        )









if __name__ == "__main__":
    from CustomPlugins.BaseAnalyze.logger_debug import Logger

    # 商品名称、商品数量、会员名称
    # sample = {
    #     "苹果":100,
    # }
    # analyzer = Analyzer(Logger())
    # a = ["A","B","C","D",1,"E",3]
    # print(analyzer.ExtendData([0,{}],data_list=a))



    from PyQt6.QtWidgets import QApplication, QMainWindow, QTableWidgetItem
    from CustomPlugins.BaseAnalyze.logger_debug import Logger
    import CustomPlugins.BaseAnalyze.BAUI.table_debug_ui
    app = QApplication([])
    ui = CustomPlugins.BaseAnalyze.BAUI.table_debug_ui.Ui_Form()
    window = QMainWindow()
    ui.setupUi(window)

    # qim = QStandardItemModel()
    # ui.tableView.setModel(qim)
    #
    # qim.appendColumn([QStandardItem("a"),QStandardItem("c"),QStandardItem("c")])
    # qim.appendRow([QStandardItem("d"), QStandardItem("e"), QStandardItem("f")])
    analyzer = Analyzer(Logger())
    wb = openpyxl.load_workbook("../../Temp/XlsToXlsx/订单数据-2022-10-17-团购数据awa.xlsx")
    sh = list(wb)[0]
    analyzer.sheet = sh
    analyzer.sheet_heads = [
        # "订单编号",
        "商品名称",
        # "团长姓名",
        # "会员昵称",
        "商品数量",


    ]

    res = analyzer.BaseAnalyze()
    print(json.dumps(res, indent=2, ensure_ascii=False))
    analyzer.SetTableCell(res)
    ui.tableWidget.setColumnCount(len(analyzer.sheet_heads)+1)
    ui.tableWidget.setRowCount(len(analyzer.sheet_cell_list))
    print(analyzer.GetTableSize())
    analyzer.ShowTable(ui.tableWidget)


    def SaveExcel():
        wb = openpyxl.Workbook()
        ws = wb.active
        for cell in analyzer.sheet_cell_list:
            ws.cell(row=cell["row"]+1, column=cell["col"]+1, value=cell["value"])
        wb.save("../../Temp/XlsToXlsx/test.xlsx")
    SaveExcel()

    # ui.tableWidget.setRowCount(10)
    # ui.tableWidget.setItem(0,0,QTableWidgetItem("1"))
    # analyzer.final_table_model.invisibleRootItem().appendRow([qm])
    # ui.tableView.setModel(analyzer.final_table_model)

    window.show()
    app.exec()



