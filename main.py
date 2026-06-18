"""
智能待办事项 (Smart Todo) - 基于 PySide6 的桌面待办应用
功能: 添加、编辑、删除、完成待办事项；支持优先级分类；数据本地持久化
作者: lx
日期: 2026-04-02
"""

import sys
import json
import os
from datetime import datetime
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QListWidgetItem, QLineEdit, QPushButton, QLabel,
    QComboBox, QCheckBox, QGroupBox, QMessageBox, QTextEdit,
    QFrame, QSplitter, QDialog, QDialogButtonBox, QSpinBox,
    QSystemTrayIcon, QMenu, QStatusBar, QScrollArea, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, QSize, QTimer, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import (
    QIcon, QFont, QColor, QPalette, QPixmap, QAction,
    QPainter, QBrush, QColor, QLinearGradient, QFontDatabase
)

# ============== 数据存储路径 ==============
DATA_DIR = Path(__file__).parent / "data"
DATA_FILE = DATA_DIR / "todos.json"
DATA_DIR.mkdir(exist_ok=True)

# =------------- 优先级配置 -------------
PRIORITIES = {
    "高": {"color": "#E74C3C", "icon": "🔴", "value": 3},
    "中": {"color": "#F39C12", "icon": "🟡", "value": 2},
    "低": {"color": "#27AE60", "icon": "🟢", "value": 1},
}

# =------------- 分类配置 -------------
CATEGORIES = ["工作", "学习", "生活", "健康", "其他"]


class TodoItem:
    """待办事项数据模型"""

    def __init__(self, title: str, priority: str = "中",
                 category: str = "其他", note: str = ""):
        self.id = datetime.now().strftime("%Y%m%d%H%M%S%f")
        self.title = title
        self.priority = priority
        self.category = category
        self.note = note
        self.completed = False
        self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.completed_at = None

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "priority": self.priority,
            "category": self.category,
            "note": self.note,
            "completed": self.completed,
            "created_at": self.created_at,
            "completed_at": self.completed_at,
        }

    @classmethod
    def from_dict(cls, data):
        item = cls(data["title"], data.get("priority", "中"),
                   data.get("category", "其他"), data.get("note", ""))
        item.id = data["id"]
        item.completed = data.get("completed", False)
        item.created_at = data.get("created_at", "")
        item.completed_at = data.get("completed_at")
        return item


