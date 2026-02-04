# 云墨笔记 (Yunmo Note) - PyQt6 文本编辑器

#### ***真的只是文本编辑器吗?***

---

### 15.0.0.1 Prerelease 4 更新日志
- 更新插件逻辑，废除bat、vbs插件，统一使用Node.JS，此外添加了一些新的API接口
- 优化代码结构
- 修改打包逻辑，预打包便携版Python（没办法被pyinstaller整疯了，只能这样了）

---
## 功能特性

### 1. 语法高亮支持
支持以下文件格式的语法高亮：
- JSON
- YAML
- XML
- HTML
- CSS
- QSS (Qt Style Sheets)
- Markdown (MD)
- INI
- LOG
- DAT
- Python (.py)
- JavaScript (.js)
- 其他编程语言、存储格式在后续也会提上日程

### 2. 语法检查功能
对以下格式提供语法检查：
- JSON - 检查语法有效性
- YAML - 检查语法有效性
- XML - 检查标签匹配
- HTML - 检查标签匹配
- CSS - 检查语法有效性
- INI - 检查节和键值对格式
- Markdown - 检查基本语法
- Python - 检查语法有效性

### 3. 插件系统
- **JavaScript (.js) 插件支持**：通过 Node.js 运行时执行
- **插件自动加载**：启动时自动扫描并加载 plugins 目录中的所有 JS 插件
- **插件管理和执行功能**：提供完整的插件管理界面
- **Node.js 通信协议**：通过标准输入输出与主程序进行 JSON 数据交换
- **GUI 动态构建**：支持动态创建菜单项、工具栏、窗口等 UI 元素
- **Python 终端插件**：新增 Python 代码执行和集成终端功能
- **扩展 API 功能**：支持 Python 库导入、CMD 命令执行等高级功能

### 4. 用户界面
- **现代化界面**：使用 PyQt6 构建的现代化用户界面
- **自定义主题**：支持深色/默认主题切换
- **查找和替换功能**：完整的文本查找替换功能
- **字体设置**：灵活的字体和字号设置
- **最近打开的文件列表**：快速访问历史文件
- **状态栏信息**：显示文件格式、光标位置、版本号及系统资源使用情况
- **文件关联**：支持注册文件关联，设为默认打开方式

### 5. 配置管理
- **窗口尺寸记忆**：保存和恢复窗口尺寸
- **字体设置记忆**：保存和恢复字体设置
- **主题选择记忆**：保存和恢复主题选择
- **最近文件管理**：管理最近打开的文件记录

### 6. 高级功能
- **预览功能**：支持 Markdown 和 HTML 文件的实时预览
- **系统监控**：实时显示 RAM 和 CPU 使用情况
- **版本信息**：显示当前应用版本信息
- **文件格式识别**：自动识别并显示文件格式

## 技术架构

### 模块化设计
项目采用模块化设计，代码结构清晰：
- **Lib_1**：包含主要 UI 功能、窗口组件、配置管理等
- **Lib_2**：包含对话框、插件桥接、插件管理等
- **src/main.py**：应用程序入口点

### 插件通信机制
- **JSON 协议**：插件与主程序通过 JSON 格式消息通信
- **标准流通信**：使用标准输入输出进行进程间通信
- **事件驱动**：支持异步事件处理和响应

## 新增功能：Python 终端插件

### Python 终端插件介绍
云墨笔记新增了强大的 Python 终端插件，提供以下功能：

1. **代码执行**：可以直接执行选中的 Python 代码片段
2. **集成终端**：提供一个专用的 Python 终端窗口
3. **工具栏按钮**：一键执行 Python 代码
4. **结果展示**：清晰显示执行结果和错误信息
5. **Python 库导入**：支持导入开发者提供的 Python 库
6. **CMD 命令执行**：支持执行系统命令
7. **插件库管理**：支持 plugin_lib 目录管理

### 如何使用 Python 终端插件

1. **插件自动加载**：启动云墨笔记时，Python 终端插件会自动加载
2. **菜单访问**：在"插件"菜单下找到"Python 终端"选项
3. **执行代码**：
   - 选中您想执行的 Python 代码
   - 点击"插件" → "Python 终端" → "运行 Python 代码"
   - 或使用工具栏上的"运行 Python"按钮
