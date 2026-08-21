#!/usr/bin/env python3
"""
Video Uploader GUI for Go Video Server
---------------------------------------
A PySide6 graphical interface for uploading videos with metadata,
thumbnails, quizzes, polls, and images.
"""

import os
import sys
import json
import mimetypes
from pathlib import Path
from typing import Dict, List, Optional, Callable
from datetime import datetime

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFileDialog, QMessageBox,
    QProgressBar, QTextEdit, QCheckBox, QComboBox,
    QSpinBox, QGroupBox, QFormLayout, QListWidget, QListWidgetItem,
    QScrollArea, QFrame, QPlainTextEdit,
    QDialog, QDialogButtonBox, QStatusBar
)
from PySide6.QtCore import Qt, QThread, Signal, QSize, QTimer, QPropertyAnimation, QEasingCurve, QRect
from PySide6.QtGui import QPixmap, QIcon, QFont, QPalette, QColor, QPainter, QPainterPath

import requests
from requests_toolbelt.multipart.encoder import MultipartEncoder, MultipartEncoderMonitor

# Add parent directory to path to import token_manager
from .token_manager import get_username, get_token, is_authenticated

# ==================== Configuration ====================
DEFAULT_SERVER_URL = "https://localhost:5001"
SUPPORTED_VIDEO_FORMATS = [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv"]
SUPPORTED_IMAGE_FORMATS = [".jpg", ".jpeg", ".png", ".gif", ".webp"]
MAX_PREVIEW_SIZE = 200  # pixels for thumbnail preview

# Get user info from token_manager
USERNAME = get_username()
TOKEN = get_token()

if not TOKEN or not USERNAME:
    print("❌ ERROR: No valid token or username found in token_manager!")
    print("Please log in first before launching the video uploader.")
else:
    print(f" Video uploader loaded with User: {USERNAME}, Token: {TOKEN[:20]}...")


# ==================== Rounded Widget with Smooth Corners ====================
class RoundedWidget(QWidget):
    """Widget with smooth rounded corners and custom styling."""
    
    def __init__(self, parent=None, radius=12, color="#FFFFFF"):
        super().__init__(parent)
        self.radius = radius
        self.color = color
        self.setAttribute(Qt.WA_StyledBackground, True)
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        path = QPainterPath()
        rect = QRect(0, 0, self.width(), self.height())
        path.addRoundedRect(rect, self.radius, self.radius)
        
        painter.setPen(Qt.NoPen)
        painter.fillPath(path, QColor(self.color))
        super().paintEvent(event)


# ==================== Modern File List Widget ====================
class ModernFileListWidget(QWidget):
    """Widget for managing a list of files with add/remove buttons - Modern style."""
    
    files_changed = Signal()
    
    def __init__(self, file_type: str, supported_formats: List[str], parent=None):
        super().__init__(parent)
        self.file_type = file_type
        self.supported_formats = supported_formats
        self.file_paths: List[str] = []
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        # Header with count
        header_layout = QHBoxLayout()
        self.title_label = QLabel(f"{file_type}s")
        self.title_label.setStyleSheet("""
            QLabel {
                color: #4299E1;
                font-size: 14px;
                font-weight: 600;
            }
        """)
        
        self.count_label = QLabel("0")
        self.count_label.setStyleSheet("""
            QLabel {
                color: #48BB78;
                font-size: 14px;
                font-weight: 600;
                background: #F0FFF4;
                padding: 2px 8px;
                border-radius: 12px;
            }
        """)
        
        header_layout.addWidget(self.title_label)
        header_layout.addWidget(self.count_label)
        header_layout.addStretch()
        layout.addLayout(header_layout)
        
        # List widget with modern styling
        self.list_widget = QListWidget()
        self.list_widget.setMaximumHeight(100)
        self.list_widget.setStyleSheet("""
            QListWidget {
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                padding: 8px;
                background: white;
                font-size: 13px;
                color: #2D3748;
            }
            QListWidget::item {
                padding: 6px;
                border-bottom: 1px solid #EDF2F7;
                border-radius: 4px;
                color: #4A5568;
            }
            QListWidget::item:selected {
                background: #EBF8FF;
                color: #2C5282;
            }
            QListWidget::item:hover {
                background: #F7FAFC;
                color: #2D3748;
            }
        """)
        layout.addWidget(self.list_widget)
        
        # Buttons layout
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)
        
        self.add_btn = QPushButton(f"Add {file_type}")
        self.add_btn.setFixedHeight(36)
        self.add_btn.setStyleSheet("""
            QPushButton {
                background: #4299E1;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #3182CE;
            }
            QPushButton:pressed {
                background: #2C5282;
            }
        """)
        self.add_btn.clicked.connect(self.add_files)
        btn_layout.addWidget(self.add_btn)
        
        self.remove_btn = QPushButton("Remove")
        self.remove_btn.setFixedHeight(36)
        self.remove_btn.setStyleSheet("""
            QPushButton {
                background: #F56565;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #E53E3E;
            }
            QPushButton:pressed {
                background: #C53030;
            }
            QPushButton:disabled {
                background: #CBD5E0;
            }
        """)
        self.remove_btn.clicked.connect(self.remove_selected)
        btn_layout.addWidget(self.remove_btn)
        
        self.clear_btn = QPushButton("Clear All")
        self.clear_btn.setFixedHeight(36)
        self.clear_btn.setStyleSheet("""
            QPushButton {
                background: #A0AEC0;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #718096;
            }
            QPushButton:pressed {
                background: #4A5568;
            }
        """)
        self.clear_btn.clicked.connect(self.clear_all)
        btn_layout.addWidget(self.clear_btn)
        
        layout.addLayout(btn_layout)
    
    def add_files(self):
        """Open file dialog to add files."""
        file_filter = f"Supported Files (*{' *'.join(self.supported_formats)})"
        paths, _ = QFileDialog.getOpenFileNames(
            self, f"Select {self.file_type} Files", "", file_filter
        )
        
        added = 0
        for path in paths:
            if path not in self.file_paths:
                self.file_paths.append(path)
                item = QListWidgetItem(os.path.basename(path))
                item.setToolTip(path)
                self.list_widget.addItem(item)
                added += 1
        
        if added > 0:
            self.count_label.setText(str(len(self.file_paths)))
            self.files_changed.emit()
    
    def remove_selected(self):
        """Remove selected files from the list."""
        current = self.list_widget.currentRow()
        if current >= 0:
            self.list_widget.takeItem(current)
            self.file_paths.pop(current)
            self.count_label.setText(str(len(self.file_paths)))
            self.files_changed.emit()
    
    def clear_all(self):
        """Clear all files from the list."""
        self.list_widget.clear()
        self.file_paths.clear()
        self.count_label.setText("0")
        self.files_changed.emit()
    
    def get_files(self) -> List[str]:
        """Return the list of file paths."""
        return self.file_paths.copy()


