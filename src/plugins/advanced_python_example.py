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
高级 Python 示例
演示云墨笔记 Python 终端插件的高级功能
"""

import sys
import os

print("=== 云墨笔记 Python 终端高级示例 ===")

# 1. 添加插件库路径并导入示例库
plugin_lib_path = os.path.join(os.getcwd(), 'plugin_lib')
if os.path.exists(plugin_lib_path):
    sys.path.insert(0, plugin_lib_path)
    print(f"已添加插件库路径: {plugin_lib_path}")
else:
    print(f"插件库路径不存在: {plugin_lib_path}")

try:
    import example_utils
    print("成功导入 example_utils 库")
    
    # 使用库中的函数
    print(f"问候: {example_utils.greet('云墨笔记用户')}")
    print(f"5的平方: {example_utils.calculate_square(5)}")
    print(f"反转字符串 'Python': {example_utils.reverse_string('Python')}")
    print(f"斐波那契数列前10项: {example_utils.get_fibonacci(10)}")
    
    # 使用计算器类
    calc = example_utils.Calculator()
    print(f"计算器 - 15 + 7 = {calc.add(15, 7)}")
    print(f"计算器 - 15 - 7 = {calc.subtract(15, 7)}")
    print(f"计算器 - 15 * 7 = {calc.multiply(15, 7)}")
    print(f"计算器 - 15 / 3 = {calc.divide(15, 3)}")
    
    # 使用其他工具函数
    print(f"格式化字节: {example_utils.format_bytes(1024*1024*5)}")  # 5MB
    print(f"29是否为质数: {example_utils.is_prime(29)}")
    
except ImportError as e:
    print(f"导入 example_utils 失败: {e}")
except Exception as e:
    print(f"使用 example_utils 时出错: {e}")

print("\n=== 系统信息 ===")
import platform
print(f"操作系统: {platform.system()} {platform.release()}")
print(f"Python 版本: {platform.python_version()}")
print(f"计算机架构: {platform.machine()}")

print("\n=== 当前工作目录 ===")
print(f"当前路径: {os.getcwd()}")
print(f"目录内容: {os.listdir('.')[:10]}...")  # 只显示前10个项目

print("\n=== 环境变量 ===")
print(f"Python 可执行文件: {sys.executable}")
print(f"Python 路径: {sys.path[:3]}...")  # 只显示前3个项目

print("\n=== 数学运算示例 ===")
import math
print(f"π 的值: {math.pi:.6f}")
print(f"e 的值: {math.e:.6f}")
print(f"√16 = {math.sqrt(16)}")
print(f"log(100) = {math.log(100)}")

print("\n=== 完成 ===")
print("此示例演示了云墨笔记 Python 终端插件的强大功能。")