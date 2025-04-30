import time
from textwrap import indent
from venv import logger
import json
import openpyxl
import openpyxl.worksheet.worksheet
from typing_extensions import final


class Analyzer:
    def __init__(self,logger):
        self.logger = logger
        self.sheet = None
        self.sheet_heads = []
        self.sheet_head_indexes = []


    '''
    :argument target: 目标值
    :argument target_index: 目标所在列或行索引
    :argument find_type: 查找类型，row为行，col为列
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


    def GetAllDataIndexSetBySheetHead(self,sheet_head) -> dict:
        last_time = time.time()

        col = self.GetCellIndexes(sheet_head, "1")[0]
        self.logger.loginfo(f"表头对应的列: {col}")

        result = {}

        for row in range(1, self.sheet.max_row + 1):
            cell = self.sheet.cell(row=row, column=col)

            self.logger.loginfo(f"get_exist - 获取 {cell.value} 的行索引")
            self.logger.setProgress(row / self.sheet.max_row)

            try:
                result[cell.value].add(cell.row)
            except KeyError:
                self.logger.loginfo(f"new_sort - 添加 {cell.value} 的行索引列表")
                result[cell.value] = {cell.row}


        self.logger.loginfo(f"获取表头下所有数据对应索引完成,耗时: {time.time() - last_time}")
        self.logger.loginfo(f"结果: {result}")
        return result


    def BaseAnalyze(
            self,
            isJson=False,
    ):
        final = {}

        # 获取所有表头对应索引
        for sh in self.sheet_heads:
            self.sheet_head_indexes.append(
                self.GetCellIndexes(
                    target=sh,
                    target_index="1",
                )
            )
        self.logger.loginfo(f"获取表头索引完成:{self.sheet_head_indexes}")

        for cell_idx in range(1,self.sheet.max_row):

            upper_dict = {}
            for i in self.sheet_head_indexes:
                final[
                    self.sheet.cell(row=cell_idx,column=i)
                ] = {"数字": 0, "文本":set()}
                upper_dict = final[
                    self.sheet.cell(row=cell_idx, column=i)
                ]








if __name__ == "__main__":
    import logger_debug
    logger = logger_debug.Logger()
    analyzer = Analyzer(logger)

    wb = openpyxl.load_workbook("../../Temp/XlsToXlsx/订单数据-2022-10-24 17_34.xlsx")
    sh = list(wb)[0]
    analyzer.sheet = sh
    analyzer.sheet_heads = [
        # "订单编号",
        "团长姓名",
        "商品名称",
        "商品数量",
        "会员昵称"
    ]

    idx1 = analyzer.GetAllDataIndexSetBySheetHead(analyzer.sheet_heads[0])

    print(json.dumps(analyzer.Base_analyze(isJson=True),indent=2,ensure_ascii=False))