# ==================== Modern Collapsible Section ====================
class CollapsibleSection(QWidget):
    """Collapsible section for quizzes and polls to save space."""
    
    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        self.is_collapsed = False
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header button
        self.header_btn = QPushButton(f"▼ {title}")
        self.header_btn.setFixedHeight(48)
        self.header_btn.setStyleSheet("""
            QPushButton {
                background: #F7FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                color: #4299E1;
                font-size: 15px;
                font-weight: 600;
                text-align: left;
                padding: 0 15px;
            }
            QPushButton:hover {
                background: #EDF2F7;
                border-color: #CBD5E0;
            }
        """)
        self.header_btn.clicked.connect(self.toggle_collapse)
        layout.addWidget(self.header_btn)
        
        # Content widget
        self.content = QWidget()
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(0, 10, 0, 0)
        self.content_layout.setSpacing(10)
        layout.addWidget(self.content)
        
        # Animation
        self.animation = QPropertyAnimation(self.content, b"maximumHeight")
        self.animation.setDuration(300)
        self.animation.setEasingCurve(QEasingCurve.OutCubic)
    
    def set_content(self, widget: QWidget):
        """Set the content widget."""
        self.content_layout.addWidget(widget)
        
        # Store original height
        widget.show()
        QTimer.singleShot(10, self.store_initial_height)
    
    def store_initial_height(self):
        """Store the initial height for animation."""
        self.content_height = self.content.sizeHint().height()
        self.content.setMaximumHeight(self.content_height)
    
    def toggle_collapse(self):
        """Toggle collapse/expand state."""
        self.is_collapsed = not self.is_collapsed
        
        if self.is_collapsed:
            self.header_btn.setText(f"▶ {self.header_btn.text()[1:]}")
            self.animation.setStartValue(self.content_height)
            self.animation.setEndValue(0)
        else:
            self.header_btn.setText(f"▼ {self.header_btn.text()[1:]}")
            self.animation.setStartValue(0)
            self.animation.setEndValue(self.content_height)
        
        self.animation.start()


