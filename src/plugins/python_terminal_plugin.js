/**
 * Python 终端插件
 * 为云墨笔记提供 Python 代码执行和集成终端功能
 */

console.log("Python Terminal Plugin loaded");

// 初始化插件 - 添加菜单项和工具栏
const initCommands = [
    {
        cmd: "add_menu_item",
        id: "python_terminal_menu",
        path: "插件",
        label: "Python 终端"
    },
    {
        cmd: "add_menu_item",
        id: "run_python_code",
        path: "插件/Python 终端",
        label: "运行 Python 代码"
    },
    {
        cmd: "add_menu_item",
        id: "open_python_terminal",
        path: "插件/Python 终端",
        label: "打开 Python 终端"
    },
    {
        cmd: "add_menu_item",
        id: "run_cmd_command",
        path: "插件/Python 终端",
        label: "执行 CMD 命令"
    },
    {
        cmd: "add_menu_item",
        id: "import_python_lib",
        path: "插件/Python 终端",
        label: "导入 Python 库"
    },
    {
        cmd: "add_toolbar",
        id: "python_toolbar",
        label: "Python 工具"
    },
    {
        cmd: "add_widget",
        id: "run_python_btn",
        type: "button",
        label: "运行 Python",
        parent: "python_toolbar",
        callback: true
    },
    {
        cmd: "add_widget",
        id: "run_cmd_btn",
        type: "button",
        label: "执行 CMD",
        parent: "python_toolbar",
        callback: true
    }
];

// 发送初始化命令
initCommands.forEach(command => {
    process.stdout.write(JSON.stringify(command) + "\n");
});

// 监听来自主程序的消息
process.stdin.setEncoding('utf8');
process.stdin.on('data', (data) => {
    try {
        const messages = data.trim().split('\n');
        for (const message of messages) {
            if (message.trim() === '') continue;
            const msgObj = JSON.parse(message);
            handleMessage(msgObj);
        }
    } catch (e) {
        console.error("Error parsing message:", e.message);
    }
});

let currentWindowId = null;

function handleMessage(msg) {
    if (msg.event === "init") {
        console.log("Plugin initialized");
    } 
    // 菜单项处理
    else if (msg.cmd === "menu_click" && msg.id === "run_python_code") {
        const request = {
            cmd: "get_selected_text",
            req_id: "get_selected_python_code"
        };
        process.stdout.write(JSON.stringify(request) + "\n");
    } 
    else if (msg.cmd === "menu_click" && msg.id === "open_python_terminal") {
        openPythonTerminal();
    } 
    else if (msg.cmd === "menu_click" && msg.id === "run_cmd_command") {
        openCmdTerminal();
    } 
    else if (msg.cmd === "menu_click" && msg.id === "import_python_lib") {
        importPythonLibrary();
    } 
    // 工具栏按钮处理
    else if (msg.cmd === "widget_callback" && msg.id === "run_python_btn") {
        const request = {
            cmd: "get_selected_text",
            req_id: "get_selected_python_code_toolbar"
        };
        process.stdout.write(JSON.stringify(request) + "\n");
    } 
    else if (msg.cmd === "widget_callback" && msg.id === "run_cmd_btn") {
        openCmdTerminal();
    } 
    // 响应处理
    else if (msg.cmd === "get_selected_text" && msg.req_id && 
               (msg.req_id.includes("get_selected_python_code"))) {
        runPythonCode(msg.result || "");
    } 
    else if (msg.cmd === "python_execution_result") {
        displayResult(msg.output, msg.error, msg.exitCode);
    } 
    else if (msg.cmd === "response" && msg.req_id && 
             (msg.req_id.includes("get_selected_python_code"))) {
        runPythonCode(msg.result || "");
    } 
    // 新增API功能处理
    else if (msg.cmd === "import_library_result") {
        handleLibraryImportResult(msg.success, msg.message);
    } 
    else if (msg.cmd === "cmd_execution_result") {
        displayCmdResult(msg.command, msg.output, msg.error, msg.exitCode);
    }
}

function runPythonCode(code) {
    if (!code || code.trim() === "") {
        const alertCmd = {
            cmd: "alert",
            message: "没有选中任何代码或当前文档为空。",
            title: "Python 终端"
        };
        process.stdout.write(JSON.stringify(alertCmd) + "\n");
        return;
    }

    const { spawn } = require('child_process');
    const fs = require('fs');
    const path = require('path');
    const os = require('os');
    
    // 创建一个临时文件来运行Python代码
    const tempFilePath = path.join(os.tmpdir(), `yunmonote_python_${Date.now()}.py`);
    
    try {
        fs.writeFileSync(tempFilePath, code, 'utf8');
        
        // 尝试添加插件库路径到Python环境中
        const pythonProcess = spawn('python', ['-c', `
import sys
import os
# 添加插件库路径
plugin_lib_path = os.path.join(os.getcwd(), 'plugin_lib')
if os.path.exists(plugin_lib_path):
    sys.path.insert(0, plugin_lib_path)
exec(open('${tempFilePath}').read())
`]);
        
        let output = "";
        let errorOutput = "";
        
        pythonProcess.stdout.on('data', (data) => {
            output += data.toString();
        });
        
        pythonProcess.stderr.on('data', (data) => {
            errorOutput += data.toString();
        });
        
        pythonProcess.on('close', (code) => {
            // 删除临时文件
            try {
                fs.unlinkSync(tempFilePath);
            } catch (e) {
                console.warn("Could not delete temporary file:", e.message);
            }
            
            // 发送结果回主程序
            const result = {
                cmd: "python_execution_result",
                output: output,
                error: errorOutput,
                exitCode: code,
                req_id: "python_execution_completed"
            };
            process.stdout.write(JSON.stringify(result) + "\n");
        });
        
    } catch (e) {
        const result = {
            cmd: "python_execution_result",
            output: "",
            error: "执行失败: " + e.message,
            exitCode: 1
        };
        process.stdout.write(JSON.stringify(result) + "\n");
    }
}

