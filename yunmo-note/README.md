# 云墨笔记 (Yunmo Note)

一款简洁优雅的文本编辑器，基于PyQt6开发，提供流畅的文本编辑体验。

## 功能特性

- 简洁直观的用户界面
- 支持多种文件格式编辑
- 语法高亮显示
- 主题切换功能
- 快捷键支持
- 文件搜索与替换
- 自动保存功能

## Windows安装说明
如果您是Windows用户，您可以直接在RELEASE中下载exe/msi/zip文件的安装包

## Linux安装说明
### 克隆仓库

```bash
git clone https://github.com/yourusername/yunmo-note.git
cd yunmo-note
```

### 创建虚拟环境

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac

```

### 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

运行主程序：

```bash
python src/main.py
```

## 开发指南

### 项目结构

```
yunmo-note/
├── src/                    # 源代码目录
│   ├── main.py             # 主程序入口
│   └── editor.py           # 编辑器核心功能
├── docs/                   # 文档目录
├── tests/                  # 测试代码目录
├── assets/                 # 资源文件目录
├── README.md               # 项目说明文档
├── LICENSE                 # 许可证文件
└── requirements.txt        # 项目依赖
```

### 运行测试

```bash
python -m pytest tests/
```

## 贡献指南

欢迎提交Issue和Pull Request来改进本项目。

## 许可证

本项目采用GPL v3.5许可证，详见[LICENSE](./LICENSE)文件。