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

from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *

import traceback


class GUIBuilder:
    """Build Qt widgets from declarative JSON structures received from Node plugins.

    Supported node types: Window, DockWidget, VBox, HBox, Label, Button, LineEdit,
    ComboBox, Custom (for raw HTML or plugin-owned container), Separator.

    The builder maps plugin element ids to actual QWidget/QAction objects so events
    can be routed back to the plugin host.
    """

    def __init__(self, main_window: QMainWindow, plugin_host):
        self.main_window = main_window
        self.plugin_host = plugin_host
        # plugin_path -> { element_id: widget }
        self.registry = {}

    def handle_plugin_message(self, plugin_path: str, msg: dict):
        """Dispatch common plugin messages to handlers."""
        try:
            method = msg.get('method') or msg.get('cmd') or msg.get('action')
            if not method:
                # maybe it's an event response with req_id
                return
            if method == 'gui_create' or method == 'create_gui':
                params = msg.get('params') or msg
                gui_id = params.get('id') or 'from_plugin'
                parent_hint = params.get('parent', 'dock')
                structure = params.get('structure') or params.get('structure')
                widget = self.build(plugin_path, structure)
                if parent_hint == 'dock':
                    dock = QDockWidget(params.get('title', gui_id), self.main_window)
                    dock.setWidget(widget)
                    self.main_window.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, dock)
                    # store dock by id
                    self._ensure_registry(plugin_path)[gui_id] = dock
                elif parent_hint == 'main':
                    # set central? not recommended; provide open_window instead
                    win = QWidget()
                    layout = QVBoxLayout()
                    layout.addWidget(widget)
                    win.setLayout(layout)
                    self.main_window.setCentralWidget(win)
                    self._ensure_registry(plugin_path)[gui_id] = win
                else:
                    # fallback: create dock
                    dock = QDockWidget(params.get('title', gui_id), self.main_window)
                    dock.setWidget(widget)
                    self.main_window.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, dock)
                    self._ensure_registry(plugin_path)[gui_id] = dock
                return
            if method == 'set_qss':
                params = msg.get('params') or msg
                qss = params.get('qss', '')
                scope = params.get('scope', 'global')
                if scope == 'global':
                    self.main_window.setStyleSheet(qss)
                else:
                    # plugin scoped styles not deeply supported; apply globally for now
                    self.main_window.setStyleSheet(qss)
                return
            if method == 'add_toolbar':
                params = msg.get('params') or msg
                tbid = params.get('id', 'tb-' + str(len(self._ensure_registry(plugin_path))))
                toolbar = QToolBar(params.get('label', tbid), self.main_window)
                for item in params.get('items', []):
                    if item.get('type') == 'action':
                        act = QAction(item.get('label', 'act'), self.main_window)
                        if item.get('on_trigger'):
                            # bind to send event back to plugin
                            act.triggered.connect(lambda checked=False, p=plugin_path, eid=item.get('id'), handler=item.get('on_trigger'): self._emit_event(p, eid, 'trigger', handler))
                        toolbar.addAction(act)
                        self._ensure_registry(plugin_path)[item.get('id', act)] = act
                    elif item.get('type') == 'separator':
                        toolbar.addSeparator()
                self.main_window.addToolBar(toolbar)
                self._ensure_registry(plugin_path)[tbid] = toolbar
                return
            if method == 'add_menu':
                params = msg.get('params') or msg
                path = params.get('path', 'Plugins')
                parts = path.split('/') if '/' in path else [path]
                menu_bar = self.main_window.menuBar()
                menu = None
                for part in parts:
                    if menu is None:
                        # top-level
                        menu = None
                        # find existing or create
                        existing = None
                        for a in menu_bar.actions():
                            if a.text().strip() == part:
                                existing = a
                                break
                        if existing:
                            menu = existing.menu()
                        else:
                            menu = menu_bar.addMenu(part)
                    else:
                        sub = menu.addMenu(part)
                        menu = sub
                # add items
                for item in params.get('items', []):
                    act = QAction(item.get('label', 'item'), self.main_window)
                    if item.get('on_trigger'):
                        act.triggered.connect(lambda checked=False, p=plugin_path, eid=item.get('id'), handler=item.get('on_trigger'): self._emit_event(p, eid, 'trigger', handler))
                    menu.addAction(act)
                    self._ensure_registry(plugin_path)[item.get('id', act)] = act
                return
            if method == 'open_window':
                params = msg.get('params') or msg
                structure = params.get('structure') or {}
                title = params.get('title', 'PluginWindow')
                dialog = QDialog(self.main_window)
                dialog.setWindowTitle(title)
                widget = self.build(plugin_path, structure)
                layout = QVBoxLayout()
                layout.addWidget(widget)
                dialog.setLayout(layout)
                dialog.show()
                self._ensure_registry(plugin_path)[params.get('id', title)] = dialog
                return
        except Exception as e:
            print('Error handling plugin message:', e)
            traceback.print_exc()

    def _emit_event(self, plugin_path, element_id, event_name, handler_name=None, extra=None):
        msg = {
            'type': 'event',
            'method': 'gui_event',
            'params': {
                'element_id': element_id,
                'event': event_name,
                'handler': handler_name,
                'extra': extra
            }
        }
        try:
            self.plugin_host.send_to_plugin(plugin_path, msg)
        except Exception as e:
            print('Failed to send event to plugin:', e)

    def _ensure_registry(self, plugin_path):
        if plugin_path not in self.registry:
            self.registry[plugin_path] = {}
        return self.registry[plugin_path]

    def build(self, plugin_path, node: dict, parent=None):
        """Recursively build widgets from a declarative node."""
        if node is None:
            return QLabel('')
        ntype = node.get('type', '').lower()
        eid = node.get('id')
        try:
            if ntype == 'label':
                w = QLabel(node.get('text', ''))
                if eid:
                    self._ensure_registry(plugin_path)[eid] = w
                return w
            if ntype == 'button' or ntype == 'pushbutton':
                btn = QPushButton(node.get('text', 'Button'))
                if node.get('on_click'):
                    btn.clicked.connect(lambda checked=False, p=plugin_path, eid=eid, handler=node.get('on_click'): self._emit_event(p, eid, 'click', handler))
                if eid:
                    self._ensure_registry(plugin_path)[eid] = btn
                return btn
            if ntype == 'lineedit' or ntype == 'input':
                le = QLineEdit()
                le.setPlaceholderText(node.get('placeholder', ''))
                if eid:
                    self._ensure_registry(plugin_path)[eid] = le
                return le
            if ntype == 'hbox' or ntype == 'h':
                w = QWidget()
                layout = QHBoxLayout()
                w.setLayout(layout)
                for child in node.get('children', []):
                    layout.addWidget(self.build(plugin_path, child, w))
                if eid:
                    self._ensure_registry(plugin_path)[eid] = w
                return w
            if ntype == 'vbox' or ntype == 'v':
                w = QWidget()
                layout = QVBoxLayout()
                w.setLayout(layout)
                for child in node.get('children', []):
                    layout.addWidget(self.build(plugin_path, child, w))
                if eid:
                    self._ensure_registry(plugin_path)[eid] = w
                return w
            if ntype == 'dockwidget' or ntype == 'dock':
                # build inner widget
                inner = QWidget()
                layout = QVBoxLayout()
                inner.setLayout(layout)
                for child in node.get('children', []):
                    layout.addWidget(self.build(plugin_path, child, inner))
                if eid:
                    self._ensure_registry(plugin_path)[eid] = inner
                return inner
            # default: try children in a vbox
            w = QWidget()
            layout = QVBoxLayout()
            w.setLayout(layout)
            for child in node.get('children', []):
                layout.addWidget(self.build(plugin_path, child, w))
            if eid:
                self._ensure_registry(plugin_path)[eid] = w
            return w
        except Exception as e:
            print('Error building node:', e)
            traceback.print_exc()
            return QLabel('Error building widget')