4. **打开终端**：选择"插件" → "Python 终端" → "打开 Python 终端"来启动交互式终端
5. **执行 CMD 命令**：选择"插件" → "Python 终端" → "执行 CMD 命令"
6. **导入 Python 库**：选择"插件" → "Python 终端" → "导入 Python 库"

### 插件库功能

#### plugin_lib 目录
- 云墨笔记会自动创建 `plugin_lib` 目录用于存放插件库
- 将自定义 Python 库(.py, .pyd, .so)文件放在此目录中
- 可通过插件界面导入和使用这些库

#### 使用示例
```python
# 在云墨笔记中打开 example_utils.py 并执行
import sys
import os

# 添加插件库路径
plugin_lib_path = os.path.join(os.getcwd(), 'plugin_lib')
if os.path.exists(plugin_lib_path):
    sys.path.insert(0, plugin_lib_path)

# 导入并使用示例库
import example_utils

# 使用库中的函数
print(example_utils.greet("Yunmo User"))
print(f"5的平方是: {example_utils.calculate_square(5)}")
print(f"斐波那契数列前10项: {example_utils.get_fibonacci(10)}")

calc = example_utils.Calculator()
print(f"10 + 5 = {calc.add(10, 5)}")
```

#### CMD 命令执行
- 选择"插件" → "Python 终端" → "执行 CMD 命令"
- 在弹出的对话框中输入系统命令，如：
  - Windows: `dir`, `ipconfig`, `ping www.example.com`
  - Linux/Mac: `ls`, `pwd`, `ping www.example.com`

### 插件开发
开发者可以利用扩展的 API 创建更丰富的插件功能，包括：
- 获取当前编辑器的选中文本
- 获取当前文件内容
- 获取当前文件信息
- 打开自定义窗口
- 添加菜单项、工具栏和小部件
- 执行系统命令
- 导入 Python 库
- 显示输入对话框和文件对话框

## 安装依赖

```bash
pip install -r requirements.txt
```

主要依赖：
- PyQt6 >= 6.4.0
- PyYAML >= 6.0
- cssutils >= 2.6.0
- psutil >= 5.9.0
- opencv-python >= 4.8.0
- Pillow >= 9.0.0
- numpy >= 1.21.0

## 使用方法

