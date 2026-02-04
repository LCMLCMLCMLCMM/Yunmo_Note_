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
云墨笔记 - MainWindow UI 功能模块
包含 MainWindow 类的各种 UI 相关方法
"""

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
import json
import uuid
from node_plugin_host import NodePluginHost
from gui_builder import GUIBuilder
import os


class WindowUIFeaturesMixin:
    """
    包含 MainWindow 类的 UI 功能方法的混入类
    """

    def initUI(self):
        self.setWindowTitle('云墨笔记 - Yunmo Note')
        
        # 从配置中恢复窗口大小
        width = config_manager.get("window_width", 800)
        height = config_manager.get("window_height", 600)
        self.resize(width, height)
        
        # 创建中央高级文本编辑区域
        self.text_edit = AdvancedTextEdit()
        self.setCentralWidget(self.text_edit)
        
        # 从配置中恢复字体设置
        font_family = config_manager.get("font_family", "Microsoft YaHei")
        font_size = config_manager.get("font_size", 10)
        font = QFont(font_family, font_size)
        self.text_edit.setFont(font)
        
        # 连接语法检查结果信号
        self.text_edit.syntax_check_result.connect(self.on_syntax_check_result)
        
        # 创建菜单栏
        self.createMenus()
        
        # 创建工具栏
        self.createToolBars()
        
        # 创建状态栏
        self.createStatusBar()

        # Initialise plugin host and GUI builder (Node.js plugins only)
        try:
            self.plugin_host = NodePluginHost(main_window=self)
            self.gui_builder = GUIBuilder(self, self.plugin_host)
            # plugin_host will call gui_builder.handle_plugin_message for incoming plugin messages
            self.plugin_host.set_message_handler(self.gui_builder.handle_plugin_message)
        except Exception as e:
            print('Failed to initialize plugin host or GUI builder:', e)

        #设置窗口图标（预留）
        #self.setWindowIcon(QIcon('assets/icon.png'))
        
        # 当前打开的文件路径
        self.current_file_path = ''
        
        # 从配置中恢复主题
        theme = config_manager.get("theme", "default")
        self.applyTheme(theme)
        
        # 如果有指定文件需要打开，则打开它
        if self.file_to_open and os.path.exists(self.file_to_open):
            self.openSpecificFile(self.file_to_open)
        
        # 自动加载所有JS插件
        self.autoLoadPlugins()
    
    def autoLoadPlugins(self):
        """自动加载所有JS插件"""
        plugins_dir = os.path.join(os.getcwd(), "plugins")
        if not os.path.exists(plugins_dir):
            # 如果插件目录不存在，创建它
            os.makedirs(plugins_dir, exist_ok=True)
            return

        # 获取所有.js文件
        js_files = []
        for filename in os.listdir(plugins_dir):
            if filename.lower().endswith('.js'):
                js_files.append(os.path.join(plugins_dir, filename))

        if not js_files:
            return  # 没有找到JS插件

        # 加载所有JS插件
        loaded_count = 0
        for plugin_path in js_files:
            try:
                proc = self.plugin_host.launch_plugin(plugin_path)
                if proc:
                    loaded_count += 1
                    print(f'自动加载插件成功: {plugin_path}')
                else:
                    print(f'自动加载插件失败: {plugin_path}')
            except Exception as e:
                print(f'加载插件时发生错误 {plugin_path}: {str(e)}')

        if loaded_count > 0:
            print(f'自动加载了 {loaded_count} 个插件')

    def createMenus(self):
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu('文件(&F)')
        
        # 新建文件
        new_action = QAction('新建(&N)', self)
        new_action.setShortcut('Ctrl+N')
        new_action.triggered.connect(self.newFile)
        file_menu.addAction(new_action)
        
        # 打开文件
        open_action = QAction('打开(&O)', self)
        open_action.setShortcut('Ctrl+O')
        open_action.triggered.connect(self.openFile)
        file_menu.addAction(open_action)
        
        # 保存文件
        save_action = QAction('保存(&S)', self)
        save_action.setShortcut('Ctrl+S')
        save_action.triggered.connect(self.saveFile)
        file_menu.addAction(save_action)
        
        # 另存为
        save_as_action = QAction('另存为(&A)...', self)
        save_as_action.setShortcut('Ctrl+Shift+S')
        save_as_action.triggered.connect(self.saveAsFile)
        file_menu.addAction(save_as_action)
        
        # 最近打开的文件
        file_menu.addSeparator()
        recent_menu = file_menu.addMenu('最近打开的文件')
        self.updateRecentFilesMenu(recent_menu)
        
        # 分割线
        file_menu.addSeparator()
        
        # 退出
        exit_action = QAction('退出(&X)', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 编辑菜单
        edit_menu = menubar.addMenu('编辑(&E)')
        
        # 撤销
        undo_action = QAction('撤销(&U)', self)
        undo_action.setShortcut('Ctrl+Z')
        undo_action.triggered.connect(self.text_edit.undo)
        edit_menu.addAction(undo_action)
        
        # 重做
        redo_action = QAction('重做(&R)', self)
        redo_action.setShortcut('Ctrl+Y')
        redo_action.triggered.connect(self.text_edit.redo)
        edit_menu.addAction(redo_action)
        
        # 分割线
        edit_menu.addSeparator()
        
        # 剪切
        cut_action = QAction('剪切(&T)', self)
        cut_action.setShortcut('Ctrl+X')
        cut_action.triggered.connect(self.text_edit.cut)
        edit_menu.addAction(cut_action)
        
        # 复制
        copy_action = QAction('复制(&C)', self)
        copy_action.setShortcut('Ctrl+C')
        copy_action.triggered.connect(self.text_edit.copy)
        edit_menu.addAction(copy_action)
        
        # 粘贴
        paste_action = QAction('粘贴(&P)', self)
        paste_action.setShortcut('Ctrl+V')
        paste_action.triggered.connect(self.text_edit.paste)
        edit_menu.addAction(paste_action)
        
        # 全选
        select_all_action = QAction('全选(&A)', self)
        select_all_action.setShortcut('Ctrl+A')
        select_all_action.triggered.connect(self.text_edit.selectAll)
        edit_menu.addAction(select_all_action)
        
        # 查找替换菜单
        find_menu = menubar.addMenu('查找(&F)')
        
        # 查找
        find_action = QAction('查找(&F)', self)
        find_action.setShortcut('Ctrl+F')
        find_action.triggered.connect(self.findText)
        find_menu.addAction(find_action)
        
        # 替换
        replace_action = QAction('替换(&R)', self)
        replace_action.setShortcut('Ctrl+H')
        replace_action.triggered.connect(self.replaceText)
        find_menu.addAction(replace_action)
        
        # 格式菜单
        format_menu = menubar.addMenu('格式(&M)')
        
        # 字体设置
        font_action = QAction('字体(&F)', self)
        font_action.triggered.connect(self.setFont)
        format_menu.addAction(font_action)
        
        # 语法检查
        syntax_check_action = QAction('语法检查(&C)', self)
        syntax_check_action.setShortcut('F5')
        syntax_check_action.triggered.connect(self.performSyntaxCheck)
        format_menu.addAction(syntax_check_action)
        
        # 预览菜单
        preview_menu = menubar.addMenu('预览(&V)')
        
        # Markdown预览
        markdown_preview_action = QAction('Markdown预览(&M)', self)
        markdown_preview_action.setShortcut('Ctrl+M')
        markdown_preview_action.triggered.connect(lambda: self.previewContent('markdown'))
        preview_menu.addAction(markdown_preview_action)
        
        # HTML预览
        html_preview_action = QAction('HTML预览(&H)', self)
        html_preview_action.setShortcut('Ctrl+J')  # 使用Ctrl+J避免与Ctrl+H(替换)冲突
        html_preview_action.triggered.connect(lambda: self.previewContent('html'))
        preview_menu.addAction(html_preview_action)
        
        # 系统集成菜单
        system_integration_menu = menubar.addMenu('系统(&S)')
        
        # 注册文件关联
        register_assoc_action = QAction('注册文件关联(&R)', self)
        register_assoc_action.triggered.connect(self.registerFileAssociations)
        system_integration_menu.addAction(register_assoc_action)
        
        # 注销文件关联
        unregister_assoc_action = QAction('注销文件关联(&U)', self)
        unregister_assoc_action.triggered.connect(self.unregisterFileAssociations)
        system_integration_menu.addAction(unregister_assoc_action)
        
        # 主题菜单
        theme_menu = menubar.addMenu('主题(&T)')
        
        # 默认主题
        default_theme = QAction('默认主题', self, checkable=True)
        default_theme.setChecked(config_manager.get("theme", "default") == "default")
        default_theme.triggered.connect(lambda: self.changeTheme('default'))
        theme_menu.addAction(default_theme)
        
        # 深色主题
        dark_theme = QAction('深色主题', self, checkable=True)
        dark_theme.setChecked(config_manager.get("theme", "default") == "dark")
        dark_theme.triggered.connect(lambda: self.changeTheme('dark'))
        theme_menu.addAction(dark_theme)
        
        # 插件菜单
        plugin_menu = menubar.addMenu('插件(&P)')

        # 加载插件（仅 .js）
        load_plugin_action = QAction('加载插件 (.js)', self)
        load_plugin_action.triggered.connect(self.loadPlugin)
        plugin_menu.addAction(load_plugin_action)

        # 执行插件（选择 plugins/ 中的 .js）
        exec_plugin_action = QAction('执行插件', self)
        exec_plugin_action.triggered.connect(self.executePlugin)
        plugin_menu.addAction(exec_plugin_action)

        # 插件管理
        manage_plugin_action = QAction('插件管理', self)
        manage_plugin_action.triggered.connect(self.managePlugins)
        plugin_menu.addAction(manage_plugin_action)

        # 分割线
        plugin_menu.addSeparator()

        # 查看支持的插件类型
        plugin_help_action = QAction('插件帮助', self)
        plugin_help_action.triggered.connect(self.showPluginHelp)
        plugin_menu.addAction(plugin_help_action)
        
    def createToolBars(self):
        # 主工具栏
        toolbar = self.addToolBar('Main')
        
        # 新建
        new_btn = QAction('新建', self)
        new_btn.triggered.connect(self.newFile)
        toolbar.addAction(new_btn)
        
        # 打开
        open_btn = QAction('打开', self)
        open_btn.triggered.connect(self.openFile)
        toolbar.addAction(open_btn)
        
        # 保存
        save_btn = QAction('保存', self)
        save_btn.triggered.connect(self.saveFile)
        toolbar.addAction(save_btn)
        
        # 分割线
        toolbar.addSeparator()
        
        # 撤销
        undo_btn = QAction('撤销', self)
        undo_btn.triggered.connect(self.text_edit.undo)
        toolbar.addAction(undo_btn)
        
        # 重做
        redo_btn = QAction('重做', self)
        redo_btn.triggered.connect(self.text_edit.redo)
        toolbar.addAction(redo_btn)
        
        # 分割线
        toolbar.addSeparator()
        
        # 剪切
        cut_btn = QAction('剪切', self)
        cut_btn.triggered.connect(self.text_edit.cut)
        toolbar.addAction(cut_btn)
        
        # 复制
        copy_btn = QAction('复制', self)
        copy_btn.triggered.connect(self.text_edit.copy)
        toolbar.addAction(copy_btn)
        
        # 粘贴
        paste_btn = QAction('粘贴', self)
        paste_btn.triggered.connect(self.text_edit.paste)
        toolbar.addAction(paste_btn)
        
        # 语法检查按钮
        syntax_check_btn = QAction('语法检查', self)
        syntax_check_btn.triggered.connect(self.performSyntaxCheck)
        toolbar.addAction(syntax_check_btn)
        
        # 预览按钮
        preview_btn = QAction('预览', self)
        preview_btn.triggered.connect(lambda: self.previewContent(self.text_edit.get_current_file_format()))
        toolbar.addAction(preview_btn)
        
    def createStatusBar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # 添加状态标签
        self.status_label = QLabel('就绪')
        self.status_bar.addWidget(self.status_label)
        
        # 添加文件格式信息
        self.format_label = QLabel('格式: 文本')
        self.status_bar.addWidget(self.format_label)
        
        # 添加光标位置信息
        self.cursor_pos_label = QLabel('行: 1, 列: 1')
        self.status_bar.addPermanentWidget(self.cursor_pos_label)
        
        # 添加版本信息标签
        self.version_label = QLabel()
        self.update_version_info()
        self.status_bar.addPermanentWidget(self.version_label)
        
        # 添加RAM和CPU使用率标签
        self.ram_cpu_label = QLabel()
        self.status_bar.addPermanentWidget(self.ram_cpu_label)
        
        # 连接文本变化事件以更新光标位置
        self.text_edit.cursorPositionChanged.connect(self.updateCursorPosition)
        
        # 启动系统监控定时器
        self.start_system_monitoring()
    
    def update_version_info(self):
        """更新版本信息"""
        # 从main.py向上两级目录到达项目根目录
        main_py_dir = os.path.dirname(os.path.abspath(__file__))  # src目录
        project_root = os.path.dirname(main_py_dir)  # 项目根目录
        version_file_path = os.path.join(project_root, "version.dat")
        version = "UNKNOWN"
        
        if os.path.exists(version_file_path):
            try:
                with open(version_file_path, 'r', encoding='utf-8') as f:
                    version = f.read().strip()
            except Exception:
                version = "ERROR"
        
        self.version_label.setText(f"VERSION {version}")
    
    def update_system_resources(self):
        """更新系统资源使用情况"""
        # 获取内存使用情况
        memory = psutil.virtual_memory()
        total_memory = memory.total / (1024 ** 2)  # MB
        available_memory = memory.available / (1024 ** 2)  # MB
        used_memory = memory.used / (1024 ** 2)  # MB
        memory_percent = memory.percent
        
        # 获取CPU使用率
        cpu_percent = psutil.cpu_percent(interval=0.1)
        
        # 更新RAM和CPU标签
        ram_cpu_text = f"RAM {used_memory:.0f}MB/{total_memory:.0f}MB | CPU {cpu_percent}%"
        self.ram_cpu_label.setText(ram_cpu_text)
    
    def start_system_monitoring(self):
        """启动系统监控定时器"""
        self.system_monitor_timer = QTimer(self)
        self.system_monitor_timer.timeout.connect(self.update_system_resources)
        self.system_monitor_timer.start(2000)  # 每2秒更新一次
    
    def stop_system_monitoring(self):
        """停止系统监控定时器"""
        if self.system_monitor_timer:
            self.system_monitor_timer.stop()
    
    def registerFileAssociations(self):
        """注册文件关联"""
        reply = QMessageBox.question(
            self, '确认注册', 
            '确定要注册文件关联吗？这将使云墨笔记成为支持文件类型的默认打开方式之一。\n\n' +
            '支持的文件类型：.txt, .py, .json, .yaml, .yml, .xml, .html, .htm, .css, .qss, .md, .markdown, .ini, .log, .dat, .js, .bat, .vbs',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success = system_integration.register_file_associations()
            if success:
                QMessageBox.information(self, '成功', '文件关联注册成功！')
            else:
                QMessageBox.critical(self, '失败', '文件关联注册失败，请检查权限或查看错误日志。')
    
    def unregisterFileAssociations(self):
        """注销文件关联"""
        reply = QMessageBox.question(
            self, '确认注销', 
            '确定要注销文件关联吗？这将移除云墨笔记作为文件类型的默认打开方式。',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success = system_integration.unregister_file_associations()
            if success:
                QMessageBox.information(self, '成功', '文件关联注销成功！')
            else:
                QMessageBox.critical(self, '失败', '文件关联注销失败，请检查权限或查看错误日志。')
    
    def previewContent(self, file_type):
        """预览内容"""
        content = self.text_edit.toPlainText()
        preview_window = PreviewWindow(self, content, file_type)
        preview_window.exec()
    
    def openSpecificFile(self, file_path):
        """打开指定的文件"""
        if self.text_edit.load_file_with_highlighting(file_path):
            self.current_file_path = file_path
            file_ext = os.path.splitext(file_path)[1].lstrip('.').lower()
            self.setWindowTitle(f'云墨笔记 - {file_path}')
            self.status_label.setText(f'已打开: {file_path}')
            self.format_label.setText(f'格式: {file_ext}')
            
            # 更新最近打开的文件列表
            config_manager.update_recent_files(file_path)
    
    def newFile(self):
        """新建文件"""
        self.text_edit.clear()
        self.current_file_path = ''
        self.setWindowTitle('云墨笔记 - Yunmo Note - 新建文件')
        self.status_label.setText('新建文件')
        self.format_label.setText('格式: 文本')
        
    def openFile(self):
        """打开文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, '打开文件', '', 
            '所有支持的格式 (*.json *.yaml *.yml *.xml *.html *.css *.qss *.md *.markdown *.ini *.log *.dat *.txt *.py);;JSON文件 (*.json);;YAML文件 (*.yaml *.yml);;XML文件 (*.xml);;HTML文件 (*.html);;CSS文件 (*.css);;QSS文件 (*.qss);;Markdown文件 (*.md *.markdown);;INI文件 (*.ini);;日志文件 (*.log);;DAT文件 (*.dat);;文本文件 (*.txt);;Python文件 (*.py);;所有文件 (*)'
        )
        
        if file_path:
            # 使用高级文本编辑器加载文件
            if self.text_edit.load_file_with_highlighting(file_path):
                self.current_file_path = file_path
                file_ext = os.path.splitext(file_path)[1].lstrip('.').lower()
                self.setWindowTitle(f'云墨笔记 - {file_path}')
                self.status_label.setText(f'已打开: {file_path}')
                self.format_label.setText(f'格式: {file_ext}')
                
                # 更新最近打开的文件列表
                config_manager.update_recent_files(file_path)
                
    def saveFile(self):
        """保存文件"""
        if self.current_file_path:
            if self.text_edit.save_file():
                self.status_label.setText(f'已保存: {self.current_file_path}')
        else:
            self.saveAsFile()
            
    def saveAsFile(self):
        """另存为文件"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, '另存为', '', 
            '所有支持的格式 (*.json *.yaml *.yml *.xml *.html *.css *.qss *.md *.markdown *.ini *.log *.dat *.txt *.py);;JSON文件 (*.json);;YAML文件 (*.yaml *.yml);;XML文件 (*.xml);;HTML文件 (*.html);;CSS文件 (*.css);;QSS文件 (*.qss);;Markdown文件 (*.md *.markdown);;INI文件 (*.ini);;日志文件 (*.log);;DAT文件 (*.dat);;文本文件 (*.txt);;Python文件 (*.py);;所有文件 (*)'
        )
        
        if file_path:
            if self.text_edit.save_file(file_path):
                self.current_file_path = file_path
                file_ext = os.path.splitext(file_path)[1].lstrip('.').lower()
                self.setWindowTitle(f'云墨笔记 - {file_path}')
                self.status_label.setText(f'已保存: {file_path}')
                self.format_label.setText(f'格式: {file_ext}')
                
                # 更新最近打开的文件列表
                config_manager.update_recent_files(file_path)
                
    def updateRecentFilesMenu(self, menu):
        """更新最近打开的文件菜单"""
        menu.clear()
        recent_files = config_manager.get_recent_files()
        
        for file_path in recent_files:
            action = QAction(file_path, self)
            action.triggered.connect(lambda checked, fp=file_path: self.loadRecentFile(fp))
            menu.addAction(action)
    
    def loadRecentFile(self, file_path):
        """加载最近打开的文件"""
        if os.path.exists(file_path):
            if self.text_edit.load_file_with_highlighting(file_path):
                self.current_file_path = file_path
                file_ext = os.path.splitext(file_path)[1].lstrip('.').lower()
                self.setWindowTitle(f'云墨笔记 - {file_path}')
                self.status_label.setText(f'已打开: {file_path}')
                self.format_label.setText(f'格式: {file_ext}')
        else:
            QMessageBox.warning(self, '错误', f'文件不存在: {file_path}')
            # 从最近文件列表中移除不存在的文件
            recent_files = config_manager.get_recent_files()
            if file_path in recent_files:
                recent_files.remove(file_path)
                config_manager.set("recent_files", recent_files)
    
    def findText(self):
        """查找文本"""
        # 这里可以实现查找对话框
        find_dialog = FindReplaceDialog(self, self.text_edit)
        find_dialog.exec()
        
    def replaceText(self):
        """替换文本"""
        # 这里可以实现替换对话框
        find_dialog = FindReplaceDialog(self, self.text_edit, replace_mode=True)
        find_dialog.exec()
        
    def setFont(self):
        """设置字体"""
        font, ok = QFontDialog.getFont(self.text_edit.font(), self, '选择字体')
        if ok:
            self.text_edit.setFont(font)
            # 保存字体设置到配置
            config_manager.set("font_family", font.family())
            config_manager.set("font_size", font.pointSize())
            
    def performSyntaxCheck(self):
        """执行语法检查"""
        is_valid, messages = self.text_edit.check_syntax()
        
        if is_valid and not messages:  # 没有任何问题
            QMessageBox.information(self, '语法检查', f'{self.text_edit.get_current_file_format().upper()} 语法检查通过！')
        elif is_valid and messages:  # 有警告但没有错误
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Icon.Information)
            msg_box.setWindowTitle('语法检查')
            msg_box.setText(f'{self.text_edit.get_current_file_format().upper()} 语法检查完成，发现一些警告：')
            msg_box.setDetailedText('\n'.join(messages))
            msg_box.exec()
        else:  # 存在错误
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Icon.Warning)
            msg_box.setWindowTitle('语法检查')
            msg_box.setText(f'{self.text_edit.get_current_file_format().upper()} 语法检查发现问题：')
            msg_box.setDetailedText('\n'.join(messages))
            msg_box.exec()
    
    def on_syntax_check_result(self, is_valid, messages):
        """语法检查结果回调"""
        # 可以在这里处理语法检查结果，比如在状态栏显示提示
        if is_valid and not messages:
            self.status_label.setText('语法检查: 通过')
        elif is_valid and messages:
            self.status_label.setText('语法检查: 有警告')
        else:
            self.status_label.setText('语法检查: 发现错误')
    
    def applyTheme(self, theme_name):
        """应用主题"""
        if theme_name == 'dark':
            # 设置深色主题样式
            self.setStyleSheet("""
                QMainWindow {
                    background-color: #2d2d2d;
                }
                QTextEdit {
                    background-color: #1e1e1e;
                    color: #dcdcdc;
                    border: 1px solid #3d3d3d;
                }
                QMenuBar {
                    background-color: #333333;
                    color: white;
                }
                QMenuBar::item {
                    background: transparent;
                }
                QMenuBar::item:selected {
                    background: #555555;
                }
                QToolBar {
                    background-color: #333333;
                    border: 1px solid #555555;
                }
                QStatusBar {
                    background-color: #333333;
                    color: white;
                }
                QPushButton {
                    background-color: #444444;
                    border: 1px solid #666666;
                    padding: 5px;
                }
                QPushButton:hover {
                    background-color: #555555;
                }
                QComboBox {
                    background-color: #444444;
                    color: white;
                    border: 1px solid #666666;
                }
            """)
        elif theme_name == 'default':
            # 恢复默认主题
            self.setStyleSheet("")
    
    def changeTheme(self, theme_name):
        """更改主题"""
        self.applyTheme(theme_name)
        # 保存主题设置到配置
        config_manager.set("theme", theme_name)
    
    def updateCursorPosition(self):
        """更新光标位置显示"""
        cursor = self.text_edit.textCursor()
        line = cursor.blockNumber() + 1
        col = cursor.columnNumber() + 1
        self.cursor_pos_label.setText(f'行: {line}, 列: {col}')
        
    def loadPlugin(self):
        """加载插件，只支持 .js（Node.js）"""
        plugin_path, _ = QFileDialog.getOpenFileName(
            self, '选择插件 (.js)', 'plugins/',
            'JavaScript 插件 (*.js);;所有文件 (*)'
        )

        if plugin_path:
            import shutil
            plugin_filename = os.path.basename(plugin_path)
            if not plugin_filename.lower().endswith('.js'):
                QMessageBox.warning(self, '错误', '仅支持 .js Node.js 插件')
                return
            dest_dir = os.path.join(os.getcwd(), "plugins")
            dest_path = os.path.join(dest_dir, plugin_filename)
            try:
                os.makedirs(dest_dir, exist_ok=True)
                shutil.copy2(plugin_path, dest_path)
                QMessageBox.information(self, '成功', f'插件 {plugin_filename} 已加载到插件目录')
            except Exception as e:
                QMessageBox.critical(self, '错误', f'加载插件失败: {str(e)}')

    def executePlugin(self):
        """执行插件"""
        # 导入插件管理器
        from plugin_manager import plugin_manager
        available_plugins = plugin_manager.get_available_plugins()

        if not available_plugins:
            QMessageBox.information(self, '提示', '没有找到可用的插件')
            return

        # 显示插件选择对话框
        plugin_name, ok = QInputDialog.getItem(
            self, '执行插件', '选择要执行的插件:', available_plugins, 0, False
        )

        if ok and plugin_name:
            plugin_path = os.path.join("plugins", plugin_name)
            # Launch as Node.js plugin using the plugin host (Node.js plugins only)
            try:
                proc = self.plugin_host.launch_plugin(plugin_path)
                if proc:
                    QMessageBox.information(self, '插件执行成功', f'插件 {plugin_name} 已启动')
                else:
                    QMessageBox.critical(self, '插件执行失败', f'插件 {plugin_name} 启动失败')
            except Exception as e:
                QMessageBox.critical(self, '插件执行失败', f'插件 {plugin_name} 启动失败:\n{str(e)}')

    def managePlugins(self):
        """插件管理"""
        # 导入对话框类
        from dialogs import PluginManagementDialog
        try:
            dialog = PluginManagementDialog(self)
            dialog.exec()
        except Exception as e:
            QMessageBox.critical(self, '错误', f'打开插件管理对话框失败:\n{str(e)}')

    def showPluginHelp(self):
        """显示插件帮助"""
        help_text = '''
插件系统说明：

1. 插件类型支持：
   - 目前支持 Node.js (.js) 插件
   - 插件应放置在 plugins/ 目录下

2. 加载插件：
   - 使用"加载插件"按钮添加新的插件文件

3. 执行插件：
   - 从 plugins/ 目录中选择插件并运行

4. 插件管理：
   - 可以查看、删除已安装的插件

5. 插件开发：
   - 插件可以通过标准输入输出与主程序通信
   - 支持命令如 set_qss, add_menu_item, add_toolbar, add_widget, open_window 等
        '''
        QMessageBox.information(self, '插件帮助', help_text)

    def shutdown_plugins(self):
        """停止所有运行中的插件"""
        try:
            if hasattr(self, 'plugin_host') and self.plugin_host:
                self.plugin_host.stop_all()
        except Exception as e:
            print('Error stopping plugins:', e)

    def closeEvent(self, event):
        """关闭事件处理"""
        # 停止系统监控
        self.stop_system_monitoring()
        
        # 保存窗口尺寸到配置
        config_manager.set("window_width", self.width())
        config_manager.set("window_height", self.height())
        
        # 检查是否有未保存的更改
        if self.text_edit.document().isModified():
            reply = QMessageBox.question(
                self, '确认', '文档已被修改，是否保存?',
                QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel
            )
            
            if reply == QMessageBox.StandardButton.Save:
                self.saveFile()
                # shutdown plugins before exit
                try:
                    self.shutdown_plugins()
                except Exception:
                    pass
                event.accept()
            elif reply == QMessageBox.StandardButton.Discard:
                try:
                    self.shutdown_plugins()
                except Exception:
                    pass
                event.accept()
            else:
                event.ignore()
        else:
            try:
                self.shutdown_plugins()
            except Exception:
                pass
            event.accept()

    def _handle_plugin_command(self, cmd_dict):
        """处理来自 Node.js 插件的命令"""
        cmd = cmd_dict.get("cmd")
        if cmd == "set_qss":
            qss = cmd_dict.get("qss")
            if qss:
                self.setStyleSheet(qss)
        elif cmd == "add_menu_item":
            # 处理添加菜单项命令
            menu_id = cmd_dict.get("id")
            menu_path = cmd_dict.get("path")
            menu_label = cmd_dict.get("label")
            # 实现添加菜单项功能
            self._add_menu_item(menu_id, menu_path, menu_label)
        elif cmd == "add_toolbar":
            # 处理添加工具栏命令
            toolbar_id = cmd_dict.get("id")
            toolbar_label = cmd_dict.get("label")
            # 实现添加工具栏功能
            self._add_toolbar(toolbar_id, toolbar_label)
        elif cmd == "add_widget":
            # 处理添加小部件命令
            widget_id = cmd_dict.get("id")
            widget_type = cmd_dict.get("type")
            widget_label = cmd_dict.get("label")
            parent_id = cmd_dict.get("parent")
            callback = cmd_dict.get("callback", False)
            # 实现添加小部件功能
            self._add_widget(widget_id, widget_type, widget_label, parent_id, callback)
        elif cmd == "open_window":
            # 处理打开新窗口命令
            win_id = cmd_dict.get("id")
            win_title = cmd_dict.get("title")
            structure = cmd_dict.get("structure")
            # 实现打开新窗口功能
            self._open_window(win_id, win_title, structure)
        elif cmd == "event_response":
            # 处理插件响应
            self.plugin_bridge.handle_plugin_response(cmd_dict)
        elif cmd == "get_selected_text":
            # 处理获取选中文本请求
            req_id = cmd_dict.get("req_id")
            selected_text = self.plugin_bridge.get_selected_text()
            # 发送响应回插件
            response = {
                "cmd": "response",
                "req_id": req_id,
                "result": selected_text
            }
            self.plugin_bridge.send(response)
        elif cmd == "get_current_content":
            # 处理获取当前内容请求
            req_id = cmd_dict.get("req_id")
            content = self.plugin_bridge.get_current_file_content()
            response = {
                "cmd": "response",
                "req_id": req_id,
                "result": content
            }
            self.plugin_bridge.send(response)
        elif cmd == "get_current_file_info":
            # 处理获取当前文件信息请求
            req_id = cmd_dict.get("req_id")
            file_info = self.plugin_bridge.get_current_file_info()
            response = {
                "cmd": "response",
                "req_id": req_id,
                "result": file_info
            }
            self.plugin_bridge.send(response)
        elif cmd == "python_execution_result":
            # 处理 Python 执行结果
            output = cmd_dict.get("output", "")
            error = cmd_dict.get("error", "")
            exit_code = cmd_dict.get("exitCode", 0)
            self._display_python_result(output, error, exit_code)
        elif cmd == "show_input_dialog":
            # 处理显示输入对话框请求
            dialog_id = cmd_dict.get("id")
            title = cmd_dict.get("title", "输入")
            prompt = cmd_dict.get("prompt", "请输入:")
            default_value = cmd_dict.get("defaultValue", "")
            
            if dialog_id == "cmd_input":
                # 获取用户输入的CMD命令
                user_input, ok = QInputDialog.getText(self, title, prompt, text=default_value)
                if ok and user_input:
                    # 执行CMD命令
                    result = self.plugin_bridge.execute_cmd_command(user_input)
                    
                    # 发送结果回插件
                    cmd_result = {
                        "cmd": "cmd_execution_result",
                        "command": user_input,
                        "output": result['output'],
                        "error": result['error'],
                        "exitCode": result['exitCode']
                    }
                    self.plugin_bridge.send(cmd_result)
        elif cmd == "show_file_dialog":
            # 处理显示文件对话框请求
            dialog_id = cmd_dict.get("id")
            title = cmd_dict.get("title", "选择文件")
            file_filter = cmd_dict.get("filter", "All Files (*)")
            mode = cmd_dict.get("mode", "open")
            
            if dialog_id == "library_import":
                file_path, _ = QFileDialog.getOpenFileName(
                    self, title, self.plugin_bridge.get_plugin_lib_path(), file_filter
                )
                
                if file_path:
                    # 导入库文件
                    result = self.plugin_bridge.import_python_library(file_path)
                    
                    # 发送结果回插件
                    import_result = {
                        "cmd": "import_library_result",
                        "success": result['success'],
                        "message": result['message']
                    }
                    self.plugin_bridge.send(import_result)
        else:
            print(f"未知的插件命令: {cmd}")

    def _display_python_result(self, output, error, exit_code):
        """显示 Python 执行结果"""
        result_text = f"Python 执行结果 (退出码: {exit_code}):\n"
        if output:
            result_text += f"\n输出:\n{output}"
        if error:
            result_text += f"\n错误:\n{error}"
        
        # 创建结果显示对话框
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle('Python 执行结果')
        msg_box.setText(result_text)
        msg_box.setDetailedText(result_text)
        msg_box.exec()

    def _add_menu_item(self, menu_id, menu_path, menu_label):
        """添加菜单项"""
        # 根据菜单路径获取菜单对象并添加菜单项
        menubar = self.menuBar()
        # 实现具体逻辑
        print(f"添加菜单项: {menu_path} -> {menu_label}")

    def _add_toolbar(self, toolbar_id, toolbar_label):
        """添加工具栏"""
        # 实现添加工具栏的具体逻辑
        print(f"添加工具栏: {toolbar_label}")

    def _add_widget(self, widget_id, widget_type, widget_label, parent_id, callback):
        """添加小部件"""
        # 实现添加小部件的具体逻辑
        print(f"添加小部件: {widget_type} -> {widget_label}")

    def _open_window(self, win_id, win_title, structure):
        """打开新窗口"""
        # 实现打开新窗口的具体逻辑
        print(f"打开新窗口: {win_title}")