"""
TeacherProfileManager.py - Professional UI/UX Redesign
All buttons have smooth rounded corners (border-radius: 40px)
Toolbar buttons resized to half original size with smaller text
Skill dialog buttons now have black text and dialog height increased by 20%
REAL API INTEGRATION with account_config (shared authentication)
Added Working Hours Schedule Tab for teacher availability
Fixed QThread destruction issue with proper cleanup
Converted from QMainWindow to QWidget for embedding in ModernAccountPage
Fixed NoneType iteration errors
Fixed schedule display - properly shows loaded working hours
Fixed data parsing for server response format
Removed Performance Statistics section
Added colored labels in Basic Information tab
Fixed save_working_hours unpacking error
Vertical tab bar with SVG icons for compact square layout
Fixed SSL certificate verification issues
Fixed QStackedWidget import error
Fixed lambda function parameter error
Smooth corners and ocean blue color scheme for tab bar
"""

import json
import os
import traceback
from datetime import datetime
from functools import partial
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QTextEdit, QComboBox, QSpinBox,
    QDoubleSpinBox, QListWidget, QListWidgetItem, QMessageBox,
    QTabWidget, QGroupBox, QFormLayout, QScrollArea, QFrame,
    QGridLayout, QInputDialog, QDialog, QDialogButtonBox, QToolBar,
    QToolButton, QMenu, QSizePolicy, QSplitter, QGridLayout as QGridLayoutWidget,
    QStackedWidget
)
from PySide6.QtCore import Qt, QTimer, QSize, QPropertyAnimation, QEasingCurve, QThread, Signal
from PySide6.QtGui import QFont, QColor, QPalette, QLinearGradient, QBrush, QAction, QIcon, QPainter, QPainterPath, QPixmap, QPen

# Import account_config for shared authentication
from .account_config import account_config


class ApiWorker(QThread):
    """Thread for making API calls without freezing UI - with proper cleanup"""
    finished = Signal(object)
    error = Signal(str)

    def __init__(self, func, *args, **kwargs):
        super().__init__()
        self.func = func
        self.args = args
        self.kwargs = kwargs
        self._is_running = True

    def run(self):
        try:
            if self._is_running:
                result = self.func(*self.args, **self.kwargs)
                if self._is_running:
                    self.finished.emit(result)
        except Exception as e:
            if self._is_running:
                self.error.emit(str(e))

    def stop(self):
        """Safely stop the thread"""
        if not self._is_running:
            return
        self._is_running = False
        if self.isRunning():
            self.quit()
            self.wait(1000)  # Wait up to 1 second for thread to finish


