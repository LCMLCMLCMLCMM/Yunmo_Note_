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

import sys
import os
# 添加当前目录到模块搜索路径
current_dir = os.path.dirname(__file__)
lib_1_path = os.path.join(current_dir, 'lib_1')
lib_2_path = os.path.join(current_dir, 'Lib_2')

sys.path.insert(0, lib_1_path)
sys.path.insert(0, lib_2_path)

from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *
from advanced_text_edit import *
from syntax_checker import *
from config_manager import *
from plugin_manager import *
from preview_window import *
from system_integration import *

import psutil
import platform



# new imports for Node.js plugin host and GUI builder
import json
import uuid
from node_plugin_host import NodePluginHost
from gui_builder import GUIBuilder
from window_ui_features import WindowUIFeaturesMixin
from dialogs import FindReplaceDialog, PluginManagementDialog
from plugin_bridge import PluginBridge


class MainWindow(WindowUIFeaturesMixin, QMainWindow):
    def __init__(self, file_to_open=None):
        super().__init__()
        self.system_monitor_timer = None
        self.version_label = None
        self.ram_cpu_label = None
        self.file_to_open = file_to_open
        self.plugin_bridge = PluginBridge(self)  # 传递 self (MainWindow 实例) 给 PluginBridge
        self.plugin_bridge.commandReceived.connect(self._handle_plugin_command)
        # 记录当前运行的插件路径（仅支持单个活动插件）
        self.active_plugin_path = None
        self.initUI()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName('云墨笔记')
    app.setOrganizationName('Yunmo')

    # 检查是否有命令行参数传入文件名
    file_to_open = None
    if len(sys.argv) > 1:
        file_to_open = sys.argv[1]  # 获取第一个参数作为文件路径

    window = MainWindow(file_to_open)
    window.show()

    # Ensure plugins are stopped on application quit
    app.aboutToQuit.connect(window.shutdown_plugins)

    sys.exit(app.exec())


if __name__ == '__main__':
    main()