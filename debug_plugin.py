#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
调试插件管理功能
"""

import sys
import os

# 添加当前目录到模块搜索路径
current_dir = os.path.dirname(os.path.abspath('D:/XM/YUNMONOTE'))
src_dir = os.path.join(current_dir, 'src')
lib_1_path = os.path.join(src_dir, 'lib_1')
lib_2_path = os.path.join(src_dir, 'Lib_2')

sys.path.insert(0, lib_1_path)
sys.path.insert(0, lib_2_path)

print("Current working directory:", os.getcwd())
print("Current file directory:", current_dir)

try:
    from dialogs import PluginManagementDialog
    print("✓ PluginManagementDialog imported successfully")
except ImportError as e:
    print(f"✗ Import error: {e}")
    import traceback
    traceback.print_exc()

try:
    from PyQt6.QtWidgets import QApplication, QWidget
    app = QApplication(sys.argv)
    
    # 创建一个虚拟父窗口
    parent_window = QWidget()
    dialog = PluginManagementDialog(parent_window)
    print("✓ PluginManagementDialog instantiated successfully")
    
    # 尝试调用方法
    dialog.refreshPluginList()
    print("✓ refreshPluginList() executed successfully")
    
except Exception as e:
    print(f"✗ Error during instantiation or method call: {e}")
    import traceback
    traceback.print_exc()

# 检查插件目录是否存在
plugins_dir = os.path.join(os.getcwd(), "plugins")
print(f"Plugins directory exists: {os.path.exists(plugins_dir)}")
if os.path.exists(plugins_dir):
    print(f"Files in plugins directory: {os.listdir(plugins_dir)}")

# 检查源码目录中的plugins目录
src_plugins_dir = os.path.join(src_dir, "plugins")
print(f"Src plugins directory exists: {os.path.exists(src_plugins_dir)}")
if os.path.exists(src_plugins_dir):
    print(f"Files in src plugins directory: {os.listdir(src_plugins_dir)}")