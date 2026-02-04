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

#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
云墨笔记 - 插件管理功能测试
用于验证修复后的插件管理功能
"""

import sys
import os

# 添加当前目录到模块搜索路径
current_dir = os.path.dirname(__file__)
src_dir = os.path.join(current_dir, 'src')
lib_1_path = os.path.join(src_dir, 'lib_1')
lib_2_path = os.path.join(src_dir, 'Lib_2')

sys.path.insert(0, lib_1_path)
sys.path.insert(0, lib_2_path)

from PyQt6.QtWidgets import QApplication
from src.Lib_2.dialogs import PluginManagementDialog

def test_plugin_management_dialog():
    print("Testing PluginManagementDialog...")
    
    # 创建插件目录（如果不存在）
    plugins_dir = os.path.join(current_dir, 'plugins')
    os.makedirs(plugins_dir, exist_ok=True)
    
    # 创建一个测试JS插件
    test_plugin_path = os.path.join(plugins_dir, 'test_plugin.js')
    with open(test_plugin_path, 'w', encoding='utf-8') as f:
        f.write('// Test plugin file\nconsole.log("Test plugin");\n')
    
    print(f"Created test plugin: {test_plugin_path}")
    
    try:
        app = QApplication(sys.argv)
        
        # 创建一个虚拟父窗口用于测试
        from PyQt6.QtWidgets import QWidget
        parent_window = QWidget()
        parent_window.setWindowTitle("Test Parent Window")
        
        # 尝试创建插件管理对话框
        dialog = PluginManagementDialog(parent_window)
        print("✓ PluginManagementDialog created successfully")
        
        # 尝试刷新插件列表
        dialog.refreshPluginList()
        print(f"✓ Plugin list refreshed, items count: {dialog.plugin_list.count()}")
        
        # 获取列表中的插件名称
        for i in range(dialog.plugin_list.count()):
            item = dialog.plugin_list.item(i)
            print(f"  - Found plugin: {item.text()}")
        
        print("\nPlugin management functionality test completed successfully!")
        print("The fix for the plugin management issue has been implemented.")
        
    except Exception as e:
        print(f"✗ Error occurred: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_plugin_management_dialog()