### Windows:
1. 下载安装包（测试版为可执行文件压缩包）
[[下载](https://github.com/LCMLCMLCMLCM/yunmo_note_/releases/latest)]

2. 解压/启动安装包

3. 启动：
双击快捷方式启动。/运行yunmonote.exe

### Linux:
我们不提供Linux安装包

1. 克隆仓库
```bash
git clone https://github.com/LCMLCMLCMLCM/yunmo_note_.git/ 
cd yunmo_note_
python -m venv venv
source venv/bin/activate  # 在Windows上使用: venv\Scripts\activate
pip install -r requirements.txt
cd src
python3 main.py
```

### Mac
我们不提供Mac安装包

```bash
git clone https://github.com/LCMLCMLCMLCM/yunmo_note_.git/
cd yunmo_note_
python -m venv venv
source venv/bin/activate  # 在Windows上使用: venv\Scripts\activate
pip install -r requirements.txt
python3 src/main.py
```

## 插件编写指南

### JavaScript 插件编写

JavaScript插件可以使用Node.js环境执行，支持访问系统资源和网络。

#### 示例 JavaScript 插件
```javascript
// hello-world.js
console.log("Hello from Yunmo Note Plugin!");
console.log("Current working directory:", process.cwd());

// 获取命令行参数（如果有）
const args = process.argv.slice(2);
if (args.length > 0) {
    console.log("Arguments passed:", args);
}

// 访问系统信息
const os = require('os');
console.log("Platform:", os.platform());
console.log("Architecture:", os.arch());

// 读取/写入文件示例
const fs = require('fs');

// 读取当前目录下的文件列表
fs.readdir('.', (err, files) => {
    if (err) {
        console.error("Error reading directory:", err);
    } else {
        console.log("Files in current directory:");
        files.forEach(file => {
            console.log("- " + file);
        });
    }
});

// 你可以在这里添加任何Node.js支持的功能
// 比如网络请求、文件操作、系统调用等
```

#### 高级 JavaScript 插件示例
```javascript
// file-processor.js - 文件处理插件示例
const fs = require('fs');
const path = require('path');

function processTextFile(inputPath, outputPath) {
    if (!fs.existsSync(inputPath)) {
        console.error(`Input file does not exist: ${inputPath}`);
        return;
    }

    const content = fs.readFileSync(inputPath, 'utf8');
    
    // 在这里实现你的文本处理逻辑
    // 例如：转换为大写、统计字符数、格式化等
    const processedContent = content.toUpperCase();
    
    fs.writeFileSync(outputPath, processedContent, 'utf8');
    console.log(`Processed file saved to: ${outputPath}`);
}

// 使用方法
if (process.argv.length > 3) {
    const inputFile = process.argv[2];
    const outputFile = process.argv[3];
    processTextFile(inputFile, outputFile);
} else {
    console.log("Usage: node file-processor.js <input-file> <output-file>");
    console.log("Example: node file-processor.js sample.txt processed_sample.txt");
}

// 也可以处理当前编辑器中的内容（如果从编辑器内部调用）
console.log("Plugin ready to process files.");
```

### 批处理 (Batch) 插件编写

批处理插件适用于Windows系统，可以执行系统命令和脚本。

#### 示例 Batch 插件
```batch
@echo off
rem hello-world.bat
echo Hello from Yunmo Note Batch Plugin!
echo Current directory: %CD%

rem 显示系统信息
echo Platform: Windows
echo Date: %DATE%
echo Time: %TIME%

rem 列出当前目录文件
dir /b

rem 你可以在这里添加任何Windows命令
rem 例如：文件操作、系统管理、网络命令等
pause
```

#### 高级 Batch 插件示例
```batch
@echo off
rem file-backup.bat - 文件备份插件示例
setlocal enabledelayedexpansion

echo Yunmo Note File Backup Plugin
echo ==============================

rem 检查参数
if "%~1"=="" (
    echo Usage: file-backup.bat ^<source-directory^>
    echo Example: file-backup.bat "C:\MyDocuments"
    pause
    exit /b 1
)

set "SOURCE_DIR=%~1"
set "BACKUP_DIR=%SOURCE_DIR%\backup_%date:~-4,4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%"
set "BACKUP_DIR=%BACKUP_DIR: =0%"

echo Source directory: %SOURCE_DIR%
echo Backup directory: %BACKUP_DIR%

rem 创建备份目录
if not exist "%BACKUP_DIR%" mkdir "%BACKUP_DIR%"

rem 复制文件（排除备份目录本身）
for /f "delims=" %%i in ('dir /s /b "%SOURCE_DIR%" ^| findstr /v /i "\\backup_"') do (
    if exist "%%i" (
        set "REL_PATH=%%~pri"
        set "REL_PATH=!REL_PATH:%SOURCE_DIR%=!"
        set "TARGET_DIR=%BACKUP_DIR%!REL_PATH!"
        if not exist "!TARGET_DIR!" mkdir "!TARGET_DIR!"
        copy "%%i" "!TARGET_DIR!" >nul
        if !errorlevel! equ 0 (
            echo Copied: %%~nxi
        ) else (
            echo Error copying: %%~nxi
        )
    )
)

echo Backup completed!
pause
```

### VBScript 插件编写

VBScript插件适用于Windows系统，提供更强大的系统自动化功能。

#### 示例 VBScript 插件
```vbscript
' hello-world.vbs
WScript.Echo "Hello from Yunmo Note VBScript Plugin!"

Dim objFSO
Set objFSO = CreateObject("Scripting.FileSystemObject")

WScript.Echo "Current directory: " & objFSO.GetAbsolutePathName(".")

' 获取系统信息
Dim objShell
Set objShell = CreateObject("WScript.Shell")
WScript.Echo "Platform: Windows"

' 列出当前目录文件
Dim objFolder
Set objFolder = objFSO.GetFolder(".")
Dim objFile

WScript.Echo "Files in current directory:"
For Each objFile In objFolder.Files
    WScript.Echo "- " & objFile.Name
Next

WScript.Echo "Plugin execution completed."
WScript.Quit
```

#### 高级 VBScript 插件示例
```vbscript
' system-info.vbs - 系统信息收集插件
Option Explicit

Dim objFSO, objShell, objNetwork
Set objFSO = CreateObject("Scripting.FileSystemObject")
Set objShell = CreateObject("WScript.Shell")
Set objNetwork = CreateObject("WScript.Network")

WScript.Echo "Yunmo Note System Information Plugin"
WScript.Echo "====================================="

' 基本系统信息
WScript.Echo "Computer Name: " & objNetwork.ComputerName
WScript.Echo "User Name: " & objNetwork.UserName
WScript.Echo "Operating System: " & GetOSVersion()
WScript.Echo "Available Drives:"

' 磁盘信息
Dim objDriveCollection, objDrive
Set objDriveCollection = objFSO.Drives
For Each objDrive In objDriveCollection
    If objDrive.IsReady Then
        WScript.Echo "  " & objDrive.DriveLetter & ":\ - " & FormatSize(objDrive.TotalSize) & " (" & objDrive.DriveType & ")"
    End If
Next

' 写入系统信息到文件
Dim strOutputFile
strOutputFile = "system_info_" & Replace(Replace(Now, "/", ""), ":", "") & ".txt"

Dim objOutputFile
Set objOutputFile = objFSO.CreateTextFile(strOutputFile, True)
objOutputFile.WriteLine "System Information Report"
objOutputFile.WriteLine "Generated on: " & Now
objOutputFile.WriteLine ""
objOutputFile.WriteLine "Computer Name: " & objNetwork.ComputerName
objOutputFile.WriteLine "User Name: " & objNetwork.UserName
objOutputFile.WriteLine "Operating System: " & GetOSVersion()
objOutputFile.Close

WScript.Echo "System information saved to: " & strOutputFile

Function GetOSVersion()
    On Error Resume Next
    Dim objWMIService, colOS, objOS
    Set objWMIService = GetObject("winmgmts:\\.\root\cimv2")
    Set colOS = objWMIService.ExecQuery("SELECT * FROM Win32_OperatingSystem")
    
    For Each objOS In colOS
        GetOSVersion = objOS.Caption & " " & objOS.Version
        Exit For
    Next
    
    If Err.Number <> 0 Then
        GetOSVersion = "Unknown (WMI Error)"
        Err.Clear
    End If
End Function

Function FormatSize(lngSize)
    If lngSize > 1099511627776 Then
        FormatSize = Round(lngSize / 1099511627776, 2) & " TB"
    ElseIf lngSize > 1073741824 Then
        FormatSize = Round(lngSize / 1073741824, 2) & " GB"
    ElseIf lngSize > 1048576 Then
        FormatSize = Round(lngSize / 1048576, 2) & " MB"
    ElseIf lngSize > 1024 Then
        FormatSize = Round(lngSize / 1024, 2) & " KB"
    Else
        FormatSize = lngSize & " bytes"
    End If
End Function

WScript.Echo "Plugin execution completed."
```

#### 对于依赖，我预先打包了OpenCV、numpy、Pillow、Pandas、Pyqt6及其大部分附属，方便开发.如需其他，则需自行编写exe/vbs/bat或其他并在代码中使用命令调用。。。

### 插件安装和使用

1. **放置插件文件**：将插件文件(.js/.bat/.vbs)放入 `plugins/` 目录
2. **在应用中加载**：
   - 打开云墨笔记
   - 菜单栏选择"插件" → "加载插件"
   - 选择你的插件文件
3. **执行插件**：
   - 菜单栏选择"插件" → "执行插件"
   - 在弹出的对话框中选择要执行的插件
4. **管理插件**：
   - 菜单栏选择"插件" → "插件管理"
   - 可以查看、刷新和删除已安装的插件
5. **自动加载**：启动时自动加载所有 JS 插件

### 插件安全注意事项

1. **只执行可信插件**：插件可以访问你的文件系统和网络
2. **检查源代码**：在执行前务必检查插件的源代码
3. **权限控制**：插件具有运行它的用户的系统权限
4. **沙箱限制**：某些系统可能对脚本执行有额外的安全限制

## 许可证

GPLv3 许可证 - 详细信息请参见源代码。