# ==================== Upload Thread ====================
class UploadThread(QThread):
    """Handles the upload process in a separate thread."""
    
    progress = Signal(int, int)  # bytes_sent, total_bytes
    finished = Signal(dict)
    error = Signal(str)
    
    def __init__(self, url: str, data: Dict, files: Dict, headers: Dict):
        super().__init__()
        self.url = url
        self.data = data
        self.files = files
        self.headers = headers
        self._is_cancelled = False
    
    def cancel(self):
        self._is_cancelled = True
    
    def log(self, message: str):
        """Print log message to terminal."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {message}")
    
    def run(self):
        try:
            self.log("Preparing upload...")
            
            # Build multipart encoder
            fields = []
            for key, value in self.data.items():
                fields.append((key, str(value)))
            
            for field_name, file_info in self.files.items():
                if isinstance(file_info, list):
                    for fi in file_info:
                        fields.append((field_name, fi))
                else:
                    fields.append((field_name, file_info))
            
            encoder = MultipartEncoder(fields=fields)
            
            def progress_callback(monitor):
                if self._is_cancelled:
                    raise Exception("Upload cancelled by user")
                self.progress.emit(monitor.bytes_read, monitor.len)
            
            monitor = MultipartEncoderMonitor(encoder, progress_callback)
            
            headers = self.headers.copy()
            headers['Content-Type'] = monitor.content_type
            
            self.log(f"Uploading to {self.url}...")
            
            response = requests.post(
                self.url,
                data=monitor,
                headers=headers,
                timeout=300  # 5 minutes timeout
            )
            
            if response.status_code == 200:
                self.finished.emit(response.json())
                self.log("Upload completed successfully!")
            else:
                self.error.emit(f"Server error {response.status_code}: {response.text}")
                self.log(f"Upload failed: Server error {response.status_code}")
                
        except requests.exceptions.Timeout:
            self.error.emit("Upload timed out after 5 minutes")
            self.log("Upload timed out")
        except requests.exceptions.ConnectionError:
            self.error.emit("Connection error - server may be down")
            self.log("Connection error")
        except Exception as e:
            self.error.emit(str(e))
            self.log(f"Upload error: {str(e)}")


# ==================== Additional Files Popup Window ====================
class AdditionalFilesPopup(QDialog):
    """Popup window for managing additional files (quizzes, polls, images)."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Manage Additional Files")
        self.setMinimumSize(600, 500)
        self.setModal(True)
        
        # Set style
        self.setStyleSheet("""
            QDialog {
                background-color: white;
                border-radius: 12px;
            }
            QLabel {
                color: #2D3748;
                font-size: 14px;
            }
            QGroupBox {
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
                font-weight: 600;
                color: #2D3748;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #4299E1;
            }
        """)
        
        # Create main layout
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(24, 24, 24, 24)
        
        # Title
        title = QLabel("📁 Additional Files")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #4299E1; margin-bottom: 10px;")
        layout.addWidget(title)
        
        # Description
        desc = QLabel("Add quizzes, polls, and images to accompany your video.")
        desc.setStyleSheet("color: #718096; margin-bottom: 10px;")
        layout.addWidget(desc)
        
        # ===== Quizzes Section =====
        quizzes_group = QGroupBox("Quizzes (JSON files)")
        quizzes_layout = QVBoxLayout(quizzes_group)
        
        quiz_desc = QLabel("Select quiz JSON files")
        quiz_desc.setStyleSheet("color: #718096; font-size: 12px; margin-bottom: 5px;")
        quizzes_layout.addWidget(quiz_desc)
        
        self.quiz_list = ModernFileListWidget("Quiz", [".json"])
        quizzes_layout.addWidget(self.quiz_list)
        
        layout.addWidget(quizzes_group)
        
        # ===== Polls Section =====
        polls_group = QGroupBox("Polls (JSON files)")
        polls_layout = QVBoxLayout(polls_group)
        
        poll_desc = QLabel("Select poll JSON files")
        poll_desc.setStyleSheet("color: #718096; font-size: 12px; margin-bottom: 5px;")
        polls_layout.addWidget(poll_desc)
        
        self.poll_list = ModernFileListWidget("Poll", [".json"])
        polls_layout.addWidget(self.poll_list)
        
        layout.addWidget(polls_group)
        
        # ===== Images Section =====
        images_group = QGroupBox("Images")
        images_layout = QVBoxLayout(images_group)
        
        image_desc = QLabel("Select image files (JPG, PNG, GIF, etc.)")
        image_desc.setStyleSheet("color: #718096; font-size: 12px; margin-bottom: 5px;")
        images_layout.addWidget(image_desc)
        
        self.image_list = ModernFileListWidget("Image", SUPPORTED_IMAGE_FORMATS)
        images_layout.addWidget(self.image_list)
        
        layout.addWidget(images_group)
        
        # ===== Buttons =====
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setFixedHeight(40)
        self.cancel_btn.setFixedWidth(120)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background: #A0AEC0;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #718096;
            }
            QPushButton:pressed {
                background: #4A5568;
            }
        """)
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_btn)
        
        self.save_btn = QPushButton("Save Files")
        self.save_btn.setFixedHeight(40)
        self.save_btn.setFixedWidth(120)
        self.save_btn.setStyleSheet("""
            QPushButton {
                background: #48BB78;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #38A169;
            }
            QPushButton:pressed {
                background: #2F855A;
            }
        """)
        self.save_btn.clicked.connect(self.accept)
        button_layout.addWidget(self.save_btn)
        
        layout.addLayout(button_layout)
    
    def get_files(self):
        """Return the selected files."""
        return {
            "quizzes": self.quiz_list.get_files(),
            "polls": self.poll_list.get_files(),
            "images": self.image_list.get_files()
        }
    
    def set_files(self, quizzes=None, polls=None, images=None):
        """Set existing files."""
        if quizzes:
            for quiz in quizzes:
                self.quiz_list.file_paths.append(quiz)
                item = QListWidgetItem(os.path.basename(quiz))
                item.setToolTip(quiz)
                self.quiz_list.list_widget.addItem(item)
            self.quiz_list.count_label.setText(str(len(self.quiz_list.file_paths)))
        
        if polls:
            for poll in polls:
                self.poll_list.file_paths.append(poll)
                item = QListWidgetItem(os.path.basename(poll))
                item.setToolTip(poll)
                self.poll_list.list_widget.addItem(item)
            self.poll_list.count_label.setText(str(len(self.poll_list.file_paths)))
        
        if images:
            for image in images:
                self.image_list.file_paths.append(image)
                item = QListWidgetItem(os.path.basename(image))
                item.setToolTip(image)
                self.image_list.list_widget.addItem(item)
            self.image_list.count_label.setText(str(len(self.image_list.file_paths)))


# ==================== Modern Video Uploader Widget ====================
class ModernVideoUploaderWidget(QWidget):
    """Widget version of the video uploader for embedding in other widgets."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(800, 700)
        
        # Initialize file lists
        self.quiz_files = []
        self.poll_files = []
        self.image_files = []
        
        # Create main layout
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(24, 24, 24, 24)
        
        # ===== Video Selection =====
        video_group = QGroupBox("Video File")
        video_group.setStyleSheet("""
            QGroupBox {
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                margin-top: 16px;
                padding: 20px;
                background: white;
                font-weight: 600;
                color: #2D3748;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 16px;
                padding: 0 8px;
                color: #4299E1;
                font-size: 15px;
                background: white;
            }
        """)
        video_layout = QHBoxLayout(video_group)
        video_layout.setSpacing(12)
        
        self.video_path_edit = QLineEdit()
        self.video_path_edit.setReadOnly(True)
        self.video_path_edit.setPlaceholderText("Select video file...")
        self.video_path_edit.setStyleSheet("""
            QLineEdit {
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                padding: 12px;
                font-size: 14px;
                background: #F7FAFC;
                color: #2D3748;
            }
            QLineEdit:focus {
                border-color: #4299E1;
            }
            QLineEdit::placeholder {
                color: #A0AEC0;
                font-style: italic;
            }
        """)
        video_layout.addWidget(self.video_path_edit)
        
        self.video_browse_btn = QPushButton("Browse")
        self.video_browse_btn.setFixedHeight(44)
        self.video_browse_btn.setFixedWidth(120)
        self.video_browse_btn.setStyleSheet("""
            QPushButton {
                background: #4299E1;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #3182CE;
            }
            QPushButton:pressed {
                background: #2C5282;
            }
        """)
        self.video_browse_btn.clicked.connect(self.select_video)
        video_layout.addWidget(self.video_browse_btn)
        
        main_layout.addWidget(video_group)
        
        # ===== Video Metadata =====
        metadata_group = QGroupBox("Video Information")
        metadata_group.setStyleSheet("""
            QGroupBox {
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                margin-top: 16px;
                padding: 20px;
                background: white;
                font-weight: 600;
                color: #2D3748;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 16px;
                padding: 0 8px;
                color: #4299E1;
                font-size: 15px;
                background: white;
            }
        """)
        metadata_layout = QFormLayout(metadata_group)
        metadata_layout.setLabelAlignment(Qt.AlignRight)
        metadata_layout.setFieldGrowthPolicy(QFormLayout.ExpandingFieldsGrow)
        metadata_layout.setSpacing(15)
        
        # Style for form labels
        label_style = "color: #4A5568; font-weight: 500;"
        
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Enter video title")
        self.title_edit.setStyleSheet("""
            QLineEdit {
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                padding: 12px;
                font-size: 14px;
                background: white;
                color: #2D3748;
            }
            QLineEdit:focus {
                border-color: #4299E1;
            }
            QLineEdit::placeholder {
                color: #A0AEC0;
                font-style: italic;
            }
        """)
        title_label = QLabel("Title:")
        title_label.setStyleSheet(label_style)
        metadata_layout.addRow(title_label, self.title_edit)
        
        self.description_edit = QPlainTextEdit()
        self.description_edit.setMaximumHeight(100)
        self.description_edit.setPlaceholderText("Enter video description...")
        self.description_edit.setStyleSheet("""
            QPlainTextEdit {
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                padding: 12px;
                font-size: 14px;
                background: white;
                color: #2D3748;
            }
            QPlainTextEdit:focus {
                border-color: #4299E1;
            }
            QPlainTextEdit::placeholder {
                color: #A0AEC0;
                font-style: italic;
            }
        """)
        desc_label = QLabel("Description:")
        desc_label.setStyleSheet(label_style)
        metadata_layout.addRow(desc_label, self.description_edit)
        
        self.tags_edit = QLineEdit()
        self.tags_edit.setPlaceholderText("Comma-separated tags (e.g., education, tutorial)")
        self.tags_edit.setStyleSheet("""
            QLineEdit {
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                padding: 12px;
                font-size: 14px;
                background: white;
                color: #2D3748;
            }
            QLineEdit:focus {
                border-color: #4299E1;
            }
            QLineEdit::placeholder {
                color: #A0AEC0;
                font-style: italic;
            }
        """)
        tags_label = QLabel("Tags:")
        tags_label.setStyleSheet(label_style)
        metadata_layout.addRow(tags_label, self.tags_edit)
        
        main_layout.addWidget(metadata_group)
        
        # ===== Additional Settings =====
        settings_group = QGroupBox("Additional Settings")
        settings_group.setStyleSheet("""
            QGroupBox {
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                margin-top: 16px;
                padding: 20px;
                background: white;
                font-weight: 600;
                color: #2D3748;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 16px;
                padding: 0 8px;
                color: #4299E1;
                font-size: 15px;
                background: white;
            }
        """)
        settings_layout = QFormLayout(settings_group)
        settings_layout.setLabelAlignment(Qt.AlignRight)
        settings_layout.setFieldGrowthPolicy(QFormLayout.ExpandingFieldsGrow)
        settings_layout.setSpacing(15)
        
        self.category_combo = QComboBox()
        self.category_combo.addItems(["", "Education", "Entertainment", "Technology", 
                                     "Music", "Gaming", "Sports", "News", "Other"])
        self.category_combo.setStyleSheet("""
            QComboBox {
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
                background: white;
                color: #2D3748;
                min-width: 150px;
            }
            QComboBox::drop-down {
                border: none;
                padding-right: 10px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #718096;
                margin-right: 5px;
            }
            QComboBox:hover {
                border-color: #4299E1;
            }
            QComboBox QAbstractItemView {
                color: #2D3748;
                background: white;
                selection-background-color: #EBF8FF;
                selection-color: #2C5282;
            }
        """)
        category_label = QLabel("Category:")
        category_label.setStyleSheet(label_style)
        settings_layout.addRow(category_label, self.category_combo)
        
        self.privacy_combo = QComboBox()
        self.privacy_combo.addItems(["public", "unlisted", "private"])
        self.privacy_combo.setStyleSheet("""
            QComboBox {
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
                background: white;
                color: #2D3748;
                min-width: 150px;
            }
            QComboBox::drop-down {
                border: none;
                padding-right: 10px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #718096;
                margin-right: 5px;
            }
            QComboBox:hover {
                border-color: #4299E1;
            }
            QComboBox QAbstractItemView {
                color: #2D3748;
                background: white;
                selection-background-color: #EBF8FF;
                selection-color: #2C5282;
            }
        """)
        privacy_label = QLabel("Privacy:")
        privacy_label.setStyleSheet(label_style)
        settings_layout.addRow(privacy_label, self.privacy_combo)
        
        self.language_combo = QComboBox()
        self.language_combo.addItems(["en", "es", "fr", "de", "zh", "ja", "ar", "ru", "other"])
        self.language_combo.setStyleSheet("""
            QComboBox {
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
                background: white;
                color: #2D3748;
                min-width: 150px;
            }
            QComboBox::drop-down {
                border: none;
                padding-right: 10px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #718096;
                margin-right: 5px;
            }
            QComboBox:hover {
                border-color: #4299E1;
            }
            QComboBox QAbstractItemView {
                color: #2D3748;
                background: white;
                selection-background-color: #EBF8FF;
                selection-color: #2C5282;
            }
        """)
        language_label = QLabel("Language:")
        language_label.setStyleSheet(label_style)
        settings_layout.addRow(language_label, self.language_combo)
        
        self.age_restrict_check = QCheckBox("Age Restrict (18+)")
        self.age_restrict_check.setStyleSheet("""
            QCheckBox {
                font-size: 14px;
                color: #4A5568;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #CBD5E0;
                border-radius: 4px;
            }
            QCheckBox::indicator:checked {
                background-color: #4299E1;
                border-color: #4299E1;
            }
            QCheckBox::indicator:hover {
                border-color: #4299E1;
            }
        """)
        settings_layout.addRow("", self.age_restrict_check)
        
        self.allow_comments_check = QCheckBox("Allow Comments")
        self.allow_comments_check.setChecked(True)
        self.allow_comments_check.setStyleSheet("""
            QCheckBox {
                font-size: 14px;
                color: #4A5568;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #CBD5E0;
                border-radius: 4px;
            }
            QCheckBox::indicator:checked {
                background-color: #4299E1;
                border-color: #4299E1;
            }
            QCheckBox::indicator:hover {
                border-color: #4299E1;
            }
        """)
        settings_layout.addRow("", self.allow_comments_check)
        
        main_layout.addWidget(settings_group)
        
        # ===== Thumbnail =====
        thumb_group = QGroupBox("Thumbnail (Optional)")
        thumb_group.setStyleSheet("""
            QGroupBox {
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                margin-top: 16px;
                padding: 20px;
                background: white;
                font-weight: 600;
                color: #2D3748;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 16px;
                padding: 0 8px;
                color: #4299E1;
                font-size: 15px;
                background: white;
            }
        """)
        thumb_layout = QHBoxLayout(thumb_group)
        thumb_layout.setSpacing(12)
        
        self.thumb_path_edit = QLineEdit()
        self.thumb_path_edit.setReadOnly(True)
        self.thumb_path_edit.setPlaceholderText("Select custom thumbnail...")
        self.thumb_path_edit.setStyleSheet("""
            QLineEdit {
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                padding: 12px;
                font-size: 14px;
                background: #F7FAFC;
                color: #2D3748;
            }
            QLineEdit:focus {
                border-color: #4299E1;
            }
            QLineEdit::placeholder {
                color: #A0AEC0;
                font-style: italic;
            }
        """)
        thumb_layout.addWidget(self.thumb_path_edit)
        
        self.thumb_browse_btn = QPushButton("Browse")
        self.thumb_browse_btn.setFixedHeight(44)
        self.thumb_browse_btn.setFixedWidth(120)
        self.thumb_browse_btn.setStyleSheet("""
            QPushButton {
                background: #4299E1;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #3182CE;
            }
            QPushButton:pressed {
                background: #2C5282;
            }
        """)
        self.thumb_browse_btn.clicked.connect(self.select_thumbnail)
        thumb_layout.addWidget(self.thumb_browse_btn)
        
        self.thumb_clear_btn = QPushButton("Clear")
        self.thumb_clear_btn.setFixedHeight(44)
        self.thumb_clear_btn.setFixedWidth(100)
        self.thumb_clear_btn.setStyleSheet("""
            QPushButton {
                background: #A0AEC0;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #718096;
            }
            QPushButton:pressed {
                background: #4A5568;
            }
        """)
        self.thumb_clear_btn.clicked.connect(self.clear_thumbnail)
        thumb_layout.addWidget(self.thumb_clear_btn)
        
        main_layout.addWidget(thumb_group)
        
        # ===== Additional Files Section (Simplified) =====
        files_group = QGroupBox("Additional Files")
        files_group.setStyleSheet("""
            QGroupBox {
                border: 1px solid #E2E8F0;
                border-radius: 12px;
                margin-top: 16px;
                padding: 20px;
                background: white;
                font-weight: 600;
                color: #2D3748;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 16px;
                padding: 0 8px;
                color: #4299E1;
                font-size: 15px;
                background: white;
            }
        """)
        files_layout = QVBoxLayout(files_group)
        
        # Info label
        files_info = QLabel("Add quizzes, polls, and images to accompany your video.")
        files_info.setWordWrap(True)
        files_info.setStyleSheet("color: #718096; margin-bottom: 10px;")
        files_layout.addWidget(files_info)
        
        # Files summary
        self.files_summary = QLabel("No additional files selected")
        self.files_summary.setStyleSheet("""
            QLabel {
                color: #4A5568;
                background: #F7FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                padding: 12px;
                margin: 10px 0;
            }
        """)
        files_layout.addWidget(self.files_summary)
        
        # Manage files button
        self.manage_files_btn = QPushButton("📁 Manage Additional Files")
        self.manage_files_btn.setFixedHeight(50)
        self.manage_files_btn.setStyleSheet("""
            QPushButton {
                background: #805AD5;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 15px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #6B46C1;
            }
            QPushButton:pressed {
                background: #553C9A;
            }
        """)
        self.manage_files_btn.clicked.connect(self.manage_additional_files)
        files_layout.addWidget(self.manage_files_btn)
        
        main_layout.addWidget(files_group)
        
        # ===== Action Buttons =====
        button_layout = QHBoxLayout()
        button_layout.setSpacing(16)
        button_layout.addStretch()
        
        self.upload_btn = QPushButton("Upload Video")
        self.upload_btn.setFixedHeight(50)
        self.upload_btn.setMinimumWidth(200)
        self.upload_btn.setStyleSheet("""
            QPushButton {
                background: #48BB78;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 16px;
                font-weight: 700;
            }
            QPushButton:hover {
                background: #38A169;
            }
            QPushButton:pressed {
                background: #2F855A;
            }
            QPushButton:disabled {
                background: #CBD5E0;
            }
        """)
        self.upload_btn.clicked.connect(self.upload)
        button_layout.addWidget(self.upload_btn)
        
        button_layout.addStretch()
        main_layout.addLayout(button_layout)
        
        # Progress bar with modern styling
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setFixedHeight(20)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #E2E8F0;
                border-radius: 10px;
                text-align: center;
                color: white;
                font-size: 12px;
                font-weight: 600;
                background: #F7FAFC;
            }
            QProgressBar::chunk {
                background: #4299E1;
                border-radius: 10px;
            }
        """)
        main_layout.addWidget(self.progress_bar)
        
        # Status label
        self.status_label = QLabel("Ready to upload")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #48BB78;
                font-size: 13px;
                padding: 8px;
                background: #F0FFF4;
                border: 1px solid #C6F6D5;
                border-radius: 8px;
            }
        """)
        main_layout.addWidget(self.status_label)
        
        # Upload thread placeholder
        self.upload_thread: Optional[UploadThread] = None
        
        # File variables
        self.video_file = None
        self.thumbnail_file = None
    
    # ==================== File Selection Methods ====================
    def select_video(self):
        """Open file dialog to select a video file."""
        file_filter = f"Video Files (*{' *'.join(SUPPORTED_VIDEO_FORMATS)})"
        path, _ = QFileDialog.getOpenFileName(self, "Select Video File", "", file_filter)
        if path:
            self.video_file = path
            self.video_path_edit.setText(path)
            self.status_label.setText(f" Selected video: {os.path.basename(path)}")
            self.status_label.setStyleSheet("""
                QLabel {
                    color: #48BB78;
                    font-size: 13px;
                    padding: 8px;
                    background: #F0FFF4;
                    border: 1px solid #C6F6D5;
                    border-radius: 8px;
                }
            """)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Selected video: {os.path.basename(path)}")
    
    def select_thumbnail(self):
        """Open file dialog to select a thumbnail image."""
        file_filter = f"Image Files (*{' *'.join(SUPPORTED_IMAGE_FORMATS)})"
        path, _ = QFileDialog.getOpenFileName(self, "Select Thumbnail Image", "", file_filter)
        if path:
            self.thumbnail_file = path
            self.thumb_path_edit.setText(path)
            self.status_label.setText(f" Selected thumbnail: {os.path.basename(path)}")
            self.status_label.setStyleSheet("""
                QLabel {
                    color: #48BB78;
                    font-size: 13px;
                    padding: 8px;
                    background: #F0FFF4;
                    border: 1px solid #C6F6D5;
                    border-radius: 8px;
                }
            """)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Selected thumbnail: {os.path.basename(path)}")
    
    def clear_thumbnail(self):
        """Clear the selected thumbnail."""
        self.thumbnail_file = None
        self.thumb_path_edit.clear()
        self.status_label.setText("🗑️ Thumbnail cleared")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #A0AEC0;
                font-size: 13px;
                padding: 8px;
                background: #F7FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
            }
        """)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Thumbnail cleared")
    
    def manage_additional_files(self):
        """Open popup window to manage additional files."""
        popup = AdditionalFilesPopup(self)
        
        # Set existing files
        popup.set_files(
            quizzes=self.quiz_files,
            polls=self.poll_files,
            images=self.image_files
        )
        
        # Show popup
        if popup.exec() == QDialog.Accepted:
            # Get selected files
            files = popup.get_files()
            self.quiz_files = files["quizzes"]
            self.poll_files = files["polls"]
            self.image_files = files["images"]
            
            # Update summary
            self.update_files_summary()
    
    def update_files_summary(self):
        """Update the files summary label."""
        quiz_count = len(self.quiz_files)
        poll_count = len(self.poll_files)
        image_count = len(self.image_files)
        total = quiz_count + poll_count + image_count
        
        if total == 0:
            self.files_summary.setText("No additional files selected")
            self.files_summary.setStyleSheet("""
                QLabel {
                    color: #4A5568;
                    background: #F7FAFC;
                    border: 1px solid #E2E8F0;
                    border-radius: 8px;
                    padding: 12px;
                    margin: 10px 0;
                }
            """)
        else:
            summary = f"📊 Selected: {total} file(s)\n"
            if quiz_count > 0:
                summary += f"   • Quizzes: {quiz_count}\n"
            if poll_count > 0:
                summary += f"   • Polls: {poll_count}\n"
            if image_count > 0:
                summary += f"   • Images: {image_count}"
            
            self.files_summary.setText(summary)
            self.files_summary.setStyleSheet("""
                QLabel {
                    color: #2D3748;
                    background: #EBF8FF;
                    border: 2px solid #4299E1;
                    border-radius: 8px;
                    padding: 12px;
                    margin: 10px 0;
                    font-weight: 600;
                }
            """)
    
    # ==================== Validation ====================
    def validate_basic(self) -> bool:
        """Validate basic required fields."""
        if not self.video_file:
            QMessageBox.warning(self, "Validation Error", 
                "⚠️ Please select a video file.")
            return False
        
        if not self.title_edit.text().strip():
            QMessageBox.warning(self, "Validation Error", 
                "⚠️ Title is required.")
            return False
        
        return True
    
    def validate_all(self) -> List[str]:
        """Validate all inputs and return list of errors."""
        errors = []
        
        # Check video
        if not self.video_file:
            errors.append("⚠️ Please select a video file")
        else:
            # Check video size (2GB max)
            size = os.path.getsize(self.video_file)
            if size > 2 * 1024 * 1024 * 1024:
                errors.append("⚠️ Video file exceeds 2GB limit")
        
        # Check title
        if not self.title_edit.text().strip():
            errors.append("⚠️ Title is required")
        
        # Check JSON files
        for quiz in self.quiz_files:
            if not self.validate_json_file(quiz):
                errors.append(f"⚠️ Invalid quiz JSON: {os.path.basename(quiz)}")
        
        for poll in self.poll_files:
            if not self.validate_json_file(poll):
                errors.append(f"⚠️ Invalid poll JSON: {os.path.basename(poll)}")
        
        return errors
    
    @staticmethod
    def validate_json_file(path: str) -> bool:
        """Validate that a file contains valid JSON."""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                json.load(f)
            return True
        except:
            return False
    
    # ==================== Upload Methods ====================
    def upload(self):
        """Start the upload process."""
        # Validate
        errors = self.validate_all()
        if errors:
            error_msg = "Please fix the following errors:\n\n" + "\n".join(errors)
            QMessageBox.warning(self, "Validation Error", error_msg)
            return
        
        # Confirm upload
        file_count = (1 +  # video
                     (1 if self.thumbnail_file else 0) +
                     len(self.quiz_files) +
                     len(self.poll_files) +
                     len(self.image_files))
        
        video_size_mb = os.path.getsize(self.video_file) / (1024 * 1024)
        
        reply = QMessageBox.question(
            self, "Confirm Upload",
            f"📤 Upload video '{self.title_edit.text()}'?\n\n"
            f"📹 Video size: {video_size_mb:.2f} MB\n"
            f"📁 Total files: {file_count}\n\n"
            f"📋 Quizzes: {len(self.quiz_files)}\n"
            f"📊 Polls: {len(self.poll_files)}\n"
            f"🖼️ Images: {len(self.image_files)}\n\n"
            f"Proceed with upload?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
        
        # Prepare upload data
        url = f"{DEFAULT_SERVER_URL}/api/upload"
        headers = {
            "Authorization": f"Bearer {TOKEN}"
        }
        
        # Form data - uploader is automatically set from token_manager
        data = {
            "title": self.title_edit.text().strip(),
            "description": self.description_edit.toPlainText().strip(),
            "uploader": USERNAME,  # Automatically from token_manager
            "tags": self.tags_edit.text().strip(),
            "category": self.category_combo.currentText(),
            "privacy": self.privacy_combo.currentText(),
            "language": self.language_combo.currentText(),
            "age_restrict": str(self.age_restrict_check.isChecked()).lower(),
            "allow_comments": str(self.allow_comments_check.isChecked()).lower()
        }
        
        # Prepare files
        files = {}
        
        # Video file
        mime_type, _ = mimetypes.guess_type(self.video_file)
        if not mime_type or not mime_type.startswith('video/'):
            mime_type = 'video/mp4'
        files["video"] = (
            os.path.basename(self.video_file),
            open(self.video_file, 'rb'),
            mime_type
        )
        
        # Thumbnail
        if self.thumbnail_file:
            thumb_mime, _ = mimetypes.guess_type(self.thumbnail_file)
            if not thumb_mime or not thumb_mime.startswith('image/'):
                thumb_mime = 'image/jpeg'
            files["thumbnail"] = (
                os.path.basename(self.thumbnail_file),
                open(self.thumbnail_file, 'rb'),
                thumb_mime
            )
        
        # Quizzes
        for quiz_path in self.quiz_files:
            files.setdefault("quizzes", []).append(
                (os.path.basename(quiz_path),
                 open(quiz_path, 'rb'),
                 'application/json')
            )
        
        # Polls
        for poll_path in self.poll_files:
            files.setdefault("polls", []).append(
                (os.path.basename(poll_path),
                 open(poll_path, 'rb'),
                 'application/json')
            )
        
        # Images
        for image_path in self.image_files:
            img_mime, _ = mimetypes.guess_type(image_path)
            if not img_mime or not img_mime.startswith('image/'):
                img_mime = 'image/jpeg'
            files.setdefault("images", []).append(
                (os.path.basename(image_path),
                 open(image_path, 'rb'),
                 img_mime)
            )
        
        # Disable UI during upload
        self.set_ui_enabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Indeterminate initially
        self.status_label.setText("⏫ Uploading...")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #4299E1;
                font-size: 13px;
                padding: 8px;
                background: #EBF8FF;
                border: 1px solid #4299E1;
                border-radius: 8px;
            }
        """)
        
        print("=" * 50)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Starting upload...")
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Upload URL: {url}")
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Video: {os.path.basename(self.video_file)} ({video_size_mb:.2f} MB)")
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Uploader: {USERNAME}")
        
        # Start upload thread
        self.upload_thread = UploadThread(url, data, files, headers)
        self.upload_thread.progress.connect(self.update_progress)
        self.upload_thread.finished.connect(self.upload_finished)
        self.upload_thread.error.connect(self.upload_error)
        self.upload_thread.start()
    
    def set_ui_enabled(self, enabled: bool):
        """Enable or disable UI elements during upload."""
        self.video_browse_btn.setEnabled(enabled)
        self.thumb_browse_btn.setEnabled(enabled)
        self.thumb_clear_btn.setEnabled(enabled)
        self.upload_btn.setEnabled(enabled)
        self.manage_files_btn.setEnabled(enabled)
    
    def update_progress(self, bytes_sent: int, total_bytes: int):
        """Update progress bar during upload."""
        if self.progress_bar.maximum() != total_bytes:
            self.progress_bar.setRange(0, total_bytes)
        self.progress_bar.setValue(bytes_sent)
        
        percent = (bytes_sent / total_bytes * 100) if total_bytes > 0 else 0
        self.status_label.setText(f"⏫ Uploading... {percent:.1f}% ({bytes_sent}/{total_bytes} bytes)")
    
    def upload_finished(self, result: Dict):
        """Handle successful upload completion."""
        self.progress_bar.setVisible(False)
        self.set_ui_enabled(True)
        self.status_label.setText(" Upload complete!")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #48BB78;
                font-size: 13px;
                padding: 8px;
                background: #F0FFF4;
                border: 1px solid #C6F6D5;
                border-radius: 8px;
            }
        """)
        
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Upload completed successfully!")
        print(json.dumps(result, indent=2))
        print("=" * 50)
        
        # Show success message
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Upload Successful")
        msg_box.setIcon(QMessageBox.Information)
        msg_box.setStyleSheet("""
            QMessageBox {
                background-color: white;
            }
            QLabel {
                color: #2D3748;
                font-size: 14px;
                min-width: 400px;
            }
            QPushButton {
                background: #4299E1;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 600;
                min-width: 100px;
            }
            QPushButton:hover {
                background: #3182CE;
            }
        """)
        
        if result.get("success"):
            video_id = result.get('video_id', 'Unknown')
            filename = result.get('filename', 'Unknown')
            thumbnail = result.get('thumbnail_url', 'None')
            
            msg_text = f" Video uploaded successfully!\n\n"
            msg_text += f"📹 Video ID: {video_id}\n"
            msg_text += f"📁 Filename: {filename}\n"
            msg_text += f"🖼️ Thumbnail: {thumbnail}\n\n"
            
            msg_box.setText(msg_text)
        else:
            msg_box.setText(f"⚠️ Upload completed but server response indicates issue:\n{result.get('message', 'Unknown')}")
        
        msg_box.exec()
        
        # Ask if user wants to clear form
        reply = QMessageBox.question(
            self, "Clear Form",
            "🗑️ Clear form for next upload?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.clear_form()
    
    def upload_error(self, error_msg: str):
        """Handle upload error."""
        self.progress_bar.setVisible(False)
        self.set_ui_enabled(True)
        self.status_label.setText("❌ Upload failed")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #F56565;
                font-size: 13px;
                padding: 8px;
                background: #FFF5F5;
                border: 1px solid #FEB2B2;
                border-radius: 8px;
            }
        """)
        
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Upload failed: {error_msg}")
        
        QMessageBox.critical(
            self, "Upload Failed",
            f"❌ Error: {error_msg}\n\nPlease check your connection and try again."
        )
    
    def clear_form(self):
        """Clear all fields for next upload."""
        self.video_file = None
        self.video_path_edit.clear()
        
        self.title_edit.clear()
        self.description_edit.clear()
        self.tags_edit.clear()
        
        self.category_combo.setCurrentIndex(0)
        self.privacy_combo.setCurrentIndex(0)
        self.language_combo.setCurrentIndex(0)
        self.age_restrict_check.setChecked(False)
        self.allow_comments_check.setChecked(True)
        
        self.thumbnail_file = None
        self.thumb_path_edit.clear()
        
        # Clear additional files
        self.quiz_files = []
        self.poll_files = []
        self.image_files = []
        self.update_files_summary()
        
        self.status_label.setText("🗑️ Form cleared")
        self.status_label.setStyleSheet("""
            QLabel {
                color: #A0AEC0;
                font-size: 13px;
                padding: 8px;
                background: #F7FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
            }
        """)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Form cleared")


