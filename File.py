from PyQt6.QtWidgets import QFileDialog

temp_folders = [
    "./Temp/XlsToXlsx"
]

def initTempFolder():
    import os
    if not os.path.exists("./Temp"):
        os.mkdir("./Temp")
    for folder in temp_folders:
        if not os.path.exists(folder):
            os.mkdir(folder)

def browse_file_pushbutton(lineedit):
    # 按下PB显示文件
    lineedit.setText(QFileDialog.getOpenFileName(None, '选择文件', '', 'Excel工作薄文件 (*.xls *.xlsx)')[0])

initTempFolder()