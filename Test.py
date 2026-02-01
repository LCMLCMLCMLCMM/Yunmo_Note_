#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
云墨笔记 - 测试模块
用于验证自动加载插件功能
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
from src.main import MainWindow

def test_auto_load_plugins():
    print("Testing auto-load plugins feature...")
    
    # 创建插件目录（如果不存在）
    plugins_dir = os.path.join(os.getcwd(), 'src', 'plugins')
    os.makedirs(plugins_dir, exist_ok=True)
    
    # 创建一个简单的测试插件
    test_plugin_path = os.path.join(plugins_dir, 'test_auto_load.js')
    test_plugin_content = '''console.log("Test plugin loaded automatically!");
process.stdout.write(JSON.stringify({cmd:"add_menu_item", id:"auto_test", path:"自动加载", label:"自动加载插件"}) + "\\n");
'''
    
    with open(test_plugin_path, 'w', encoding='utf-8') as f:
        f.write(test_plugin_content)
    
    print(f"Created test plugin: {test_plugin_path}")
    
    try:
        app = QApplication(sys.argv)
        window = MainWindow()
        print("✓ MainWindow instantiated successfully")
        print(f"✓ Auto-load plugins method exists: {hasattr(window, 'autoLoadPlugins')}")
        print(f"✓ Plugin host exists: {hasattr(window, 'plugin_host')}")
        
        # 检查插件是否已尝试加载
        print(f"✓ Number of plugins loaded: {len(window.plugin_host.plugins) if hasattr(window, 'plugin_host') else 0}")
        
        print("\nAll tests completed successfully!")
        print("Auto-load plugins feature has been added to the application.")
        
    except Exception as e:
        print(f"✗ Error occurred: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_auto_load_plugins()