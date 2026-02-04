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

This software in this version is an open software.
Commercial use and redistribution are strictly prohibited.
If you mention this software, please provide the original repository address.
Do not upload this software to other cloud platforms.
Domestic mirror download methods will be provided when the first release is published
(expected to be hosted on lanzou.com, Quark, Alibaba Cloud Disk, etc.).
"""

"""
云墨笔记 - 对话框模块
包含各种对话框类
"""

from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *
from advanced_text_edit import *


class FindReplaceDialog(QDialog):
    """查找和替换对话框"""
    def __init__(self, parent=None, text_edit=None, replace_mode=False):
        super().__init__(parent)
        self.text_edit = text_edit
        self.replace_mode = replace_mode
        self.initUI()
        
    def initUI(self):
        self.setWindowTitle('查找' + ('和替换' if self.replace_mode else ''))
        self.setModal(True)
        layout = QVBoxLayout()
        
        # 查找部分
        find_layout = QHBoxLayout()
        find_layout.addWidget(QLabel('查找:'))
        self.find_input = QLineEdit()
        find_layout.addWidget(self.find_input)
        layout.addLayout(find_layout)
        
        # 替换部分（仅在替换模式下显示）
        if self.replace_mode:
            replace_layout = QHBoxLayout()
            replace_layout.addWidget(QLabel('替换为:'))
            self.replace_input = QLineEdit()
            replace_layout.addWidget(self.replace_input)
            layout.addLayout(replace_layout)
        
        # 选项
        self.case_sensitive = QCheckBox('区分大小写')
        layout.addWidget(self.case_sensitive)
        
        # 按钮
        button_layout = QHBoxLayout()
        self.find_button = QPushButton('查找下一个')
        self.find_button.clicked.connect(self.find_next)
        button_layout.addWidget(self.find_button)
        
        if self.replace_mode:
            self.replace_button = QPushButton('替换')
            self.replace_button.clicked.connect(self.replace_current)
            button_layout.addWidget(self.replace_button)
            
            self.replaceAll_button = QPushButton('全部替换')
            self.replaceAll_button.clicked.connect(self.replace_all)
            button_layout.addWidget(self.replaceAll_button)
        
        self.close_button = QPushButton('关闭')
        self.close_button.clicked.connect(self.close)
        button_layout.addWidget(self.close_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
        
    def find_next(self):
        """查找下一个匹配项"""
        text_to_find = self.find_input.text()
        if not text_to_find:
            return
            
        cursor = self.text_edit.textCursor()
        flags = QTextDocument.FindFlag(0)
        if self.case_sensitive.isChecked():
            flags |= QTextDocument.FindFlag.FindCaseSensitively
            
        found = self.text_edit.find(text_to_find, flags)
        if not found:
            QMessageBox.information(self, '查找', '找不到指定的文本')
    
    def replace_current(self):
        """替换当前选中的文本"""
        if self.replace_mode and self.text_edit.textCursor().hasSelection():
            self.text_edit.insertPlainText(self.replace_input.text())
            self.find_next()  # 继续查找下一个
    
    def replace_all(self):
        """替换所有匹配的文本"""
        if not self.replace_mode:
            return
            
        text_to_find = self.find_input.text()
        text_to_replace = self.replace_input.text()
        if not text_to_find:
            return
            
        document = self.text_edit.document()
        cursor = QTextCursor(document)
        
        # 移动到文档开头
        cursor.movePosition(QTextCursor.MoveOperation.Start)
        
        count = 0
        flags = QTextDocument.FindFlag(0)
        if self.case_sensitive.isChecked():
            flags |= QTextDocument.FindFlag.FindCaseSensitively
            
        # 循环替换所有匹配项
        while True:
            found = self.text_edit.find(text_to_find, flags)
            if found and self.text_edit.textCursor().hasSelection():
                self.text_edit.insertPlainText(text_to_replace)
                count += 1
            else:
                break
                
        QMessageBox.information(self, '替换完成', f'共替换了 {count} 处匹配项')


class PluginManagementDialog(QDialog):
    """插件管理对话框"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.initUI()

    def initUI(self):
        self.setWindowTitle('插件管理')
        self.resize(500, 400)

        layout = QVBoxLayout()

        # 插件列表
        self.plugin_list = QListWidget()
        self.refreshPluginList()
        layout.addWidget(self.plugin_list)

        # 按钮布局
        button_layout = QHBoxLayout()

        self.refresh_btn = QPushButton('刷新')
        self.refresh_btn.clicked.connect(self.refreshPluginList)
        button_layout.addWidget(self.refresh_btn)

        self.delete_btn = QPushButton('删除')
        self.delete_btn.clicked.connect(self.deleteSelectedPlugin)
        button_layout.addWidget(self.delete_btn)

        self.close_btn = QPushButton('关闭')
        self.close_btn.clicked.connect(self.close)
        button_layout.addWidget(self.close_btn)

        layout.addLayout(button_layout)
        self.setLayout(layout)

    def refreshPluginList(self):
        """刷新插件列表（仅 .js）"""
        self.plugin_list.clear()
        # 使用与主程序一致的插件目录路径
        plugins_dir = os.path.join(os.getcwd(), "plugins")
        items = []
        if os.path.exists(plugins_dir):
            for f in os.listdir(plugins_dir):
                if f.lower().endswith('.js'):
                    items.append(f)
        self.plugin_list.addItems(items)

    def deleteSelectedPlugin(self):
        """删除选中的插件"""
        selected_items = self.plugin_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, '警告', '请先选择要删除的插件')
            return

        for item in selected_items:
            plugin_name = item.text()
            reply = QMessageBox.question(
                self, '确认删除', f'确定要删除插件 {plugin_name} 吗？',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                # 使用与主程序一致的插件目录路径
                plugin_path = os.path.join(os.getcwd(), "plugins", plugin_name)
                try:
                    os.remove(plugin_path)
                    self.plugin_list.takeItem(self.plugin_list.row(item))
                    QMessageBox.information(self, '成功', f'插件 {plugin_name} 已删除')
                except Exception as e:
                    QMessageBox.critical(self, '错误', f'删除插件失败: {str(e)}')