class DataManager:
    """数据持久化管理"""

    @staticmethod
    def load() -> list:
        if DATA_FILE.exists():
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return [TodoItem.from_dict(item) for item in data]
            except Exception:
                return []
        return []

    @staticmethod
    def save(todos: list):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump([t.to_dict() for t in todos], f,
                          ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存失败: {e}")


class AddTodoDialog(QDialog):
    """添加/编辑待办对话框"""

    def __init__(self, parent=None, todo: TodoItem = None):
        super().__init__(parent)
        self.todo = todo
        self.setWindowTitle("编辑待办" if todo else "新增待办")
        self.setMinimumWidth(420)
        self._setup_ui()
        if todo:
            self._load_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # 标题
        layout.addWidget(QLabel("标题 *"))
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("输入待办事项标题...")
        self.title_input.setMinimumHeight(36)
        layout.addWidget(self.title_input)

        # 优先级和分类（横向排列）
        row_layout = QHBoxLayout()

        prio_group = QVBoxLayout()
        prio_group.addWidget(QLabel("优先级"))
        self.prio_combo = QComboBox()
        self.prio_combo.addItems(list(PRIORITIES.keys()))
        self.prio_combo.setCurrentText("中")
        self.prio_combo.setMinimumHeight(36)
        prio_group.addWidget(self.prio_combo)
        row_layout.addLayout(prio_group, 1)

        cat_group = QVBoxLayout()
        cat_group.addWidget(QLabel("分类"))
        self.cat_combo = QComboBox()
        self.cat_combo.addItems(CATEGORIES)
        self.cat_combo.setCurrentText("其他")
        self.cat_combo.setMinimumHeight(36)
        cat_group.addWidget(self.cat_combo)
        row_layout.addLayout(cat_group, 1)

        layout.addLayout(row_layout)

        # 备注
        layout.addWidget(QLabel("备注"))
        self.note_input = QTextEdit()
        self.note_input.setPlaceholderText("添加备注信息（可选）...")
        self.note_input.setMaximumHeight(80)
        layout.addWidget(self.note_input)

        # 按钮
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _load_data(self):
        self.title_input.setText(self.todo.title)
        self.prio_combo.setCurrentText(self.todo.priority)
        self.cat_combo.setCurrentText(self.todo.category)
        self.note_input.setPlainText(self.todo.note)

    def get_data(self) -> dict:
        return {
            "title": self.title_input.text().strip(),
            "priority": self.prio_combo.currentText(),
            "category": self.cat_combo.currentText(),
            "note": self.note_input.toPlainText().strip(),
        }


class TodoListWidget(QListWidget):
    """自定义列表控件，支持更好的展示"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlternatingRowColors(True)


class MainWindow(QMainWindow):
    """主窗口"""

    def __init__(self):
        super().__init__()
        self.todos = DataManager.load()
        self.filter_category = "全部"
        self.filter_status = "全部"
        self._setup_ui()
        self._apply_styles()
        self.refresh_list()
        self._update_stats()

        # 自动保存定时器
        self.save_timer = QTimer()
        self.save_timer.timeout.connect(self._auto_save)
        self.save_timer.start(30000)  # 每30秒自动保存

    def _setup_ui(self):
        self.setWindowTitle("📝 智能待办事项 SmartTodo")
        self.setMinimumSize(900, 650)

        # 中央部件
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # ========== 左侧面板 ==========
        left_panel = QWidget()
        left_panel.setFixedWidth(280)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(16, 20, 16, 16)
        left_layout.setSpacing(12)

        # 应用标题
        app_title = QLabel("📝 SmartTodo")
        app_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        left_layout.addWidget(app_title)

        app_subtitle = QLabel("智能待办事项管理")
        app_subtitle.setStyleSheet("color: #888; font-size: 13px;")
        left_layout.addWidget(app_subtitle)
        left_layout.addSpacing(4)

        # --- 新增区域 ---
        add_group = QGroupBox("➕ 新增待办")
        add_layout = QVBoxLayout(add_group)
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("输入待办内容，回车快速添加...")
        self.input_field.setMinimumHeight(38)
        self.input_field.returnPressed.connect(self._quick_add)
        add_layout.addWidget(self.input_field)

        # 快捷优先级
        quick_row = QHBoxLayout()
        quick_row.addWidget(QLabel("默认优先级:"))
        self.quick_prio = QComboBox()
        self.quick_prio.addItems(list(PRIORITIES.keys()))
        self.quick_prio.setCurrentIndex(1)  # 默认"中"
        self.quick_prio.setFixedWidth(90)
        quick_row.addWidget(self.quick_prio)
        quick_row.addStretch()
        add_layout.addLayout(quick_row)

        add_btn = QPushButton("✨ 添加待办")
        add_btn.setMinimumHeight(40)
        add_btn.clicked.connect(self._show_add_dialog)
        add_layout.addWidget(add_btn)
        left_layout.addWidget(add_group)

        # --- 筛选区域 ---
        filter_group = QGroupBox("🔍 筛选")
        filter_layout = QVBoxLayout(filter_group)

        filter_layout.addWidget(QLabel("按分类:"))
        self.category_filter = QComboBox()
        self.category_filter.addItem("📋 全部")
        for cat in CATEGORIES:
            emoji = {"工作": "💼", "学习": "📚", "生活": "🏠",
                     "健康": "💪", "其他": "📌"}.get(cat, "📌")
            self.category_filter.addItem(f"{emoji} {cat}")
        self.category_filter.currentTextChanged.connect(self._on_filter_changed)
        filter_layout.addWidget(self.category_filter)

        filter_layout.addWidget(QLabel("按状态:"))
        self.status_filter = QComboBox()
        self.status_filter.addItems(["📋 全部", "⏳ 未完成", "✅ 已完成"])
        self.status_filter.currentTextChanged.connect(self._on_filter_changed)
        filter_layout.addWidget(self.status_filter)
        left_layout.addWidget(filter_group)

        # --- 统计区域 ---
        stats_group = QGroupBox("📊 统计")
        stats_layout = QVBoxLayout(stats_group)
        self.stats_label = QLabel()
        self.stats_label.setFont(QFont("Consolas", 11))
        stats_layout.addWidget(self.stats_label)
        left_layout.addWidget(stats_group)

        left_layout.addStretch()

        # 操作按钮
        clear_done_btn = QPushButton("🗑 清除已完成")
        clear_done_btn.clicked.connect(self._clear_completed)
        left_layout.addWidget(clear_done_btn)

        # ========== 右侧面板 ==========
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(16, 16, 16, 8)
        right_layout.setSpacing(8)

        # 列表标题栏
        list_header = QHBoxLayout()
        list_title = QLabel("📋 待办列表")
        list_title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        list_header.addWidget(list_title)
        list_header.addStretch()

        self.count_label = QLabel()
        list_header.addWidget(self.count_label)
        right_layout.addLayout(list_header)

        # 待办列表
        self.todo_list = TodoListWidget()
        self.todo_list.setFont(QFont("Microsoft YaHei UI", 10))
        self.todo_list.itemChanged.connect(self._on_item_toggled)
        right_layout.addWidget(self.todo_list)

        # 底部按钮栏
        btn_bar = QHBoxLayout()
        edit_btn = QPushButton("✏ 编辑")
        edit_btn.clicked.connect(self._edit_todo)
        delete_btn = QPushButton("🗑 删除")
        delete_btn.clicked.connect(self._delete_todo)
        btn_bar.addWidget(edit_btn)
        btn_bar.addWidget(delete_btn)
        btn_bar.addStretch()
        right_layout.addLayout(btn_bar)

        # 状态栏
        self.setStatusBar(QStatusBar())
        self.statusBar().showMessage("就绪 💡 提示: 双击条目可编辑，拖动可排序")

        # 组装
        main_layout.addWidget(left_panel)
        # 分隔线
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.VLine)
        separator.setStyleSheet("color: #ddd;")
        main_layout.addWidget(separator)
        main_layout.addWidget(right_panel, 1)

    def _apply_styles(self):
        """应用现代化样式表"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f7fa;
            }
            QWidget {
                font-family: 'Microsoft YaHei UI', 'Segoe UI', sans-serif;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 10px;
                background-color: white;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 12px;
                padding: 0 6px;
                color: #444;
                font-size: 12px;
            }
            QLineEdit {
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                padding: 6px 12px;
                font-size: 13px;
                background: white;
                selection-background-color: #4a9eff;
            }
            QLineEdit:focus {
                border-color: #4a9eff;
            }
            QTextEdit {
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                padding: 6px 12px;
                font-size: 13px;
                background: white;
            }
            QTextEdit:focus {
                border-color: #4a9eff;
            }
            QPushButton {
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: bold;
                color: white;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #4a9eff, stop:1 #357ae8);
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #5aadff, stop:1 #4a9eff);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #357ae8, stop:1 #2868c8);
            }
            QPushButton[text*='清除'], QPushButton[text*='删除'] {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ff6b6b, stop:1 #ee5a52);
            }
            QPushButton[text*='清除']:hover, QPushButton[text*='删除']:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ff8787, stop:1 #ff6b6b);
            }
            QComboBox {
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                padding: 6px 12px;
                min-height: 28px;
                background: white;
                font-size: 13px;
            }
            QComboBox:focus, QComboBox:on {
                border-color: #4a9eff;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #888;
                margin-right: 10px;
            }
            QComboBox QAbstractItemView {
                border: 1px solid #ddd;
                border-radius: 6px;
                background: white;
                selection-background-color: #4a9eff;
                selection-color: white;
            }
            QListWidget {
                border: 1px solid #e0e0e0;
                border-radius: 10px;
                background: white;
                outline: none;
                padding: 4px;
                font-size: 13px;
            }
            QListWidget::item {
                border-radius: 8px;
                padding: 10px 12px;
                margin: 2px 4px;
            }
            QListWidget::item:selected {
                background-color: #e8f4fd;
                color: #333;
            }
            QListWidget::item:hover {
                background-color: #f0f7ff;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border-radius: 5px;
                border: 2px solid #ccc;
                background: white;
            }
            QCheckBox::indicator:checked {
                background-color: #27AE60;
                border-color: #27AE60;
                image: url(none);  /* 使用文本勾选 */
            }
            QStatusBar {
                background: #f0f0f0;
                font-size: 12px;
                color: #666;
            }
        """)

    def refresh_list(self):
        """刷新列表显示"""
        self.todo_list.blockSignals(True)
        self.todo_list.clear()

        filtered = [t for t in self.todos if self._match_filter(t)]

        # 排序：未完成在前，按优先级排序，同优先级按创建时间
        filtered.sort(key=lambda t: (
            t.completed,
            -PRIORITIES.get(t["priority"], {}).get("value", 0) if isinstance(t, dict) else -PRIORITIES[t.priority]["value"],
            t.created_at if isinstance(t, dict) else t.created_at
        ))

        for todo in filtered:
            if isinstance(todo, dict):
                todo = TodoItem.from_dict(todo)
            self._add_item_to_widget_list(todo)

        self.todo_list.blockSignals(False)
        self._update_count()

    def _create_list_item(self, todo: TodoItem) -> QListWidgetItem:
        """创建列表项"""
        prio_info = PRIORITIES.get(todo.priority, PRIORITIES["中"])

        # 构建显示文本
        title_text = todo.title
        if todo.completed:
            title_text = f"<s style='color:#999'>{title_text}</s>"

        category_emoji = {"工作": "💼", "学习": "📚", "生活": "🏠",
                         "健康": "💪", "其他": "📌"}.get(todo.category, "📌")

        detail = f"{prio_info['icon']} {todo.title}"
        meta = f"{category_emoji} {todo.category}  ·  🕐 {todo.created_at}"

        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(2)

        # 第一行：复选框 + 标题
        row1 = QHBoxLayout()
        row1.setContentsMargins(0, 0, 0, 0)
        checkbox = QCheckBox()
        checkbox.setChecked(todo.completed)
        checkbox.setProperty("todo_id", todo.id)
        checkbox.stateChanged.connect(lambda s, tid=todo.id: self._toggle_todo(tid, bool(s)))

        title_lbl = QLabel(title_text if not todo.completed else f"<s style='color:#aaa'>{todo.title}</s>")
        title_lbl.setFont(QFont("Microsoft YaHei UI", 11, QFont.Weight.Medium if not todo.completed else QFont.Weight.Normal))

        if not todo.completed:
            title_lbl.setStyleSheet(f"color: #333;")
        else:
            title_lbl.setStyleSheet("color: #aaa;")

        row1.addWidget(checkbox)
        row1.addWidget(title_lbl, 1)
        layout.addLayout(row1)

        # 第二行：元信息
        row2 = QHBoxLayout()
        row2.setContentsMargins(26, 0, 0, 0)
        meta_lbl = QLabel(meta)
        meta_lbl.setStyleSheet("color: #999; font-size: 11px;")
        row2.addWidget(meta_lbl)
        row2.addStretch()

        # 优先级标签
        prio_tag = QLabel(f" {todo.priority} ")
        prio_tag.setStyleSheet(
            f"background: {prio_info['color']}; color: white;"
            f"border-radius: 4px; padding: 1px 8px; font-size: 11px; font-weight: bold;"
        )
        row2.addWidget(prio_tag)
        layout.addLayout(row2)

        # 备注行
        if todo.note:
            row3 = QHBoxLayout()
            row3.setContentsMargins(26, 0, 0, 0)
            note_lbl = QLabel(f"📄 {todo.note[:30]}{'...' if len(todo.note)>30 else ''}")
            note_lbl.setStyleSheet("color: #bbb; font-size: 10px;")
            row3.addWidget(note_lbl)
            layout.addLayout(row3)

        widget.setLayout(layout)
        widget.setProperty("todo_id", todo.id)

        item = QListWidgetItem()
        item.setSizeHint(widget.sizeHint())
        item.setData(Qt.ItemDataRole.UserRole, todo.id)
        item.setData(Qt.ItemDataRole.ToolTipRole, f"{todo.title}\n{todo.note or '无备注'}\n创建于: {todo.created_at}")

        return item, widget

    def _add_item_to_widget_list(self, todo: TodoItem):
        """将待办项添加到列表（使用自定义widget方式）"""
        result = self._create_list_item(todo)
        if isinstance(result, tuple):
            item, widget = result
            self.todo_list.addItem(item)
            self.todo_list.setItemWidget(item, widget)
        else:
            self.todo_list.addItem(result)

    def _match_filter(self, todo) -> bool:
        """检查是否匹配筛选条件"""
        if isinstance(todo, dict):
            pass
        else:
            todo_dict = todo.to_dict()
            todo = todo_dict

        # 分类筛选
        cat_text = self.category_filter.currentText()
        if "全部" not in cat_text:
            cat_name = cat_text.split(" ", 1)[-1] if " " in cat_text else cat_text
            if todo.get("category", "") != cat_name:
                return False

        # 状态筛选
        status_text = self.status_filter.currentText()
        if "已完成" in status_text and not todo.get("completed"):
            return False
        elif "未完成" in status_text and todo.get("completed"):
            return False

        return True

    def _toggle_todo(self, todo_id: str, completed: bool):
        """切换完成状态"""
        for todo in self.todos:
            if todo.id == todo_id:
                todo.completed = completed
                todo.completed_at = datetime.now().strftime(
                    "%Y-%m-%d %H:%M") if completed else None
                break
        self.refresh_list()
        self._update_stats()
        DataManager.save(self.todos)

    def _on_item_toggled(self, item: QListWidgetItem):
        """列表项状态变化"""
        pass

    def _quick_add(self):
        """快捷添加"""
        text = self.input_field.text().strip()
        if not text:
            return
        todo = TodoItem(text, self.quick_prio.currentText(), "其他")
        self.todos.append(todo)
        self.input_field.clear()
        self.refresh_list()
        self._update_stats()
        DataManager.save(self.todos)

    def _show_add_dialog(self):
        """显示新增/编辑对话框"""
        dialog = AddTodoDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            if not data["title"]:
                QMessageBox.warning(self, "提示", "标题不能为空！")
                return
            todo = TodoItem(**data)
            self.todos.append(todo)
            self.refresh_list()
            self._update_stats()
            DataManager.save(self.todos)

    def _edit_todo(self):
        """编辑选中项"""
        current = self.todo_list.currentItem()
        if not current:
            QMessageBox.information(self, "提示", "请先选择一个待办事项！")
            return

        todo_id = current.data(Qt.ItemDataRole.UserRole)
        todo = next((t for t in self.todos if t.id == todo_id), None)
        if not todo:
            return

        dialog = AddTodoDialog(self, todo)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            if not data["title"]:
                QMessageBox.warning(self, "提示", "标题不能为空！")
                return
            todo.title = data["title"]
            todo.priority = data["priority"]
            todo.category = data["category"]
            todo.note = data["note"]
            self.refresh_list()
            DataManager.save(self.todos)

    def _delete_todo(self):
        """删除选中项"""
        current = self.todo_list.currentItem()
        if not current:
            QMessageBox.information(self, "提示", "请先选择一个待办事项！")
            return

        reply = QMessageBox.question(
            self, "确认删除", "确定要删除这个待办事项吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            todo_id = current.data(Qt.ItemDataRole.UserRole)
            self.todos = [t for t in self.todos if t.id != todo_id]
            self.refresh_list()
            self._update_stats()
            DataManager.save(self.todos)

    def _clear_completed(self):
        """清除所有已完成的待办"""
        completed_count = sum(1 for t in self.todos if t.completed)
        if completed_count == 0:
            QMessageBox.information(self, "提示", "没有已完成的待办事项！")
            return

        reply = QMessageBox.question(
            self, "确认清除",
            f"确定要清除 {completed_count} 个已完成的待办事项吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.todos = [t for t in self.todos if not t.completed]
            self.refresh_list()
            self._update_stats()
            DataManager.save(self.todos)

    def _on_filter_changed(self):
        """筛选条件改变"""
        self.refresh_list()

    def _update_stats(self):
        """更新统计信息"""
        total = len(self.todos)
        done = sum(1 for t in self.todos if t.completed)
        pending = total - done

        high = sum(1 for t in self.todos if t.priority == "高" and not t.completed)
        mid = sum(1 for t in self.todos if t.priority == "中" and not t.completed)
        low = sum(1 for t in self.todos if t.priority == "低" and not t.completed)

        completion_rate = (done / total * 100) if total > 0 else 0

        stats_text = (
            f"总计: <b>{total}</b> 件\n"
            f"✅ 已完成: <span style='color:#27AE60'>{done}</span>\n"
            f"⏳ 待处理: <span style='color:#E74C3C'>{pending}</span>\n"
            f"─────────────\n"
            f"🔴 高优先级: {high}\n"
            f"🟡 中优先级: {mid}\n"
            f"🟢 低优先级: {low}\n"
            f"─────────────\n"
            f"完成率: {completion_rate:.1f}%"
        )

        progress_pct = int(completion_rate)
        bar_filled = "█" * (progress_pct // 5)
        bar_empty = "░" * (20 - progress_pct // 5)
        stats_text += f"\n[{bar_filled}{bar_empty}]"

        self.stats_label.setText(stats_text)

    def _update_count(self):
        """更新计数标签"""
        total = self.todo_list.count()
        self.count_label.setText(f"共 {total} 条")

    def _auto_save(self):
        """自动保存"""
        DataManager.save(self.todos)

    def closeEvent(self, event):
        """关闭时保存"""
        DataManager.save(self.todos)
        event.accept()


def main():
    """程序入口"""
    # 高DPI支持
    if hasattr(Qt, 'HighDpiScaleFactorRoundingPolicy'):
        QApplication.setHighDpiScaleFactorRoundingPolicy(
            Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
        )

    app = QApplication(sys.argv)
    app.setApplicationName("SmartTodo")
    app.setApplicationDisplayName("智能待办事项")

    window = MainWindow()

    # 尝试设置图标
    icon_path = Path(__file__).parent / "assets" / "app.png"
    if icon_path.exists():
        window.setWindowIcon(QIcon(str(icon_path)))

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
