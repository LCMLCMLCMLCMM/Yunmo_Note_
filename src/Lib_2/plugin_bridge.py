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
云墨笔记 - 插件桥接模块
包含 PluginBridge 类
"""

from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *
import json
import uuid
import subprocess
import os
import sys
import importlib.util


class PluginBridge(QObject):
    """
    与 Node.js 插件进程通过行式 JSON 协议通信。
    插件向 stdout 输出 JSON 行，主进程读取并执行 GUI 命令。
    主进程向插件 stdin 发送事件 JSON 行，插件可返回带 req_id 的 response。
    支持命令示例：
      {"cmd":"set_qss","qss":"..."}
      {"cmd":"add_menu_item","id":"m1","path":"插件","label":"SayTime"}
      {"cmd":"add_toolbar","id":"tb1","label":"Tools"}
      {"cmd":"add_widget","id":"w1","type":"button","label":"ClickMe","parent":"tb1","callback":true}
      {"cmd":"open_window","id":"win1","title":"Sub","structure":[ ... nested widgets ... ]}
      {"cmd":"event_response","req_id":"...", "result": {...}}
    """
    commandReceived = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.process = None
        self.widgets = {}   # id -> QWidget/QAction/QToolBar etc.
        self.pending = {}   # req_id -> result
        self._buffer = ""
        self.main_window = parent  # 保存对主窗口的引用

    def start_plugin(self, plugin_path):
        self.stop_plugin()
        self.process = QProcess(self)
        # 要求系统 PATH 中存在 node，可自定义完整路径
        self.process.setProgram("node")
        self.process.setArguments([plugin_path])
        self.process.setProcessChannelMode(QProcess.ProcessChannelMode.SeparateChannels)
        self.process.readyReadStandardOutput.connect(self._on_stdout)
        self.process.readyReadStandardError.connect(self._on_stderr)
        self.process.started.connect(lambda: print(f"Node plugin started: {plugin_path}"))
        self.process.start()
        if not self.process.waitForStarted(3000):
            return False, "无法启动 Node 进程，检查 Node 是否已安装并在 PATH 中"
        # 发送 init 事件（非阻塞）
        self.send({"event": "init", "app": "Yunmo", "time": QDateTime.currentDateTime().toString(Qt.DateFormat.ISODate)})
        return True, "插件已启动"

    def stop_plugin(self):
        if self.process:
            try:
                if self.process.state() != QProcess.ProcessState.NotRunning:
                    self.process.kill()
                    self.process.waitForFinished(1000)
            except Exception:
                pass
        self.process = None
        self.widgets.clear()
        self.pending.clear()

    def _on_stderr(self):
        err = bytes(self.process.readAllStandardError()).decode('utf-8', errors='ignore')
        if err.strip():
            print("Plugin STDERR:", err)

    def _on_stdout(self):
        data = bytes(self.process.readAllStandardOutput()).decode('utf-8', errors='ignore')
        # 支持多行数据，把每一行当作一个 JSON 对象
        lines = (self._buffer + data).splitlines()
        if data.endswith("\n") or data.endswith("\r"):
            self._buffer = ""
        else:
            # 最后一行可能不完整，保留
            if lines:
                self._buffer = lines.pop()
        for line in lines:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except Exception as e:
                print("无法解析插件输出行为 JSON:", line, e)
                continue
            # 在 Qt 主线程中处理命令
            QTimer.singleShot(0, lambda m=msg: self.commandReceived.emit(m))

    def send(self, obj, expect_response=False, timeout=5000):
        if not self.process:
            return None
        req_id = str(uuid.uuid4())
        if isinstance(obj, dict):
            obj['req_id'] = req_id
        else:
            obj = {"payload": obj, "req_id": req_id}
        s = json.dumps(obj, ensure_ascii=False)
        try:
            self.process.write((s + "\n").encode('utf-8'))
            self.process.waitForBytesWritten(1000)
        except Exception as e:
            print("发送到插件失败:", e)
            return None
        if expect_response:
            loop = QEventLoop()
            self.pending[req_id] = None
            # 检查定时器
            timer = QTimer()
            timer.setInterval(50)
            timer.timeout.connect(lambda: loop.quit() if self.pending.get(req_id) is not None else None)
            timer.start()
            # 超时后退出
            QTimer.singleShot(timeout, loop.quit)
            loop.exec()
            timer.stop()
            resp = self.pending.pop(req_id, None)
            return resp
        return None

    def handle_plugin_response(self, msg):
        # 插件返回带 req_id 的响应
        req_id = msg.get("req_id")
        if req_id and req_id in self.pending:
            self.pending[req_id] = msg.get("result", msg)
        else:
            # 未匹配的消息交给上层处理（例如命令）
            self.commandReceived.emit(msg)
    
    def get_selected_text(self):
        """获取主编辑器中选中的文本"""
        if self.main_window and hasattr(self.main_window, 'text_edit'):
            cursor = self.main_window.text_edit.textCursor()
            selected_text = cursor.selectedText()
            return selected_text
        return ""
    
    def get_current_file_content(self):
        """获取当前文件的全部内容"""
        if self.main_window and hasattr(self.main_window, 'text_edit'):
            return self.main_window.text_edit.toPlainText()
        return ""
    
    def get_current_file_info(self):
        """获取当前文件的信息"""
        if self.main_window:
            return {
                'filePath': getattr(self.main_window, 'current_file_path', ''),
                'fileName': os.path.basename(getattr(self.main_window, 'current_file_path', 'Untitled'))
            }
        return {'filePath': '', 'fileName': 'Untitled'}
    
    def execute_cmd_command(self, command):
        """执行 CMD 命令"""
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            return {
                'success': True,
                'output': result.stdout,
                'error': result.stderr,
                'exitCode': result.returncode,
                'command': command
            }
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'output': '',
                'error': '命令执行超时',
                'exitCode': -1,
                'command': command
            }
        except Exception as e:
            return {
                'success': False,
                'output': '',
                'error': str(e),
                'exitCode': -1,
                'command': command
            }
    
    def import_python_library(self, library_path):
        """导入 Python 库"""
        try:
            if not os.path.exists(library_path):
                return {
                    'success': False,
                    'message': f'库文件不存在: {library_path}'
                }
            
            # 获取文件扩展名判断类型
            _, ext = os.path.splitext(library_path)
            
            if ext.lower() == '.py':
                # Python 源文件
                module_name = os.path.basename(library_path)[:-3]  # 移除 .py 扩展名
                spec = importlib.util.spec_from_file_location(module_name, library_path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                # 将模块添加到 sys.modules 中
                sys.modules[module_name] = module
                
                return {
                    'success': True,
                    'message': f'成功导入 Python 模块: {module_name}'
                }
            elif ext.lower() in ['.pyd', '.so']:
                # Python 扩展库
                module_name = os.path.basename(library_path).split('.')[0]
                spec = importlib.util.spec_from_file_location(module_name, library_path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                sys.modules[module_name] = module
                
                return {
                    'success': True,
                    'message': f'成功导入 Python 扩展: {module_name}'
                }
            else:
                return {
                    'success': False,
                    'message': f'不支持的库文件类型: {ext}'
                }
        except Exception as e:
            return {
                'success': False,
                'message': f'导入失败: {str(e)}'
            }
    
    def get_plugin_lib_path(self):
        """获取插件库路径"""
        plugin_lib_dir = os.path.join(os.getcwd(), 'plugin_lib')
        if not os.path.exists(plugin_lib_dir):
            os.makedirs(plugin_lib_dir, exist_ok=True)
        return plugin_lib_dir