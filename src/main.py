"""
Cloud Ink Notes (Yunmo Note) - PyQt6 Text Editor
Copyright ©️ LCM_MC(https://github.com/LCMLCMLCMLCMM/) 2025

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.

This software in this version is an open-source free software.
Commercial use and redistribution are strictly prohibited.
If you mention this software, please provide the original repository address.
Do not upload this software to other cloud platforms.
Domestic mirror download methods will be provided when the first release is published
(expected to be hosted on lanzou.com, Quark, Alibaba Cloud Disk, etc.).
"""

import sys
from PyQt6.QtWidgets import *
from PyQt6.QtGui import QAction, QIcon, QFont
from PyQt6.QtCore import Qt, QFile, QTextStream


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()
        
    def initUI(self):
        self.setWindowTitle('云墨笔记 - Yunmo Note')
        self.setGeometry(100, 100, 800, 600)
        
        # 创建中央文本编辑区域
        self.text_edit = QTextEdit()
        self.setCentralWidget(self.text_edit)
        
        # 设置默认字体
        font = QFont("Microsoft YaHei", 10)
        self.text_edit.setFont(font)
        
        # 创建菜单栏
        self.createMenus()
        
        # 创建工具栏
        self.createToolBars()
        
        # 创建状态栏
        self.createStatusBar()

        #设置窗口图标（预留）
        #self.setWindowIcon(QIcon('assets/icon.png'))
        
        # 当前打开的文件路径
        self.current_file_path = ''
        
    def createMenus(self):
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu('文件(&F)')
        
        # 新建文件
        new_action = QAction('新建(&N)', self)
        new_action.setShortcut('Ctrl+N')
        new_action.triggered.connect(self.newFile)
        file_menu.addAction(new_action)
        
        # 打开文件
        open_action = QAction('打开(&O)', self)
        open_action.setShortcut('Ctrl+O')
        open_action.triggered.connect(self.openFile)
        file_menu.addAction(open_action)
        
        # 保存文件
        save_action = QAction('保存(&S)', self)
        save_action.setShortcut('Ctrl+S')
        save_action.triggered.connect(self.saveFile)
        file_menu.addAction(save_action)
        
        # 另存为
        save_as_action = QAction('另存为(&A)...', self)
        save_as_action.setShortcut('Ctrl+Shift+S')
        save_as_action.triggered.connect(self.saveAsFile)
        file_menu.addAction(save_as_action)
        
        # 分割线
        file_menu.addSeparator()
        
        # 退出
        exit_action = QAction('退出(&X)', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 编辑菜单
        edit_menu = menubar.addMenu('编辑(&E)')
        
        # 撤销
        undo_action = QAction('撤销(&U)', self)
        undo_action.setShortcut('Ctrl+Z')
        undo_action.triggered.connect(self.text_edit.undo)
        edit_menu.addAction(undo_action)
        
        # 重做
        redo_action = QAction('重做(&R)', self)
        redo_action.setShortcut('Ctrl+Y')
        redo_action.triggered.connect(self.text_edit.redo)
        edit_menu.addAction(redo_action)
        
        # 分割线
        edit_menu.addSeparator()
        
        # 剪切
        cut_action = QAction('剪切(&T)', self)
        cut_action.setShortcut('Ctrl+X')
        cut_action.triggered.connect(self.text_edit.cut)
        edit_menu.addAction(cut_action)
        
        # 复制
        copy_action = QAction('复制(&C)', self)
        copy_action.setShortcut('Ctrl+C')
        copy_action.triggered.connect(self.text_edit.copy)
        edit_menu.addAction(copy_action)
        
        # 粘贴
        paste_action = QAction('粘贴(&P)', self)
        paste_action.setShortcut('Ctrl+V')
        paste_action.triggered.connect(self.text_edit.paste)
        edit_menu.addAction(paste_action)
        
        # 全选
        select_all_action = QAction('全选(&A)', self)
        select_all_action.setShortcut('Ctrl+A')
        select_all_action.triggered.connect(self.text_edit.selectAll)
        edit_menu.addAction(select_all_action)
        
        # 查找替换菜单
        find_menu = menubar.addMenu('查找(&F)')
        
        # 查找
        find_action = QAction('查找(&F)', self)
        find_action.setShortcut('Ctrl+F')
        find_action.triggered.connect(self.findText)
        find_menu.addAction(find_action)
        
        # 替换
        replace_action = QAction('替换(&R)', self)
        replace_action.setShortcut('Ctrl+H')
        replace_action.triggered.connect(self.replaceText)
        find_menu.addAction(replace_action)
        
        # 格式菜单
        format_menu = menubar.addMenu('格式(&M)')
        
        # 字体设置
        font_action = QAction('字体(&F)', self)
        font_action.triggered.connect(self.setFont)
        format_menu.addAction(font_action)
        
        # 主题菜单
        theme_menu = menubar.addMenu('主题(&T)')
        
        # 默认主题
        default_theme = QAction('默认主题', self, checkable=True)
        default_theme.setChecked(True)
        default_theme.triggered.connect(lambda: self.changeTheme('default'))
        theme_menu.addAction(default_theme)
        
        # 深色主题
        dark_theme = QAction('深色主题', self, checkable=True)
        dark_theme.triggered.connect(lambda: self.changeTheme('dark'))
        theme_menu.addAction(dark_theme)
        
    def createToolBars(self):
        # 主工具栏
        toolbar = self.addToolBar('Main')
        
        # 新建
        new_btn = QAction('新建', self)
        new_btn.triggered.connect(self.newFile)
        toolbar.addAction(new_btn)
        
        # 打开
        open_btn = QAction('打开', self)
        open_btn.triggered.connect(self.openFile)
        toolbar.addAction(open_btn)
        
        # 保存
        save_btn = QAction('保存', self)
        save_btn.triggered.connect(self.saveFile)
        toolbar.addAction(save_btn)
        
        # 分割线
        toolbar.addSeparator()
        
        # 撤销
        undo_btn = QAction('撤销', self)
        undo_btn.triggered.connect(self.text_edit.undo)
        toolbar.addAction(undo_btn)
        
        # 重做
        redo_btn = QAction('重做', self)
        redo_btn.triggered.connect(self.text_edit.redo)
        toolbar.addAction(redo_btn)
        
        # 分割线
        toolbar.addSeparator()
        
        # 剪切
        cut_btn = QAction('剪切', self)
        cut_btn.triggered.connect(self.text_edit.cut)
        toolbar.addAction(cut_btn)
        
        # 复制
        copy_btn = QAction('复制', self)
        copy_btn.triggered.connect(self.text_edit.copy)
        toolbar.addAction(copy_btn)
        
        # 粘贴
        paste_btn = QAction('粘贴', self)
        paste_btn.triggered.connect(self.text_edit.paste)
        toolbar.addAction(paste_btn)
        
    def createStatusBar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # 添加状态标签
        self.status_label = QLabel('就绪')
        self.status_bar.addWidget(self.status_label)
        
        # 添加光标位置信息
        self.cursor_pos_label = QLabel('行: 1, 列: 1')
        self.status_bar.addPermanentWidget(self.cursor_pos_label)
        
        # 连接文本变化事件以更新光标位置
        self.text_edit.cursorPositionChanged.connect(self.updateCursorPosition)
        
    def newFile(self):
        """新建文件"""
        self.text_edit.clear()
        self.current_file_path = ''
        self.setWindowTitle('云墨笔记 - Yunmo Note - 新建文件')
        self.status_label.setText('新建文件')
        
    def openFile(self):
        """打开文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, '打开文件', '', 
            '文本文件 (*.txt);;Python文件 (*.py);;所有文件 (*)'
        )
        
        if file_path:
            try:
                file = QFile(file_path)
                if file.open(QFile.OpenModeFlag.ReadOnly | QFile.OpenModeFlag.Text):
                    stream = QTextStream(file)
                    content = stream.readAll()
                    self.text_edit.setPlainText(content)
                    self.current_file_path = file_path
                    self.setWindowTitle(f'云墨笔记 - {file_path}')
                    self.status_label.setText(f'已打开: {file_path}')
            except Exception as e:
                QMessageBox.critical(self, '错误', f'无法打开文件: {str(e)}')
                
    def saveFile(self):
        """保存文件"""
        if self.current_file_path:
            try:
                with open(self.current_file_path, 'w', encoding='utf-8') as file:
                    file.write(self.text_edit.toPlainText())
                    self.status_label.setText(f'已保存: {self.current_file_path}')
            except Exception as e:
                QMessageBox.critical(self, '错误', f'无法保存文件: {str(e)}')
        else:
            self.saveAsFile()
            
    def saveAsFile(self):
        """另存为文件"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, '另存为', '', 
            '文本文件 (*.txt);;Python文件 (*.py);;所有文件 (*)'
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as file:
                    file.write(self.text_edit.toPlainText())
                    self.current_file_path = file_path
                    self.setWindowTitle(f'云墨笔记 - {file_path}')
                    self.status_label.setText(f'已保存: {file_path}')
            except Exception as e:
                QMessageBox.critical(self, '错误', f'无法保存文件: {str(e)}')
                
    def findText(self):
        """查找文本"""
        # 这里可以实现查找对话框
        QMessageBox.information(self, '查找', '查找功能将在后续版本中实现')
        
    def replaceText(self):
        """替换文本"""
        # 这里可以实现替换对话框
        QMessageBox.information(self, '替换', '替换功能将在后续版本中实现')
        
    def setFont(self):
        """设置字体"""
        # 这里可以实现字体选择对话框
        QMessageBox.information(self, '字体', '字体设置功能将在后续版本中实现')
        
    def changeTheme(self, theme_name):
        """更改主题"""
        if theme_name == 'dark':
            # 设置深色主题样式
            self.setStyleSheet("""
                QMainWindow {
                    background-color: #2d2d2d;
                }
                QTextEdit {
                    background-color: #1e1e1e;
                    color: #dcdcdc;
                    border: 1px solid #3d3d3d;
                }
                QMenuBar {
                    background-color: #333333;
                    color: white;
                }
                QMenuBar::item {
                    background: transparent;
                }
                QMenuBar::item:selected {
                    background: #555555;
                }
                QToolBar {
                    background-color: #333333;
                    border: 1px solid #555555;
                }
                QStatusBar {
                    background-color: #333333;
                    color: white;
                }
            """)
        elif theme_name == 'default':
            # 恢复默认主题
            self.setStyleSheet("")
    
    def updateCursorPosition(self):
        """更新光标位置显示"""
        cursor = self.text_edit.textCursor()
        line = cursor.blockNumber() + 1
        col = cursor.columnNumber() + 1
        self.cursor_pos_label.setText(f'行: {line}, 列: {col}')
        
    def closeEvent(self, event):
        """关闭事件处理"""
        # 检查是否有未保存的更改
        if self.text_edit.document().isModified():
            reply = QMessageBox.question(
                self, '确认', '文档已被修改，是否保存?',
                QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel
            )
            
            if reply == QMessageBox.StandardButton.Save:
                self.saveFile()
                event.accept()
            elif reply == QMessageBox.StandardButton.Discard:
                event.accept()
            else:
                event.ignore()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName('云墨笔记')
    app.setOrganizationName('Yunmo')
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == '__main__':
    main()