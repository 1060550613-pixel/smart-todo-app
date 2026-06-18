# 📝 SmartTodo - 智能待办事项

> 一款基于 **PySide6** 开发的现代风格桌面待办事项管理应用，帮助你高效管理日常任务。

![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)
![PySide6](https://img.shields.io/badge/PySide6-6.4%2B-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ 功能特性

- ➕ **快速添加待办** — 输入内容回车即可添加，支持设置默认优先级
- ✏️ **编辑与删除** — 双击或选中后可编辑、删除待办事项
- ✅ **完成标记** — 一键标记完成/未完成，自动记录完成时间
- 🔴🟡🟢 **优先级分类** — 高 / 中 / 低三档优先级，颜色区分一目了然
- 💼📚🏠 **多类别管理** — 工作、学习、生活、健康、其他五大类别
- 🔍 **智能筛选** — 按类别和状态（已完成/未完成）灵活筛选
- 📊 **实时统计** — 显示总数、完成率、各优先级分布及进度条
- 💾 **数据持久化** — 自动保存到本地 JSON 文件，关闭不丢数据
- 🎨 **现代 UI** — 圆角卡片式设计，渐变按钮，护眼配色

## 📸 应用截图

### 主界面

| 添加待办 | 筛选与统计 |
|:---:|:---:|
| ![主界面1](docs/screenshot_main.png) | ![筛选界面](docs/screenshot_filter.png) |

> *运行应用后的实际效果截图*

## 🛠 技术栈

| 技术 | 说明 |
|:---|:---|
| **Python 3.10+** | 编程语言 |
| **PySide6 (Qt for Python)** | GUI 图形界面框架 |
| **QSS 样式表** | 类似 CSS 的界面美化 |
| **JSON** | 本地数据持久化存储 |

## 📁 项目结构

```
smart-todo-app/
├── main.py              # 主程序入口文件
├── main.pyw             # Windows 隐藏控制台入口
├── run_app.bat          # Windows 一键启动脚本
├── requirements.txt     # Python 依赖列表
├── .gitignore           # Git 忽略配置
├── LICENSE              # MIT 开源协议
├── README.md            # 项目说明文档
├── assets/
│   └── app.png          # 应用图标
├── data/
│   └── todos.json       # 待办数据文件（运行后自动生成）
├── docs/
│   └── screenshot_*.png # 截图文件
└── scripts/             # 脚本工具目录（预留）
```

## 🚀 安装方法

### 前置要求

- **Python 3.10** 或更高版本（推荐 3.12+）
- Windows / macOS / Linux 操作系统

### 步骤一：克隆项目

```bash
# Gitee 克隆
git clone <你的仓库地址>.git

# 进入项目目录
cd smart-todo-app
```

### 步骤二：创建虚拟环境（推荐）

```bash
# 创建虚拟环境
python -m venv .venv

# Windows 激活
.venv\Scripts\activate

# macOS/Linux 激活
source .venv/bin/activate
```

### 步骤三：安装依赖

```bash
pip install -r requirements.txt
```

### 步骤四：运行应用

```bash
# 方式一：命令行运行
python main.py

# 方式二：Windows 双击 run_app.bat
# 方式三：Windows 双击 main.pyw（无黑框）
```

> **给 WorkBuddy / OpenClaw 的一句话：**
> `请帮我安装 smart-todo-app 项目：进入项目目录，执行 python -m venv .venv && .venv\Scripts\activate && pip install -r requirements.txt，然后运行 python main.py`

## 📖 使用说明

### 基本操作

| 操作 | 方法 |
|:---|:---|
| 快速新增 | 在左侧输入框输入内容 → 按 **回车** 或点击「✨ 添加待办」 |
| 详细新增 | 点击「✨ 添加待办」→ 填写标题/优先级/分类/备注 → 确认 |
| 编辑待办 | 选中条目 → 点击「✏ 编辑」→ 修改信息 → 确认 |
| 删除待办 | 选中条目 → 点击「🗑 删除」→ 确认 |
| 完成待办 | 点击条目前的 **复选框** 即可切换完成状态 |
| 清除已完成 | 点击「🗑 清除已完成」按钮批量删除已完成的任务 |
| 筛选待办 | 使用左侧「按分类」和「按状态」下拉框进行筛选 |

### 优先级说明

| 优先级 | 颜色 | 适用场景 |
|:---:|:---:|:---|
| 🔴 高 | 红色 | 紧急重要任务 |
| 🟡 中 | 黄色 | 一般重要任务 |
| 🟢 绿色 | 可以后做的任务 |

### 分类说明

| 分类 | Emoji | 说明 |
|:---:|:---:|:---|
| 工作 | 💼 | 工作相关事务 |
| 学习 | 📚 | 学习、课程作业等 |
| 生活 | 🏠 | 生活琐事、购物清单等 |
| 健康 | 💪 | 运动、饮食、医疗等 |
| 其他 | 📌 | 不属于以上类别的任务 |

## 🏗 开发过程简述

本项目是作者在 **Python 课程作业** 中完成的桌面应用开发任务。以下是开发流程：

1. **需求分析** — 选择「待办事项」作为应用主题，功能实用且适合展示 PySide6 能力
2. **技术选型** — 采用 PySide6 作为 GUI 框架（Qt 的 Python 绑定），跨平台兼容性好
3. **UI 设计** — 参考现代化 App 设计规范，采用卡片式布局、圆角元素、渐变色方案
4. **功能实现** — 分模块实现了增删改查、筛选统计、数据持久化等功能
5. **图标设计** — 使用 AI 图像生成工具创建了专属应用图标
6. **测试调试** — 反复测试各项功能，修复边界情况，优化交互体验
7. **文档撰写** — 编写详细的 README.md 和代码注释
8. **发布部署** — 在 Gitee 创建公开仓库并上传代码

## 🤝 参与贡献

欢迎提交 Issue 和 Pull Request！

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源。

## 👨‍💻 作者

**lx** — Python 课程作业作品

---

<p align="center">
  Made with ❤️ using PySide6
</p>
