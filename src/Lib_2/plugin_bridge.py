"""
云墨笔记 - 插件桥接模块
包含 PluginBridge 类
"""

from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *
import json
import uuid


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