# ==================== Main Window (Standalone) ====================
class ModernVideoUploaderWindow(QMainWindow):
    """Main window for standalone use - wraps the widget."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"Video Uploader - {USERNAME}")
        self.setMinimumSize(900, 800)
        
        # Create central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Add the widget
        self.uploader_widget = ModernVideoUploaderWidget()
        main_layout.addWidget(self.uploader_widget)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.setStyleSheet("""
            QStatusBar {
                background: #F7FAFC;
                color: #4A5568;
                font-size: 13px;
                padding: 4px 12px;
                border-top: 1px solid #E2E8F0;
            }
        """)
        self.status_bar.showMessage("Ready to upload")
        
        # Connect widget's status label to status bar
        self.uploader_widget.status_label.textChanged.connect(self.status_bar.showMessage)
    
    def select_video(self):
        self.uploader_widget.select_video()
    
    def select_thumbnail(self):
        self.uploader_widget.select_thumbnail()
    
    def clear_thumbnail(self):
        self.uploader_widget.clear_thumbnail()
    
    def upload(self):
        self.uploader_widget.upload()
    
    def clear_form(self):
        self.uploader_widget.clear_form()


# ==================== Main Entry Point ====================
def main():
    if not TOKEN or not USERNAME:
        print("❌ ERROR: Cannot start video uploader. No valid token or username found.")
        print("Please log in first through the main application.")
        sys.exit(1)
    
    app = QApplication(sys.argv)
    app.setApplicationName("Video Uploader")
    app.setOrganizationName("Video Server")
    
    # Set application font
    font = QFont("Segoe UI", 9)
    app.setFont(font)
    
    window = ModernVideoUploaderWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
