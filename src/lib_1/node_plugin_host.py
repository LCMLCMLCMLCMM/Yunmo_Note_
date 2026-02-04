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

import os
import json
from PyQt6.QtCore import QObject, QProcess


class NodePluginHost(QObject):
    """Manage Node.js plugin processes (NDJSON over stdio).

    Each plugin is started via `node <plugin_path>` and communicates by
    sending one JSON object per line to stdout/stderr. Incoming JSON lines
    are delivered to the registered message handler as: handler(plugin_path, msg_dict).
    """

    class _Plugin:
        def __init__(self, path, process: QProcess):
            self.path = path
            self.process = process
            self.buffer = ""

    def __init__(self, main_window=None, node_binary='node'):
        super().__init__()
        self.main_window = main_window
        self.node_binary = node_binary
        self.plugins = {}  # path -> _Plugin
        self._message_handler = None

    def set_message_handler(self, handler):
        """handler(plugin_path: str, msg: dict)"""
        self._message_handler = handler

    def launch_plugin(self, plugin_path: str):
        """Start a Node.js plugin. Returns plugin object or None on failure."""
        if not os.path.exists(plugin_path):
            raise FileNotFoundError(plugin_path)
        if plugin_path in self.plugins:
            return self.plugins[plugin_path]

        proc = QProcess(self)
        proc.setProgram(self.node_binary)
        proc.setArguments([plugin_path])
        proc.setProcessChannelMode(QProcess.ProcessChannelMode.SeparateChannels)
        proc.readyReadStandardOutput.connect(lambda p=plugin_path: self._on_stdout(p))
        proc.readyReadStandardError.connect(lambda p=plugin_path: self._on_stderr(p))
        proc.started.connect(lambda: print(f"Node plugin started: {plugin_path}"))
        proc.finished.connect(lambda code, status, p=plugin_path: self._on_finished(p, code, status))
        proc.start()
        if not proc.waitForStarted(3000):
            raise RuntimeError("Failed to start node process; ensure 'node' is on PATH")

        plugin = NodePluginHost._Plugin(plugin_path, proc)
        self.plugins[plugin_path] = plugin
        return plugin

    def _on_stderr(self, plugin_path):
        plugin = self.plugins.get(plugin_path)
        if not plugin:
            return
        data = bytes(plugin.process.readAllStandardError()).decode('utf-8', errors='ignore')
        if data.strip():
            print(f"[plugin stderr] {plugin_path}: {data}")

    def _on_stdout(self, plugin_path):
        plugin = self.plugins.get(plugin_path)
        if not plugin:
            return
        data = bytes(plugin.process.readAllStandardOutput()).decode('utf-8', errors='ignore')
        if not data:
            return
        # accumulate and split lines (NDJSON framing)
        text = plugin.buffer + data
        lines = text.splitlines()
        # If last char wasn't newline, keep remainder
        if not (data.endswith('\n') or data.endswith('\r')):
            plugin.buffer = lines.pop() if lines else ''
        else:
            plugin.buffer = ''
        for line in lines:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except Exception as e:
                print(f"Failed to parse JSON from plugin {plugin_path}: {e} -- line: {line}")
                continue
            # deliver to handler
            try:
                if self._message_handler:
                    self._message_handler(plugin_path, msg)
            except Exception as e:
                print(f"Error in plugin message handler: {e}")

    def _on_finished(self, plugin_path, exit_code, exit_status):
        print(f"Plugin finished: {plugin_path} exit={exit_code} status={exit_status}")
        # cleanup
        if plugin_path in self.plugins:
            del self.plugins[plugin_path]

    def send_to_plugin(self, plugin_path: str, obj: dict):
        """Send a JSON object as one line to plugin stdin."""
        plugin = self.plugins.get(plugin_path)
        if not plugin:
            raise RuntimeError("Plugin not running: %s" % plugin_path)
        try:
            s = json.dumps(obj, ensure_ascii=False)
            plugin.process.write((s + "\n").encode('utf-8'))
            plugin.process.waitForBytesWritten(1000)
        except Exception as e:
            print(f"Failed to send to plugin {plugin_path}: {e}")

    def stop_all(self):
        for ppath, plugin in list(self.plugins.items()):
            try:
                if plugin.process.state() != QProcess.ProcessState.NotRunning:
                    plugin.process.kill()
                    plugin.process.waitForFinished(1000)
            except Exception:
                pass
        self.plugins.clear()
