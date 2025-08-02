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

def browseFilePushbutton(lineEdit,fileType='Excel工作薄文件 (*.xls *.xlsx)'):
    # 按下PB显示文件
    lineEdit.setText(QFileDialog.getOpenFileName(None, '选择文件', '', fileType)[0])

def browseFolderPushbutton(lineEdit):
    lineEdit.setText(QFileDialog.getExistingDirectory(None,'选择文件夹'))

initTempFolder()