function openPythonTerminal() {
    // 创建一个交互式的Python终端窗口
    const terminalWindowSpec = {
        cmd: "open_window",
        id: "python_terminal_window",
        title: "Python 终端",
        structure: {
            type: "dialog",
            layout: "vertical",
            elements: [
                {
                    type: "label",
                    text: "Python 终端输出:"
                },
                {
                    type: "textedit",
                    id: "output_area",
                    readOnly: true,
                    height: 200
                },
                {
                    type: "label",
                    text: "输入 Python 代码:"
                },
                {
                    type: "textedit",
                    id: "input_area",
                    height: 150
                },
                {
                    type: "horizontal_layout",
                    elements: [
                        {
                            type: "button",
                            id: "run_code_btn",
                            text: "运行代码",
                            callback: true
                        },
                        {
                            type: "button",
                            id: "clear_output_btn",
                            text: "清空输出",
                            callback: true
                        }
                    ]
                }
            ]
        }
    };
    
    process.stdout.write(JSON.stringify(terminalWindowSpec) + "\n");
    currentWindowId = "python_terminal_window";
}

function openCmdTerminal() {
    // 请求用户输入CMD命令
    const inputRequest = {
        cmd: "show_input_dialog",
        id: "cmd_input",
        title: "执行 CMD 命令",
        prompt: "请输入要执行的 CMD 命令:",
        defaultValue: "dir"
    };
    process.stdout.write(JSON.stringify(inputRequest) + "\n");
}

function importPythonLibrary() {
    // 请求用户选择库文件
    const fileRequest = {
        cmd: "show_file_dialog",
        id: "library_import",
        title: "选择 Python 库文件",
        filter: "Python Files (*.py *.pyd *.so);;All Files (*)",
        mode: "open"
    };
    process.stdout.write(JSON.stringify(fileRequest) + "\n");
}

function displayResult(output, error, exitCode) {
    // 创建结果显示窗口
    const resultWindowSpec = {
        cmd: "open_window",
        id: "python_result_window",
        title: "Python 执行结果",
        structure: {
            type: "dialog",
            layout: "vertical",
            elements: [
                {
                    type: "label",
                    text: `执行结果 (退出码: ${exitCode}):`
                },
                {
                    type: "textedit",
                    id: "result_output",
                    readOnly: true,
                    height: 300,
                    value: (output ? `输出:\n${output}` : "") + 
                           (error ? `\n错误:\n${error}` : "")
                },
                {
                    type: "horizontal_layout",
                    elements: [
                        {
                            type: "button",
                            id: "close_result_btn",
                            text: "关闭",
                            callback: true
                        }
                    ]
                }
            ]
        }
    };
    
    process.stdout.write(JSON.stringify(resultWindowSpec) + "\n");
}

function displayCmdResult(command, output, error, exitCode) {
    const resultWindowSpec = {
        cmd: "open_window",
        id: "cmd_result_window",
        title: "CMD 执行结果",
        structure: {
            type: "dialog",
            layout: "vertical",
            elements: [
                {
                    type: "label",
                    text: `CMD 命令: ${command}`
                },
                {
                    type: "label",
                    text: `执行结果 (退出码: ${exitCode}):`
                },
                {
                    type: "textedit",
                    id: "result_output",
                    readOnly: true,
                    height: 300,
                    value: (output ? `输出:\n${output}` : "") + 
                           (error ? `\n错误:\n${error}` : "")
                },
                {
                    type: "horizontal_layout",
                    elements: [
                        {
                            type: "button",
                            id: "close_result_btn",
                            text: "关闭",
                            callback: true
                        }
                    ]
                }
            ]
        }
    };
    
    process.stdout.write(JSON.stringify(resultWindowSpec) + "\n");
}

function handleLibraryImportResult(success, message) {
    const alertCmd = {
        cmd: "alert",
        message: success ? `库导入成功: ${message}` : `库导入失败: ${message}`,
        title: "Python 库导入"
    };
    process.stdout.write(JSON.stringify(alertCmd) + "\n");
}