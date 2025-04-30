from PyQt6.QtWidgets import QMessageBox

def AboutThisWindow():
    content = '''Elexible - 开源的Excel分析器

使用Python编写
其宗旨为高灵活性，高可扩展性，高可定制性
让它可以适应更多的表格

作者: Non0x0
协议: GPLv4
Github: https://github.com/xIAOdU421/Elexible
    '''

    aboutThis_qb = QMessageBox.about(
        None,
        "关于",
        content,
    )