class SmoothDialog(QDialog):
    """Base dialog with smooth corners"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        path = QPainterPath()
        path.addRoundedRect(self.rect(), 20, 20)

        painter.fillPath(path, QColor(255, 255, 255))
        painter.setPen(QColor(230, 230, 250))
        painter.drawPath(path)


class SkillDialog(SmoothDialog):
    def __init__(self, parent=None, skill_name="", skill_level=3):
        super().__init__(parent)
        self.setWindowTitle("Add/Edit Skill")
        self.setFixedSize(420, 336)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(24)

        title = QLabel("✏️ " + ("Edit Skill" if skill_name else "Add New Skill"))
        title.setStyleSheet("font-size: 20px; font-weight: 800; color: #1e293b; margin-bottom: 8px;")
        layout.addWidget(title)

        form_layout = QFormLayout()
        form_layout.setSpacing(18)

        self.skill_name_input = QLineEdit()
        self.skill_name_input.setText(skill_name)
        self.skill_name_input.setPlaceholderText("e.g., Python, Teaching, Design")
        self.skill_name_input.setStyleSheet("""
            QLineEdit {
                padding: 12px 16px;
                border: 2px solid #e2e8f0;
                border-radius: 16px;
                font-size: 13px;
                color: #0f172a;
                background: white;
            }
            QLineEdit:focus {
                border-color: #4f46e5;
            }
        """)

        self.skill_level_input = QSpinBox()
        self.skill_level_input.setRange(1, 5)
        self.skill_level_input.setValue(skill_level)
        self.skill_level_input.setSuffix(" / 5")
        self.skill_level_input.setStyleSheet("""
            QSpinBox {
                padding: 10px 16px;
                border: 2px solid #e2e8f0;
                border-radius: 16px;
                color: #0f172a;
                background: white;
            }
            QSpinBox:focus {
                border-color: #4f46e5;
            }
        """)

        form_layout.addRow("Skill Name:", self.skill_name_input)
        form_layout.addRow("Proficiency Level:", self.skill_level_input)

        button_widget = QWidget()
        button_layout = QHBoxLayout(button_widget)
        button_layout.setContentsMargins(0, 8, 0, 0)
        button_layout.setSpacing(12)

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setFixedSize(56, 56)
        self.cancel_btn.setCursor(Qt.PointingHandCursor)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background: #f1f5f9;
                color: #000000;
                border: 1px solid #e2e8f0;
                border-radius: 28px;
                min-width: 56px;
                min-height: 56px;
                max-width: 56px;
                max-height: 56px;
                font-weight: 600;
                font-size: 14px;
            }
            QPushButton:hover { background: #e2e8f0; }
        """)
        self.cancel_btn.clicked.connect(self.reject)

        self.ok_btn = QPushButton("✓")
        self.ok_btn.setFixedSize(56, 56)
        self.ok_btn.setCursor(Qt.PointingHandCursor)
        self.ok_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4f46e5, stop:1 #9333ea);
                color: #000000;
                border: none;
                border-radius: 28px;
                font-weight: 600;
                font-size: 18px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #6366f1, stop:1 #a855f7);
            }
        """)
        self.ok_btn.clicked.connect(self.accept)

        button_layout.addStretch()
        button_layout.addWidget(self.cancel_btn)
        button_layout.addWidget(self.ok_btn)

        layout.addLayout(form_layout)
        layout.addWidget(button_widget)

    def get_skill_data(self):
        return {
            "skill_name": self.skill_name_input.text().strip(),
            "level": self.skill_level_input.value()
        }


class SpecialtyDialog(SmoothDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Specialty")
        self.setFixedSize(420, 317)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(24)

        title = QLabel("🎯 Add New Specialty")
        title.setStyleSheet("font-size: 20px; font-weight: 800; color: #1e293b; margin-bottom: 8px;")
        layout.addWidget(title)

        form_layout = QFormLayout()
        form_layout.setSpacing(18)

        self.specialty_input = QLineEdit()
        self.specialty_input.setPlaceholderText("e.g., Web Development, Drawing, Music")
        self.specialty_input.setStyleSheet("""
            QLineEdit {
                padding: 12px 16px;
                border: 2px solid #e2e8f0;
                border-radius: 16px;
                font-size: 13px;
                color: #0f172a;
                background: white;
            }
            QLineEdit:focus { border-color: #4f46e5; }
        """)

        form_layout.addRow("Specialty:", self.specialty_input)

        button_widget = QWidget()
        button_layout = QHBoxLayout(button_widget)
        button_layout.setContentsMargins(0, 8, 0, 0)
        button_layout.setSpacing(12)

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setFixedSize(56, 56)
        self.cancel_btn.setCursor(Qt.PointingHandCursor)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background: #f1f5f9;
                color: #000000;
                border: 1px solid #e2e8f0;
                border-radius: 28px;
                font-weight: 600;
                font-size: 14px;
            }
            QPushButton:hover { background: #e2e8f0; }
        """)
        self.cancel_btn.clicked.connect(self.reject)

        self.ok_btn = QPushButton("+")
        self.ok_btn.setFixedSize(56, 56)
        self.ok_btn.setCursor(Qt.PointingHandCursor)
        self.ok_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #4f46e5, stop:1 #9333ea);
                color: #000000;
                border: none;
                border-radius: 28px;
                font-weight: 600;
                font-size: 18px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #6366f1, stop:1 #a855f7);
            }
        """)
        self.ok_btn.clicked.connect(self.accept)

        button_layout.addStretch()
        button_layout.addWidget(self.cancel_btn)
        button_layout.addWidget(self.ok_btn)

        layout.addLayout(form_layout)
        layout.addWidget(button_widget)

    def get_specialty(self):
        return self.specialty_input.text().strip()


class EditableSkillItem(QWidget):
    def __init__(self, skill_name, level, parent=None):
        super().__init__(parent)
        self.skill_name = skill_name
        self.level = level

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)

        info_widget = QWidget()
        info_layout = QHBoxLayout(info_widget)
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setSpacing(12)

        self.name_label = QLabel(skill_name)
        self.name_label.setStyleSheet("font-size: 15px; font-weight: 600; color: #1e293b;")

        self.level_bar = self.create_level_bar(level)

        info_layout.addWidget(self.name_label)
        info_layout.addWidget(self.level_bar)
        info_layout.addStretch()

        self.edit_btn = QPushButton("✏️")
        self.edit_btn.setFixedSize(44, 44)
        self.edit_btn.setToolTip("Edit skill")
        self.edit_btn.setCursor(Qt.PointingHandCursor)
        self.edit_btn.setStyleSheet("""
            QPushButton {
                background: #f1f5f9;
                color: #475569;
                border: none;
                border-radius: 22px;
                font-size: 18px;
                font-weight: 600;
            }
            QPushButton:hover { background: #e2e8f0; }
        """)

        self.delete_btn = QPushButton("🗑️")
        self.delete_btn.setFixedSize(44, 44)
        self.delete_btn.setToolTip("Delete skill")
        self.delete_btn.setCursor(Qt.PointingHandCursor)
        self.delete_btn.setStyleSheet("""
            QPushButton {
                background: #fee2e2;
                color: #dc2626;
                border: none;
                border-radius: 22px;
                font-size: 18px;
                font-weight: 600;
            }
            QPushButton:hover { background: #fecaca; }
        """)

        layout.addWidget(info_widget, 1)
        layout.addWidget(self.edit_btn)
        layout.addWidget(self.delete_btn)

        self.setStyleSheet("""
            EditableSkillItem {
                background: white;
                border-radius: 20px;
                margin: 4px 0;
            }
            EditableSkillItem:hover { background: #fafcff; }
        """)

    def create_level_bar(self, level):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        colors = ["#dc2626", "#f97316", "#eab308", "#22c55e", "#10b981"]
        for i in range(5):
            bar = QLabel("●")
            bar.setFixedSize(18, 18)
            if i < level:
                bar.setStyleSheet(f"color: {colors[level-1]}; font-size: 14px;")
            else:
                bar.setStyleSheet("color: #cbd5e1; font-size: 14px;")
            layout.addWidget(bar)
        return widget


class EditableSpecialtyItem(QWidget):
    def __init__(self, specialty, parent=None):
        super().__init__(parent)
        self.specialty = specialty

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)

        self.name_label = QLabel(f"🎯 {specialty}")
        self.name_label.setStyleSheet("font-size: 15px; font-weight: 600; color: #1e293b;")

        self.delete_btn = QPushButton("🗑️")
        self.delete_btn.setFixedSize(44, 44)
        self.delete_btn.setToolTip("Delete specialty")
        self.delete_btn.setCursor(Qt.PointingHandCursor)
        self.delete_btn.setStyleSheet("""
            QPushButton {
                background: #fee2e2;
                color: #dc2626;
                border: none;
                border-radius: 22px;
                font-size: 18px;
                font-weight: 600;
            }
            QPushButton:hover { background: #fecaca; }
        """)

        layout.addWidget(self.name_label, 1)
        layout.addWidget(self.delete_btn)

        self.setStyleSheet("""
            EditableSpecialtyItem {
                background: white;
                border-radius: 20px;
                margin: 4px 0;
            }
            EditableSpecialtyItem:hover { background: #fafcff; }
        """)


class VerticalTabWidget(QWidget):
    """Custom vertical tab widget with icons - Ocean Blue theme"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.tabs = []
        self.current_index = 0
        self.tab_buttons_list = []
        self.stacked_widget = None
        self.sidebar = None
        self.content_area = None
        self.setup_ui()
        
    def setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Left sidebar with tab buttons - Ocean Blue theme with smooth corners
        self.sidebar = QWidget()
        self.sidebar.setFixedWidth(60)
        self.sidebar.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #006994, stop:0.5 #0088B8, stop:1 #00A6D9);
                border-radius: 24px 0 0 24px;
                border: none;
            }
        """)
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(8, 16, 8, 16)
        sidebar_layout.setSpacing(8)
        
        # Tab buttons container
        tab_buttons_widget = QWidget()
        tab_buttons_widget.setStyleSheet("background: transparent;")
        tab_buttons_layout = QVBoxLayout(tab_buttons_widget)
        tab_buttons_layout.setContentsMargins(0, 0, 0, 0)
        tab_buttons_layout.setSpacing(4)
        
        # Tab definitions with icons
        self.tab_defs = [
            {"icon": "📋", "tooltip": "Basic Information"},
            {"icon": "⭐", "tooltip": "Skills & Expertise"},
            {"icon": "🎯", "tooltip": "Specialties"},
            {"icon": "💰", "tooltip": "Pricing"},
            {"icon": "🕒", "tooltip": "Working Hours"}
        ]
        
        self.tab_buttons_list = []
        for i, tab_def in enumerate(self.tab_defs):
            btn = QPushButton(tab_def["icon"])
            btn.setFixedSize(44, 44)
            btn.setToolTip(tab_def["tooltip"])
            btn.setCursor(Qt.PointingHandCursor)
            btn.setProperty("index", i)
            btn.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    color: rgba(255, 255, 255, 0.6);
                    border: none;
                    border-radius: 12px;
                    font-size: 22px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background: rgba(255, 255, 255, 0.15);
                    color: #ffffff;
                }
                QPushButton[active="true"] {
                    background: rgba(255, 255, 255, 0.2);
                    color: #FFD700;
                    border: 2px solid rgba(255, 215, 0, 0.3);
                }
            """)
            btn.clicked.connect(lambda checked=False, idx=i: self.set_current_tab(idx))
            tab_buttons_layout.addWidget(btn)
            self.tab_buttons_list.append(btn)
        
        tab_buttons_layout.addStretch()
        
        # Add tab buttons to sidebar
        sidebar_layout.addWidget(tab_buttons_widget)
        sidebar_layout.addStretch()
        
        # Right content area with smooth corners
        self.content_area = QWidget()
        self.content_area.setStyleSheet("""
            QWidget {
                background: white;
                border-radius: 0 24px 24px 0;
                border: none;
            }
        """)
        content_layout = QVBoxLayout(self.content_area)
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        # Stacked widget for tab content
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet("""
            QStackedWidget {
                background: transparent;
                border-radius: 0 24px 24px 0;
            }
        """)
        content_layout.addWidget(self.stacked_widget)
        
        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.content_area, 1)
        
        # Set first tab active
        if self.tab_buttons_list:
            self.set_current_tab(0)
    
    def add_tab(self, widget):
        """Add a tab to the widget"""
        self.stacked_widget.addWidget(widget)
    
    def set_current_tab(self, index):
        """Set the current active tab"""
        if 0 <= index < len(self.tab_buttons_list):
            self.current_index = index
            if self.stacked_widget:
                self.stacked_widget.setCurrentIndex(index)
            for i, btn in enumerate(self.tab_buttons_list):
                if i == index:
                    btn.setProperty("active", "true")
                    btn.setStyleSheet("""
                        QPushButton {
                            background: rgba(255, 255, 255, 0.2);
                            color: #FFD700;
                            border: 2px solid rgba(255, 215, 0, 0.3);
                            border-radius: 12px;
                            font-size: 22px;
                            font-weight: bold;
                        }
                        QPushButton:hover {
                            background: rgba(255, 255, 255, 0.25);
                        }
                    """)
                else:
                    btn.setProperty("active", "false")
                    btn.setStyleSheet("""
                        QPushButton {
                            background: transparent;
                            color: rgba(255, 255, 255, 0.6);
                            border: none;
                            border-radius: 12px;
                            font-size: 22px;
                            font-weight: bold;
                        }
                        QPushButton:hover {
                            background: rgba(255, 255, 255, 0.15);
                            color: #ffffff;
                        }
                    """)


class TeacherProfileManager(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Teacher Profile Manager | Nexus")
        self.setMinimumSize(600, 700)
        self.resize(700, 750)

        # Authentication check
        if not account_config.is_logged_in():
            QMessageBox.warning(self, "Authentication Error",
                               "Please login first before accessing this page.")
            self.setEnabled(False)
            return

        self.teacher_data = {}
        self.active_workers = []  # Track active workers for cleanup
        self._loading_profile = False
        self._loading_schedule = False
        self._saving_schedule = False
        
        # Schedule widget variables
        self.days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        self.hours = [f"{h}:00" for h in range(8, 22)]  # 8:00 to 21:00
        self.selected_slots = set()
        self.day_time_ranges = {day: None for day in self.days}
        self.schedule_blocks = {}
        self.day_buttons = {}
        
        self.setup_ui()
        self.load_teacher_profile()
        QTimer.singleShot(500, self.load_working_hours)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        path.addRoundedRect(self.rect(), 24, 24)
        painter.fillPath(path, QColor(255, 255, 255, 250))
        painter.setPen(Qt.NoPen)
        painter.drawPath(path)

    def cleanup_workers(self):
        """Clean up all running workers"""
        for worker in self.active_workers:
            try:
                worker.stop()
                worker.deleteLater()
            except:
                pass
        self.active_workers.clear()

    def closeEvent(self, event):
        """Handle window close event - clean up threads"""
        self.cleanup_workers()
        event.accept()

    def setup_ui(self):
        central_widget = QWidget()
        central_widget.setStyleSheet("background: transparent;")
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(12)

        # Make this the central widget
        self.setLayout(main_layout)

        # Toolbar
        toolbar_container = self.create_toolbar()
        main_layout.addWidget(toolbar_container)

        # Main content card with vertical tabs
        content_card = QFrame()
        content_card.setStyleSheet("""
            QFrame { 
                background: white; 
                border-radius: 20px; 
                border: none;
            }
        """)
        content_layout = QVBoxLayout(content_card)
        content_layout.setContentsMargins(0, 0, 0, 0)

        # Create vertical tab widget
        self.tab_widget = VerticalTabWidget()
        
        # Create tab pages
        self.basic_info_tab = self.create_basic_info_tab()
        self.skills_tab = self.create_skills_tab()
        self.specialties_tab = self.create_specialties_tab()
        self.pricing_tab = self.create_pricing_tab()
        self.schedule_tab = self.create_schedule_tab()

        # Add tabs to the vertical tab widget
        self.tab_widget.add_tab(self.basic_info_tab)
        self.tab_widget.add_tab(self.skills_tab)
        self.tab_widget.add_tab(self.specialties_tab)
        self.tab_widget.add_tab(self.pricing_tab)
        self.tab_widget.add_tab(self.schedule_tab)

        content_layout.addWidget(self.tab_widget)
        main_layout.addWidget(content_card, 1)

        # Status bar
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("""
            QLabel {
                background: rgba(248,250,252,0.95);
                border-radius: 40px;
                padding: 6px 16px;
                margin: 0 12px 8px 12px;
                color: #475569;
                font-weight: 500;
                font-size: 11px;
            }
        """)
        main_layout.addWidget(self.status_label)

    def show_status_message(self, message, timeout=2000):
        """Show status message in status label"""
        self.status_label.setText(message)
        if timeout > 0:
            QTimer.singleShot(timeout, lambda: self.status_label.setText("Ready"))

    def create_toolbar(self):
        toolbar_widget = QFrame()
        toolbar_widget.setObjectName("Toolbar")
        toolbar_widget.setStyleSheet("""
            QFrame#Toolbar { 
                background: white; 
                border-radius: 40px; 
                border: 1px solid rgba(0, 104, 148, 0.1);
            }
        """)
        toolbar_widget.setFixedHeight(56)

        layout = QHBoxLayout(toolbar_widget)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(12)

        logo_label = QLabel("🎓")
        logo_label.setStyleSheet("font-size: 20px; font-weight: 800; color: #0a2342;")

        title_label = QLabel("Teacher Portal")
        title_label.setStyleSheet("font-size: 14px; font-weight: 700; color: #0a2342;")

        quick_actions = QWidget()
        quick_layout = QHBoxLayout(quick_actions)
        quick_layout.setSpacing(6)

        self.quick_save_btn = QPushButton("Save")
        self.quick_save_btn.setCursor(Qt.PointingHandCursor)
        self.quick_save_btn.setToolTip("Save All")
        self.quick_save_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #006994, stop:1 #00A6D9);
                color: white;
                border: none;
                border-radius: 12px;
                font-weight: 600;
                font-size: 13px;
                padding: 8px 14px;
            }
            QPushButton:hover { 
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #0088B8, stop:1 #00B8E6);
            }
        """)
        self.quick_save_btn.clicked.connect(self.save_all_changes)

        self.quick_reset_btn = QPushButton("Reset")
        self.quick_reset_btn.setCursor(Qt.PointingHandCursor)
        self.quick_reset_btn.setToolTip("Reset")
        self.quick_reset_btn.setStyleSheet("""
            QPushButton {
                background: #FFD700;
                color: #006994;
                border: none;
                border-radius: 12px;
                font-weight: 600;
                font-size: 13px;
                padding: 8px 14px;
            }
            QPushButton:hover { background: #FFE44D; }
        """)
        self.quick_reset_btn.clicked.connect(self.reset_to_default)

        quick_layout.addWidget(self.quick_save_btn)
        quick_layout.addWidget(self.quick_reset_btn)

        layout.addWidget(logo_label)
        layout.addWidget(title_label)
        layout.addStretch()
        layout.addWidget(quick_actions)

        return toolbar_widget

    def create_basic_info_tab(self):
        tab = QWidget()
        tab.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        scroll_content = QWidget()
        scroll_content.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(16)

        profile_card = QGroupBox("Profile Information")
        profile_card.setStyleSheet("""
            QGroupBox {
                font-weight: 700;
                font-size: 14px;
                border: 1px solid #e2e8f0;
                border-radius: 16px;
                margin-top: 12px;
                padding-top: 16px;
                background: white;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 16px; padding: 0 8px; color: #1e293b; }
        """)

        profile_layout = QFormLayout(profile_card)
        profile_layout.setSpacing(12)
        profile_layout.setLabelAlignment(Qt.AlignRight)

        label_style = """
            QLabel {
                color: #006994;
                font-weight: 600;
                font-size: 12px;
            }
        """

        field_style = """
            QLineEdit, QTextEdit {
                padding: 8px 12px;
                border: 2px solid #e2e8f0;
                border-radius: 12px;
                font-size: 12px;
                color: #0f172a;
                background: white;
            }
            QLineEdit:focus, QTextEdit:focus { border-color: #0088B8; }
        """

        name_label = QLabel("Display Name:")
        name_label.setStyleSheet(label_style)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter your full name")
        self.name_input.setStyleSheet(field_style)
        profile_layout.addRow(name_label, self.name_input)

        hero_label = QLabel("Headline:")
        hero_label.setStyleSheet(label_style)
        self.hero_text_input = QLineEdit()
        self.hero_text_input.setPlaceholderText("e.g., Expert Mathematics & Physics Teacher")
        self.hero_text_input.setStyleSheet(field_style)
        profile_layout.addRow(hero_label, self.hero_text_input)

        desc_label = QLabel("Short Bio:")
        desc_label.setStyleSheet(label_style)
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Write a compelling short description...")
        self.description_input.setMaximumHeight(60)
        self.description_input.setStyleSheet(field_style)
        profile_layout.addRow(desc_label, self.description_input)

        long_desc_label = QLabel("About Me:")
        long_desc_label.setStyleSheet(label_style)
        self.long_description_input = QTextEdit()
        self.long_description_input.setPlaceholderText("Share your teaching philosophy, experience...")
        self.long_description_input.setMaximumHeight(80)
        self.long_description_input.setStyleSheet(field_style)
        profile_layout.addRow(long_desc_label, self.long_description_input)

        theme_label = QLabel("Theme Color:")
        theme_label.setStyleSheet(label_style)
        self.theme_color_input = QLineEdit()
        self.theme_color_input.setPlaceholderText("#4f46e5")
        self.theme_color_input.setStyleSheet(field_style)
        profile_layout.addRow(theme_label, self.theme_color_input)

        scroll_layout.addWidget(profile_card)
        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
        return tab

    def create_skills_tab(self):
        tab = QWidget()
        tab.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)

        title = QLabel("Technical Skills & Proficiency")
        title.setStyleSheet("font-size: 16px; font-weight: 800; color: #1e293b;")

        self.add_skill_btn = QPushButton("+")
        self.add_skill_btn.setFixedSize(44, 44)
        self.add_skill_btn.setCursor(Qt.PointingHandCursor)
        self.add_skill_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #006994, stop:1 #00A6D9);
                color: white;
                border: none;
                border-radius: 22px;
                font-weight: 600;
                font-size: 24px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #0088B8, stop:1 #00B8E6);
            }
        """)
        self.add_skill_btn.clicked.connect(self.add_skill)

        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(self.add_skill_btn)

        self.skills_container = QWidget()
        self.skills_container.setStyleSheet("background: transparent;")
        self.skills_layout = QVBoxLayout(self.skills_container)
        self.skills_layout.setContentsMargins(0, 0, 0, 0)
        self.skills_layout.setSpacing(6)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll.setWidget(self.skills_container)

        layout.addWidget(header)
        layout.addWidget(scroll)
        return tab

    def create_specialties_tab(self):
        tab = QWidget()
        tab.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)

        title = QLabel("Areas of Specialization")
        title.setStyleSheet("font-size: 16px; font-weight: 800; color: #1e293b;")

        self.add_specialty_btn = QPushButton("+")
        self.add_specialty_btn.setFixedSize(44, 44)
        self.add_specialty_btn.setCursor(Qt.PointingHandCursor)
        self.add_specialty_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #006994, stop:1 #00A6D9);
                color: white;
                border: none;
                border-radius: 22px;
                font-weight: 600;
                font-size: 24px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #0088B8, stop:1 #00B8E6);
            }
        """)
        self.add_specialty_btn.clicked.connect(self.add_specialty)

        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(self.add_specialty_btn)

        self.specialties_container = QWidget()
        self.specialties_container.setStyleSheet("background: transparent;")
        self.specialties_layout = QVBoxLayout(self.specialties_container)
        self.specialties_layout.setContentsMargins(0, 0, 0, 0)
        self.specialties_layout.setSpacing(6)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll.setWidget(self.specialties_container)

        layout.addWidget(header)
        layout.addWidget(scroll)
        return tab

    def create_pricing_tab(self):
        tab = QWidget()
        tab.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)

        pricing_card = QGroupBox("Pricing Settings")
        pricing_card.setStyleSheet("""
            QGroupBox {
                font-weight: 700;
                font-size: 14px;
                border: 1px solid #e2e8f0;
                border-radius: 16px;
                margin-top: 12px;
                padding-top: 16px;
                background: white;
            }
            QGroupBox::title { subcontrol-origin: margin; left: 16px; padding: 0 8px; color: #1e293b; }
        """)

        pricing_layout = QFormLayout(pricing_card)
        pricing_layout.setSpacing(12)

        label_style = """
            QLabel {
                color: #006994;
                font-weight: 600;
                font-size: 12px;
            }
        """

        field_style = """
            QDoubleSpinBox, QSpinBox, QComboBox {
                padding: 8px 12px;
                border: 2px solid #e2e8f0;
                border-radius: 12px;
                color: #0f172a;
                background: white;
                min-width: 140px;
                font-size: 12px;
            }
            QDoubleSpinBox:focus, QSpinBox:focus, QComboBox:focus { border-color: #0088B8; }
        """

        rate_label = QLabel("Hourly Rate:")
        rate_label.setStyleSheet(label_style)
        self.hourly_rate_input = QDoubleSpinBox()
        self.hourly_rate_input.setRange(0, 1000)
        self.hourly_rate_input.setPrefix("$ ")
        self.hourly_rate_input.setStyleSheet(field_style)
        pricing_layout.addRow(rate_label, self.hourly_rate_input)

        currency_label = QLabel("Currency:")
        currency_label.setStyleSheet(label_style)
        self.currency_input = QComboBox()
        self.currency_input.addItems(["$ USD", "€ EUR", "£ GBP", "¥ JPY"])
        self.currency_input.setStyleSheet(field_style)
        pricing_layout.addRow(currency_label, self.currency_input)

        exp_label = QLabel("Experience:")
        exp_label.setStyleSheet(label_style)
        self.experience_years_input = QSpinBox()
        self.experience_years_input.setRange(0, 50)
        self.experience_years_input.setSuffix(" years")
        self.experience_years_input.setStyleSheet(field_style)
        pricing_layout.addRow(exp_label, self.experience_years_input)

        layout.addWidget(pricing_card)
        layout.addStretch()
        return tab

    def create_schedule_tab(self):
        """Create the working hours schedule tab"""
        tab = QWidget()
        tab.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        header = QLabel("📅 Weekly Schedule")
        header.setStyleSheet("font-size: 16px; font-weight: 800; color: #1e293b;")
        layout.addWidget(header)

        desc = QLabel("Click day buttons to set working hours")
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #64748b; font-size: 11px; margin-bottom: 8px;")
        layout.addWidget(desc)

        self.schedule_widget = self.create_weekly_schedule_widget()
        layout.addWidget(self.schedule_widget)

        save_schedule_btn = QPushButton("💾 Save Hours")
        save_schedule_btn.setFixedHeight(40)
        save_schedule_btn.setCursor(Qt.PointingHandCursor)
        save_schedule_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #006994, stop:1 #00A6D9);
                color: white;
                border: none;
                border-radius: 20px;
                font-weight: 700;
                font-size: 12px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #0088B8, stop:1 #00B8E6);
            }
        """)
        save_schedule_btn.clicked.connect(self.save_working_hours)
        layout.addWidget(save_schedule_btn)

        layout.addStretch()
        return tab

    def create_weekly_schedule_widget(self):
        """Create a compact weekly schedule grid"""
        widget = QWidget()
        widget.setObjectName("scheduleWidget")
        layout = QVBoxLayout(widget)
        layout.setSpacing(6)

        grid = QGridLayoutWidget()
        grid.setSpacing(2)
        grid.addWidget(QLabel(""), 0, 0)

        for i, day in enumerate(self.days):
            day_btn = QPushButton(day[:3])
            day_btn.setFixedHeight(28)
            day_btn.setStyleSheet(self._get_day_btn_style(False))
            day_btn.clicked.connect(lambda checked=False, d=day, b=day_btn: self.on_day_btn_clicked_dialog(d, b))
            grid.addWidget(day_btn, i + 1, 0)
            self.day_buttons[day] = day_btn

        for j, hour in enumerate(self.hours):
            lbl = QLabel(hour)
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setStyleSheet("color: #212529; font-size: 9px;")
            grid.addWidget(lbl, 0, j + 1)

        self.schedule_blocks = {}
        for i, day in enumerate(self.days):
            for j, hour in enumerate(self.hours):
                btn = QPushButton()
                btn.setFixedSize(28, 24)
                btn.setCheckable(True)
                btn.setEnabled(False)
                btn.setStyleSheet("background-color: #e0e7ff; border-radius: 4px; border: 1px solid #bdbdbd;")
                btn.clicked.connect(lambda checked, d=day, h=hour, b=btn: self.on_schedule_block_clicked(d, h, b, checked))
                grid.addWidget(btn, i + 1, j + 1)
                self.schedule_blocks[(day, hour)] = btn

        layout.addLayout(grid)
        return widget

    def on_day_btn_clicked_dialog(self, day, btn):
        """Open dialog to select working hours (from/to) for the day"""
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Set working hours for {day}")
        dialog.setFixedSize(350, 200)
        dialog.setStyleSheet("""
            QDialog {
                background-color: white;
                border-radius: 12px;
            }
            QLabel {
                color: #212529;
                font-size: 14px;
                font-weight: 500;
            }
            QComboBox {
                background-color: #fff;
                border: 2px solid #0088B8;
                border-radius: 8px;
                font-size: 12px;
                color: #212529;
                padding: 6px 10px;
                min-width: 80px;
            }
            QComboBox:focus {
                border: 2px solid #006994;
            }
            QPushButton {
                background-color: #0088B8;
                color: white;
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
                padding: 6px 16px;
                min-width: 60px;
            }
            QPushButton:hover {
                background-color: #006994;
            }
            QPushButton#cancelBtn {
                background-color: white;
                color: #0088B8;
                border: 2px solid #0088B8;
            }
        """)
        
        vlayout = QVBoxLayout(dialog)
        label = QLabel(f"Select working hours for <b>{day}</b>:")
        label.setStyleSheet("color: #212529; font-size: 14px; font-weight: bold;")
        vlayout.addWidget(label)

        hlayout = QHBoxLayout()
        from_combo = QComboBox()
        from_combo.addItems(self.hours)
        to_combo = QComboBox()
        to_combo.addItems(self.hours)
        
        if self.day_time_ranges[day]:
            start_idx, end_idx = self.day_time_ranges[day]
            from_combo.setCurrentIndex(start_idx)
            to_combo.setCurrentIndex(end_idx)
        
        hlayout.addWidget(QLabel("From:"))
        hlayout.addWidget(from_combo)
        hlayout.addWidget(QLabel("To:"))
        hlayout.addWidget(to_combo)
        vlayout.addLayout(hlayout)

        btns = QHBoxLayout()
        ok_btn = QPushButton("OK")
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("cancelBtn")
        btns.addWidget(ok_btn)
        btns.addWidget(cancel_btn)
        vlayout.addLayout(btns)

        def accept():
            from_idx = from_combo.currentIndex()
            to_idx = to_combo.currentIndex()
            if from_idx > to_idx:
                from_idx, to_idx = to_idx, from_idx
            self.day_time_ranges[day] = (from_idx, to_idx)
            btn.setStyleSheet(self._get_day_btn_style(True))
            self._update_day_blocks(day)
            for idx in range(from_idx, to_idx + 1):
                hour = self.hours[idx]
                block_btn = self.schedule_blocks.get((day, hour))
                if block_btn:
                    block_btn.setEnabled(True)
                    block_btn.setChecked(True)
                    block_btn.setStyleSheet("background-color: #4cc9f0; border-radius: 4px; border: 2px solid #0088B8;")
                    self.selected_slots.add((day, hour))
            dialog.accept()

        def reject():
            dialog.reject()

        ok_btn.clicked.connect(accept)
        cancel_btn.clicked.connect(reject)

        dialog.exec()

    def _update_day_blocks(self, day):
        """Enable only blocks in the selected time range for the day"""
        time_range = self.day_time_ranges.get(day)
        for idx, hour in enumerate(self.hours):
            btn = self.schedule_blocks.get((day, hour))
            if btn:
                if time_range and time_range[0] <= idx <= time_range[1]:
                    btn.setEnabled(True)
                else:
                    btn.setEnabled(False)
                    btn.setChecked(False)
                    btn.setStyleSheet("background-color: #e0e7ff; border-radius: 4px; border: 1px solid #bdbdbd;")
                    self.selected_slots.discard((day, hour))

    def _get_day_btn_style(self, active):
        if active:
            return """
                QPushButton {
                    background-color: #4cc9f0;
                    color: white;
                    font-weight: bold;
                    border-radius: 6px;
                    border: 2px solid #0088B8;
                    font-size: 11px;
                }
            """
        else:
            return """
                QPushButton {
                    background-color: #e0e7ff;
                    color: #0088B8;
                    font-weight: normal;
                    border-radius: 6px;
                    border: 1px solid #bdbdbd;
                    font-size: 11px;
                }
            """

    def on_schedule_block_clicked(self, day, hour, btn, checked):
        """Handle click on schedule block"""
        key = (day, hour)
        if checked:
            btn.setStyleSheet("background-color: #4cc9f0; border-radius: 4px; border: 2px solid #0088B8;")
            self.selected_slots.add(key)
        else:
            btn.setStyleSheet("background-color: #e0e7ff; border-radius: 4px; border: 1px solid #bdbdbd;")
            self.selected_slots.discard(key)

    def refresh_schedule_display(self):
        """Force refresh the schedule display with current data"""
        for day, time_range in self.day_time_ranges.items():
            if time_range and time_range[0] is not None and time_range[1] is not None:
                start_idx, end_idx = time_range
                
                if day in self.day_buttons:
                    self.day_buttons[day].setStyleSheet(self._get_day_btn_style(True))
                
                for idx in range(start_idx, end_idx + 1):
                    hour = self.hours[idx]
                    btn = self.schedule_blocks.get((day, hour))
                    if btn:
                        btn.setEnabled(True)
                        btn.setChecked(True)
                        btn.setStyleSheet("background-color: #4cc9f0; border-radius: 4px; border: 2px solid #0088B8;")
                        self.selected_slots.add((day, hour))
            else:
                for hour in self.hours:
                    btn = self.schedule_blocks.get((day, hour))
                    if btn:
                        btn.setEnabled(False)
                        btn.setChecked(False)
                        btn.setStyleSheet("background-color: #e0e7ff; border-radius: 4px; border: 1px solid #bdbdbd;")
                        self.selected_slots.discard((day, hour))

    def update_schedule_summary(self):
        """Summary display removed from UI — keep method as no-op when summary is not present."""
        pass

    # ==================== API METHODS ====================

    def api_call(self, method, endpoint, data=None, success_callback=None, error_callback=None):
        """Generic API caller using account_config with proper cleanup"""
        def task():
            response = account_config.request(method, endpoint, data=data)
            return response

        worker = ApiWorker(task)
        
        def wrapped_success(resp):
            if worker in self.active_workers:
                self.active_workers.remove(worker)
            self.on_api_success(resp, success_callback)
            
        def wrapped_error(err):
            if worker in self.active_workers:
                self.active_workers.remove(worker)
            self._handle_api_error(err, method, endpoint, data, success_callback, error_callback)
        
        worker.finished.connect(wrapped_success)
        worker.error.connect(wrapped_error)
        
        self.active_workers.append(worker)
        worker.start()
        
        return worker

    def on_api_success(self, response, callback):
        """Handle API success"""
        try:
            data = response.json()
            if data.get("success"):
                if callback:
                    callback(data.get("data"))
                else:
                    self.show_status_message("Operation successful", 2000)
            else:
                error_msg = data.get("error", "Unknown error")
                self.log_exception(ValueError(f"API returned error: {error_msg}"))
                self.show_status_message(f"Error: {error_msg}", 3000)
                self.show_error_dialog("API Error", error_msg)
        except Exception as e:
            self.log_exception(e)
            self.show_status_message(f"Error parsing response: {e}", 3000)
            self.show_error_dialog("Response Error", "Failed to parse server response.", details=str(e))

    def _handle_api_error(self, error_msg, method, endpoint, data, success_callback, error_callback):
        """Centralized API error handler that logs and offers retry."""
        self.log_exception(Exception(f"API error when calling {method} {endpoint}: {error_msg}"))

        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Warning)
        msg.setWindowTitle("Network Error")
        msg.setText(f"Failed to {method} {endpoint}: {error_msg}")
        msg.setInformativeText("Would you like to retry the request?")
        retry_btn = msg.addButton("Retry", QMessageBox.AcceptRole)
        cancel_btn = msg.addButton("Cancel", QMessageBox.RejectRole)
        msg.setDefaultButton(retry_btn)
        msg.exec()

        if msg.clickedButton() == retry_btn:
            try:
                self.api_call(method, endpoint, data=data, success_callback=success_callback, error_callback=error_callback)
            except Exception as e:
                self.log_exception(e)
                self.show_error_dialog("Retry Failed", "Retry attempt failed.", details=str(e))
        else:
            if error_callback:
                try:
                    error_callback(error_msg)
                except Exception as e:
                    self.log_exception(e)

    def log_exception(self, exc):
        """Log exceptions with timestamp and traceback to a local file for diagnostics."""
        try:
            log_dir = os.path.dirname(__file__) or os.getcwd()
            log_path = os.path.join(log_dir, "teacher_profile_errors.log")
            with open(log_path, "a", encoding="utf-8") as f:
                f.write("---\n")
                f.write(datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC\n"))
                if isinstance(exc, Exception):
                    traceback.print_exc(file=f)
                else:
                    f.write(str(exc) + "\n")
        except Exception:
            pass

    def show_error_dialog(self, title, message, details=None):
        """Show a consistent error dialog with optional details."""
        try:
            dlg = QMessageBox(self)
            dlg.setIcon(QMessageBox.Critical)
            dlg.setWindowTitle(title)
            dlg.setText(message)
            if details:
                dlg.setDetailedText(str(details))
            dlg.exec()
        except Exception:
            self.show_status_message(f"{title}: {message}", 5000)

    def load_teacher_profile(self):
        """Load teacher profile from server - prevents multiple simultaneous loads"""
        if self._loading_profile:
            self.show_status_message("Already loading profile...", 2000)
            return
        
        self._loading_profile = True
        self.show_status_message("Loading profile from server...")
        self.api_call("GET", "/api/teacher/profile",
                     success_callback=self.on_profile_loaded,
                     error_callback=self.on_profile_load_error)

    def on_profile_loaded(self, data):
        """Handle profile loaded successfully"""
        self._loading_profile = False
        if data is None:
            self.show_status_message("No profile data available", 2000)
            self.teacher_data = {}
            return
        self.teacher_data = data
        self.populate_form()
        self.show_status_message("Profile loaded successfully", 2000)

    def on_profile_load_error(self, err):
        """Handle profile load error"""
        self._loading_profile = False
        self.show_status_message(f"Failed to load: {err}", 3000)

    def populate_form(self):
        if not self.teacher_data:
            return

        self.name_input.setText(self.teacher_data.get("name", ""))
        self.hero_text_input.setText(self.teacher_data.get("hero_text", ""))
        self.description_input.setText(self.teacher_data.get("description", ""))
        self.long_description_input.setText(self.teacher_data.get("long_description", ""))
        self.theme_color_input.setText(self.teacher_data.get("theme_color", "#4361ee"))

        self.hourly_rate_input.setValue(self.teacher_data.get("hourly_rate", 0))
        self.experience_years_input.setValue(self.teacher_data.get("experience_years", 0))

        currency = self.teacher_data.get("currency", "$")
        for i in range(self.currency_input.count()):
            if self.currency_input.itemText(i).startswith(currency):
                self.currency_input.setCurrentIndex(i)
                break

        if self.teacher_data.get("skills") is None:
            self.teacher_data["skills"] = {}
        if self.teacher_data.get("specialties") is None:
            self.teacher_data["specialties"] = []
        
        self.refresh_skills_list()
        self.refresh_specialties_list()

    def refresh_skills_list(self):
        while self.skills_layout.count():
            child = self.skills_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        skills = self.teacher_data.get("skills", {})
        if skills is None:
            skills = {}
        
        for skill_name, level in skills.items():
            item = EditableSkillItem(skill_name, level)
            item.edit_btn.clicked.connect(partial(self.edit_skill, skill_name, level))
            item.delete_btn.clicked.connect(partial(self.delete_skill_by_name, skill_name))
            self.skills_layout.addWidget(item)

        if not skills:
            empty = QLabel("✨ No skills added yet. Click '+ Add New Skill' to get started.")
            empty.setStyleSheet("color: #94a3b8; padding: 20px; text-align: center; font-size: 12px; background: white; border-radius: 12px;")
            empty.setAlignment(Qt.AlignCenter)
            self.skills_layout.addWidget(empty)

    def refresh_specialties_list(self):
        while self.specialties_layout.count():
            child = self.specialties_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        specialties = self.teacher_data.get("specialties", [])
        if specialties is None:
            specialties = []
        
        for specialty in specialties:
            item = EditableSpecialtyItem(specialty)
            item.delete_btn.clicked.connect(partial(self.delete_specialty_by_name, specialty))
            self.specialties_layout.addWidget(item)

        if not specialties:
            empty = QLabel("🎯 No specialties added. Click '+ Add New Specialty' to get started.")
            empty.setStyleSheet("color: #94a3b8; padding: 20px; text-align: center; font-size: 12px; background: white; border-radius: 12px;")
            empty.setAlignment(Qt.AlignCenter)
            self.specialties_layout.addWidget(empty)

    def add_skill(self):
        dialog = SkillDialog(self)
        if dialog.exec() == QDialog.Accepted:
            skill_data = dialog.get_skill_data()
            if skill_data["skill_name"]:
                self.api_call("POST", "/api/teacher/skill",
                             data={"skill_name": skill_data["skill_name"], "level": skill_data["level"]},
                             success_callback=lambda _: self.load_teacher_profile())

    def edit_skill(self, old_name, old_level):
        dialog = SkillDialog(self, old_name, old_level)
        if dialog.exec() == QDialog.Accepted:
            new_data = dialog.get_skill_data()
            if new_data["skill_name"] and new_data["skill_name"] != old_name:
                self.delete_skill_by_name(old_name, silent=True)
            if new_data["skill_name"]:
                self.api_call("POST", "/api/teacher/skill",
                             data={"skill_name": new_data["skill_name"], "level": new_data["level"]},
                             success_callback=lambda _: self.load_teacher_profile())

    def delete_skill_by_name(self, skill_name, silent=False):
        if not silent:
            reply = QMessageBox.question(self, "Confirm Delete", f"Remove '{skill_name}' from your skills?",
                                        QMessageBox.Yes | QMessageBox.No)
            if reply != QMessageBox.Yes:
                return
        self.api_call("DELETE", f"/api/teacher/skill/{skill_name}",
                     success_callback=lambda _: self.load_teacher_profile())

    def add_specialty(self):
        dialog = SpecialtyDialog(self)
        if dialog.exec() == QDialog.Accepted:
            specialty = dialog.get_specialty()
            if specialty:
                self.api_call("POST", "/api/teacher/specialty",
                             data={"specialty": specialty},
                             success_callback=lambda _: self.load_teacher_profile())

    def delete_specialty_by_name(self, specialty, silent=False):
        if not silent:
            reply = QMessageBox.question(self, "Confirm Delete", f"Remove '{specialty}' from your specialties?",
                                        QMessageBox.Yes | QMessageBox.No)
            if reply != QMessageBox.Yes:
                return
        self.api_call("DELETE", f"/api/teacher/specialty/{specialty}",
                     success_callback=lambda _: self.load_teacher_profile())

    def save_all_changes(self):
        update_data = {
            "name": self.name_input.text(),
            "hero_text": self.hero_text_input.text(),
            "description": self.description_input.toPlainText(),
            "long_description": self.long_description_input.toPlainText(),
            "theme_color": self.theme_color_input.text(),
            "hourly_rate": self.hourly_rate_input.value(),
            "currency": self.currency_input.currentText().split()[0],
            "experience_years": self.experience_years_input.value()
        }
        self.api_call("PUT", "/api/teacher/profile", data=update_data,
                     success_callback=lambda _: self.load_teacher_profile())
        self.show_status_message("Saving profile...", 1000)

    def reset_to_default(self):
        reply = QMessageBox.question(self, "Reset Profile",
                                    "This will reload your profile from the server. Unsaved changes will be lost. Continue?",
                                    QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.load_teacher_profile()

    # ==================== WORKING HOURS API METHODS ====================

    def load_working_hours(self):
        """Load current teacher schedule from server"""
        if self._loading_schedule:
            return
        
        self._loading_schedule = True
        self.show_status_message("Loading working hours...")
        self.api_call("GET", "/api/teacher/schedule",
                     success_callback=self.on_schedule_loaded,
                     error_callback=self.on_schedule_load_error)

    def on_schedule_loaded(self, data):
        """Populate schedule widget from loaded data"""
        self._loading_schedule = False
        
        if data is None:
            self.show_status_message("No schedule data available", 2000)
            return
        
        working_hours = data.get("working_hours", [])
        if working_hours is None:
            working_hours = []
        
        self.selected_slots.clear()
        self.day_time_ranges = {day: None for day in self.days}
        
        for (day, hour), btn in self.schedule_blocks.items():
            btn.setEnabled(False)
            btn.setChecked(False)
            btn.setStyleSheet("background-color: #e0e7ff; border-radius: 4px; border: 1px solid #bdbdbd;")
        
        for day, btn in self.day_buttons.items():
            btn.setStyleSheet(self._get_day_btn_style(False))
        
        for wh in working_hours:
            day = wh.get("day", "")
            start = wh.get("start_time", "")
            end = wh.get("end_time", "")
            
            if day and start in self.hours and end in self.hours:
                start_idx = self.hours.index(start)
                end_idx = self.hours.index(end)
                self.day_time_ranges[day] = (start_idx, end_idx)
        
        self.refresh_schedule_display()
        self.show_status_message(f"Working hours loaded ({len(working_hours)} days)", 2000)

    def on_schedule_load_error(self, err):
        self._loading_schedule = False
        self.show_status_message(f"Failed to load schedule: {err}", 3000)

    def save_working_hours(self):
        """Save selected schedule to server"""
        if self._saving_schedule:
            self.show_status_message("Already saving...", 2000)
            return
        
        working_hours = []
        for day, time_range in self.day_time_ranges.items():
            if time_range is not None and len(time_range) == 2:
                start_idx, end_idx = time_range
                if start_idx is not None and end_idx is not None:
                    working_hours.append({
                        "day": day,
                        "start_time": self.hours[start_idx],
                        "end_time": self.hours[end_idx]
                    })
        
        if not working_hours:
            reply = QMessageBox.question(self, "No Schedule", 
                                        "You haven't set any working hours. Do you want to clear your schedule?",
                                        QMessageBox.Yes | QMessageBox.No)
            if reply != QMessageBox.Yes:
                return
        
        self._saving_schedule = True
        data = {"working_hours": working_hours}
        self.show_status_message("Saving working hours...")
        self.api_call("PUT", "/api/teacher/schedule", data=data,
                     success_callback=self.on_schedule_saved,
                     error_callback=self.on_schedule_save_error)

    def on_schedule_saved(self, data):
        self._saving_schedule = False
        self.show_status_message("Working hours saved successfully!", 3000)
        QMessageBox.information(self, "Success", "Your working hours have been saved!")
        self.load_working_hours()

    def on_schedule_save_error(self, err):
        self._saving_schedule = False
        self.show_status_message(f"Failed to save: {err}", 3000)


# For standalone testing
def main():
    import sys
    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QFont
    
    app = QApplication(sys.argv)
    font = QFont("Segoe UI", 10)
    font.setHintingPreference(QFont.PreferNoHinting)
    app.setFont(font)

    from PySide6.QtWidgets import QMainWindow
    main_window = QMainWindow()
    main_window.setWindowTitle("Teacher Profile Manager")
    main_window.setMinimumSize(600, 700)
    main_window.resize(700, 750)
    
    teacher_widget = TeacherProfileManager()
    main_window.setCentralWidget(teacher_widget)
    
    main_window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()