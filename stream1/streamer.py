# streamer.py - Stream Module with proper path handling for imports
import sys
import subprocess
import threading
import json
import time
import os
import uuid
import requests
import gc
import weakref
import logging
import traceback

# ==================== PATH SETUP FOR MODULE IMPORTS ====================
# Get the directory where THIS file is located
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
# Get the parent directory (main app directory)
_PARENT_DIR = os.path.dirname(_THIS_DIR)

# Add parent directory to path for token_manager access
if _PARENT_DIR not in sys.path:
    sys.path.insert(0, _PARENT_DIR)
# Add current directory for local imports
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

# Now import token_manager (from parent directory)
try:
    from token_manager import get_current_room, get_token, is_authenticated, get_user_data, get_auth_headers, sync_if_needed
    print(f" [streamer] token_manager imported from {_PARENT_DIR}")
except ImportError as e:
    print(f"⚠️ [streamer] Could not import token_manager: {e}")
    # Provide fallback functions
    def get_current_room(): return os.environ.get('ROOM_ID', 'room1')
    def get_token(): return os.environ.get('TOKEN', '')
    def is_authenticated(): return bool(get_token())
    def get_user_data(): return {}
    def get_auth_headers(): return {"Authorization": f"Bearer {get_token()}"} if get_token() else {}
    def sync_if_needed(url): return False

from PySide6.QtWidgets import (
    QApplication, QMessageBox, QComboBox, QLabel, 
    QPushButton, QVBoxLayout, QWidget, QHBoxLayout,
    QDialog, QLineEdit, QTextEdit, QCheckBox, 
    QFormLayout, QSlider, QFileDialog, QMainWindow,
    QStatusBar, QFrame, QSplitter, QStackedWidget,
    QSpinBox, QDoubleSpinBox, QGroupBox, QRadioButton, QScrollArea
)
from PySide6.QtCore import Qt, QTimer, Signal, QThread, QMutex, QMutexLocker, QByteArray
from PySide6.QtGui import QPainter, QColor, QPen, QFont, QDoubleValidator
from PySide6.QtSvg import QSvgRenderer
import socket
import math

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

# Configure logging with proper path handling
log_file_path = os.path.join(_THIS_DIR, 'stream_app.log')
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file_path),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# ============================================================================
# GET TOKEN AND ROOM FROM TOKEN_MANAGER
# ============================================================================
STREAM_TOKEN = get_token()
STREAM_ROOM = get_current_room()
STREAM_ID = "default"  # Default stream ID
SERVER_URL = "https://localhost:8766"  # Go server URL WITH TLS

# Disable SSL warnings for self-signed certificates
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Validate credentials
if not STREAM_TOKEN or not STREAM_ROOM:
    print("⚠️ [streamer] No valid token or room found in token_manager!")
    print(f"   Token exists: {bool(STREAM_TOKEN)}, Room exists: {bool(STREAM_ROOM)}")
    if STREAM_TOKEN:
        print(f"   Token: {STREAM_TOKEN[:20]}...")
    if STREAM_ROOM:
        print(f"   Room: {STREAM_ROOM}")
else:
    print(f" [streamer] Loaded with Room: {STREAM_ROOM}, Token: {STREAM_TOKEN[:20]}...")
    user_data = get_user_data()
    if user_data:
        username = user_data.get('username') or user_data.get('display_name', 'Unknown')
        print(f"   User: {username}")

# ============================================================================
# HELPER FUNCTIONS FOR FILE/EXECUTABLE PATHS
# ============================================================================

def get_resource_path(filename):
    """Get absolute path to a resource file, works in both standalone and imported modes"""
    # Check in current directory first
    local_path = os.path.join(_THIS_DIR, filename)
    if os.path.exists(local_path):
        return local_path
    
    # Check in parent directory
    parent_path = os.path.join(_PARENT_DIR, filename)
    if os.path.exists(parent_path):
        return parent_path
    
    # Check in stream1 subdirectory (for executable)
    stream1_path = os.path.join(_THIS_DIR, "stream1", filename)
    if os.path.exists(stream1_path):
        return stream1_path
    
    # Check in assets subdirectory
    assets_path = os.path.join(_PARENT_DIR, "assets", filename)
    if os.path.exists(assets_path):
        return assets_path
    
    # Check in resources subdirectory
    resources_path = os.path.join(_PARENT_DIR, "resources", filename)
    if os.path.exists(resources_path):
        return resources_path
    
    # Return local path as default (will fail gracefully)
    return local_path

def get_settings_path(filename):
    """Get path for settings files (prefer local directory)"""
    # Use local directory for settings (writable)
    local_settings = os.path.join(_THIS_DIR, filename)
    # Settings directory in parent
    settings_dir = os.path.join(_PARENT_DIR, "settings")
    if not os.path.exists(settings_dir):
        try:
            os.makedirs(settings_dir, exist_ok=True)
        except:
            pass
    settings_path = os.path.join(settings_dir, filename)
    
    # Prefer local settings if exists, otherwise use settings dir
    if os.path.exists(local_settings):
        return local_settings
    return settings_path

def get_metadata_backup_path():
    """Get path for metadata backup directory"""
    # Try local directory first
    local_backup = os.path.join(_THIS_DIR, "metadata_backup")
    if os.path.exists(local_backup) or (not os.path.exists(local_backup) and os.access(_THIS_DIR, os.W_OK)):
        return local_backup
    
    # Fallback to parent directory
    parent_backup = os.path.join(_PARENT_DIR, "metadata_backup")
    try:
        os.makedirs(parent_backup, exist_ok=True)
        return parent_backup
    except:
        return local_backup

# ============================================================================
# SVG ICONS AS STRING VARIABLES
# ============================================================================

POWER_SVG = '''<svg xmlns="https://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="feather feather-power"><path d="M18.36 6.64a9 9 0 1 1-12.73 0"></path><line x1="12" y1="2" x2="12" y2="12"></line></svg>'''

CAMERA_SVG = '''<svg xmlns="https://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="feather feather-camera"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"></path><circle cx="12" cy="13" r="4"></circle></svg>'''

CAMERA_OFF_SVG = '''<svg xmlns="https://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="feather feather-camera-off"><line x1="1" y1="1" x2="23" y2="23"></line><path d="M21 21H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h3m3-3h6l2 3h4a2 2 0 0 1 2 2v9.34m-7.72-2.06a4 4 0 1 1-5.56-5.56"></path></svg>'''

MIC_SVG = '''<svg xmlns="https://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="feather feather-mic"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path><path d="M19 10v2a7 7 0 0 1-14 0v-2"></path><line x1="12" y1="19" x2="12" y2="23"></line><line x1="8" y1="23" x2="16" y2="23"></line></svg>'''

MIC_OFF_SVG = '''<svg xmlns="https://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="feather feather-mic-off"><line x1="1" y1="1" x2="23" y2="23"></line><path d="M9 9v3a3 3 0 0 0 5.12 2.12M15 9.34V4a3 3 0 0 0-5.94-.6"></path><path d="M17 16.95A7 7 0 0 1 5 12v-2m14 0v2a7 7 0 0 1-.11 1.23"></path><line x1="12" y1="19" x2="12" y2="23"></line><line x1="8" y1="23" x2="16" y2="23"></line></svg>'''

AIRPLAY_SVG = '''<svg xmlns="https://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="feather feather-airplay"><path d="M5 17H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2h-1"></path><polygon points="12 15 17 21 7 21 12 15"></polygon></svg>'''

VIDEO_SVG = '''<svg xmlns="https://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="feather feather-video"><polygon points="23 7 16 12 23 17 23 7"></polygon><rect x="1" y="5" width="15" height="14" rx="2" ry="2"></rect></svg>'''

SCREEN_SVG = '''<svg xmlns="https://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"></rect><line x1="8" y1="21" x2="16" y2="21"></line><line x1="12" y1="17" x2="12" y2="21"></line></svg>'''


class SvgButton(QPushButton):
    """Custom button that renders SVG icons from string data"""
    def __init__(self, svg_data, parent=None):
        super().__init__(parent)
        logger.debug(f"Initializing SvgButton with SVG data length: {len(svg_data)}")
        self.svg_data = svg_data
        self.svg_renderer = None
        self.is_active = False
        self.icon_color = QColor(0, 0, 0)
        
        self.setFixedSize(60, 60)
        self.update_style()
        
        # Load SVG from string data
        self.load_svg(svg_data)
    
    def update_style(self):
        """Update button style based on active state"""
        try:
            if self.is_active:
                self.setStyleSheet("""
                    QPushButton {
                        background-color: #ff3b30;
                        border: none;
                        border-radius: 30px;
                    }
                    QPushButton:hover {
                        background-color: #ff5c52;
                    }
                    QPushButton:pressed {
                        background-color: #d93025;
                    }
                """)
                self.icon_color = QColor(255, 255, 255)
                logger.debug("Button style updated to ACTIVE state")
            else:
                self.setStyleSheet("""
                    QPushButton {
                        background-color: white;
                        border: 0.5px solid rgba(0,0,0,0.1);
                        border-radius: 30px;
                    }
                    QPushButton:hover {
                        background-color: #f5f5f7;
                    }
                    QPushButton:pressed {
                        background-color: #e9e9ed;
                    }
                """)
                self.icon_color = QColor(0, 0, 0)
                logger.debug("Button style updated to INACTIVE state")
        except Exception as e:
            logger.error(f"Error updating button style: {e}")
            logger.error(traceback.format_exc())
    
    def load_svg(self, svg_data):
        """Load SVG from string data"""
        try:
            logger.debug("Attempting to load SVG data")
            byte_array = QByteArray(svg_data.encode('utf-8'))
            self.svg_renderer = QSvgRenderer(byte_array)
            if self.svg_renderer.isValid():
                logger.debug("SVG loaded successfully")
            else:
                logger.warning("SVG renderer is not valid")
        except Exception as e:
            logger.error(f"Error loading SVG: {e}")
            logger.error(traceback.format_exc())
    
    def set_active(self, is_active):
        """Set active state - changes button background"""
        try:
            if self.is_active != is_active:
                logger.debug(f"Setting button active state to: {is_active}")
                self.is_active = is_active
                self.update_style()
                self.update()
        except Exception as e:
            logger.error(f"Error setting active state: {e}")
            logger.error(traceback.format_exc())
    
    def paintEvent(self, event):
        """Custom paint event to render SVG"""
        try:
            super().paintEvent(event)
            
            if self.svg_renderer and self.svg_renderer.isValid():
                painter = QPainter(self)
                painter.setRenderHint(QPainter.Antialiasing)
                
                # Adjust icon margins
                icon_rect = self.rect().adjusted(10, 10, -10, -10)
                self.svg_renderer.render(painter, icon_rect)
                painter.end()
            else:
                logger.warning("SVG renderer not valid during paint event")
        except Exception as e:
            logger.error(f"Error in paintEvent: {e}")
            logger.error(traceback.format_exc())


class StreamConfigDialog(QDialog):
    """Popup dialog for stream configuration - Screen only, modern style"""
    def __init__(self, parent=None):
        super().__init__(parent)
        logger.info("Initializing StreamConfigDialog")
        try:
            self.setWindowTitle("New Stream")
            self.setFixedSize(540, 620)
            # Modern frameless look with drop shadow
            self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
            self.setAttribute(Qt.WA_TranslucentBackground)
            
            # Main layout for dialog (transparent background)
            main_layout = QVBoxLayout(self)
            main_layout.setContentsMargins(10, 10, 10, 10)
            
            # Content widget with rounded corners
            content_widget = QWidget()
            content_widget.setObjectName("contentWidget")
            content_widget.setStyleSheet("""
                #contentWidget {
                    background-color: #ffffff;
                    border-radius: 20px;
                }
            """)
            content_layout = QVBoxLayout(content_widget)
            content_layout.setContentsMargins(0, 0, 0, 0)
            
            # Header with gradient
            header = QWidget()
            header.setFixedHeight(80)
            header.setStyleSheet("""
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #006994, stop:1 #00a8cc);
                border-top-left-radius: 20px;
                border-top-right-radius: 20px;
            """)
            header_layout = QVBoxLayout(header)
            title_label = QLabel("Start a New Stream")
            title_label.setStyleSheet("color: white; font-size: 24px; font-weight: bold; background: transparent;")
            title_label.setAlignment(Qt.AlignCenter)
            header_layout.addWidget(title_label)
            content_layout.addWidget(header)
            
            # Scrollable area for form fields
            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)
            scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            scroll_area.setStyleSheet("""
                QScrollArea {
                    border: none;
                    background-color: transparent;
                }
                QScrollBar:vertical {
                    border: none;
                    background: #f0f0f0;
                    width: 8px;
                    border-radius: 4px;
                }
                QScrollBar::handle:vertical {
                    background: #c0c0c0;
                    min-height: 20px;
                    border-radius: 4px;
                }
                QScrollBar::handle:vertical:hover {
                    background: #a0a0a0;
                }
                QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                    border: none;
                    background: none;
                }
            """)
            
            # Container for form fields
            container = QWidget()
            container.setStyleSheet("background-color: white;")
            layout = QVBoxLayout(container)
            layout.setSpacing(18)
            layout.setContentsMargins(30, 25, 30, 25)
            
            # Stream Title - with dark text
            title_label = QLabel("Stream Title")
            title_label.setStyleSheet("color: #333333; font-size: 13px; font-weight: 500;")
            layout.addWidget(title_label)
            
            self.title_edit = QLineEdit()
            self.title_edit.setPlaceholderText("e.g., Math Class - Chapter 5")
            self.title_edit.setStyleSheet("""
                QLineEdit {
                    padding: 10px;
                    border: 1px solid #e0e0e0;
                    border-radius: 10px;
                    font-size: 13px;
                    background-color: #fafafa;
                    color: #333333;
                }
                QLineEdit:focus {
                    border: 2px solid #006994;
                    background-color: white;
                }
            """)
            layout.addWidget(self.title_edit)
            
            # Description - with dark text
            desc_label = QLabel("Description")
            desc_label.setStyleSheet("color: #333333; font-size: 13px; font-weight: 500;")
            layout.addWidget(desc_label)
            
            self.desc_edit = QTextEdit()
            self.desc_edit.setPlaceholderText("Describe what this stream is about...")
            self.desc_edit.setMaximumHeight(100)
            self.desc_edit.setStyleSheet("""
                QTextEdit {
                    padding: 10px;
                    border: 1px solid #e0e0e0;
                    border-radius: 10px;
                    font-size: 13px;
                    background-color: #fafafa;
                    color: #333333;
                }
                QTextEdit:focus {
                    border: 2px solid #006994;
                    background-color: white;
                }
            """)
            layout.addWidget(self.desc_edit)
            
            # Duration Group (with continuous checkbox default checked)
            duration_group = QGroupBox("Stream Duration")
            duration_group.setStyleSheet("""
                QGroupBox {
                    font-weight: bold;
                    border: 1px solid #e0e0e0;
                    border-radius: 12px;
                    margin-top: 12px;
                    padding-top: 12px;
                    color: #333333;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 15px;
                    padding: 0 8px;
                    color: #333333;
                }
            """)
            duration_layout = QVBoxLayout()
            
            # Hours and minutes row
            time_layout = QHBoxLayout()
            hours_label = QLabel("Hours:")
            hours_label.setStyleSheet("color: #333333;")
            time_layout.addWidget(hours_label)
            
            self.hours_spin = QSpinBox()
            self.hours_spin.setRange(0, 24)
            self.hours_spin.setValue(0)
            self.hours_spin.setStyleSheet("""
                QSpinBox {
                    padding: 8px;
                    border: 1px solid #e0e0e0;
                    border-radius: 8px;
                    background-color: #fafafa;
                    color: #333333;
                }
            """)
            time_layout.addWidget(self.hours_spin)
            time_layout.addSpacing(15)
            
            minutes_label = QLabel("Minutes:")
            minutes_label.setStyleSheet("color: #333333;")
            time_layout.addWidget(minutes_label)
            
            self.minutes_spin = QSpinBox()
            self.minutes_spin.setRange(0, 59)
            self.minutes_spin.setValue(30)
            self.minutes_spin.setStyleSheet("""
                QSpinBox {
                    padding: 8px;
                    border: 1px solid #e0e0e0;
                    border-radius: 8px;
                    background-color: #fafafa;
                    color: #333333;
                }
            """)
            time_layout.addWidget(self.minutes_spin)
            time_layout.addStretch()
            duration_layout.addLayout(time_layout)
            
            # Continuous checkbox - default checked with dark text
            self.continuous_check = QCheckBox("Continuous streaming (no time limit)")
            self.continuous_check.setChecked(True)
            self.continuous_check.setStyleSheet("""
                QCheckBox {
                    spacing: 8px;
                    color: #333333;
                }
                QCheckBox::indicator {
                    width: 18px;
                    height: 18px;
                }
            """)
            duration_layout.addWidget(self.continuous_check)
            
            duration_group.setLayout(duration_layout)
            layout.addWidget(duration_group)
            
            # Price and Privacy Group
            price_group = QGroupBox("Stream Settings")
            price_group.setStyleSheet(duration_group.styleSheet())
            price_layout = QVBoxLayout()
            
            self.private_check = QCheckBox("Make stream private")
            self.private_check.setStyleSheet("color: #333333; spacing: 8px;")
            price_layout.addWidget(self.private_check)
            
            price_row = QHBoxLayout()
            price_label = QLabel("Price ($):")
            price_label.setStyleSheet("color: #333333;")
            price_row.addWidget(price_label)
            
            self.price_spin = QDoubleSpinBox()
            self.price_spin.setRange(0, 999.99)
            self.price_spin.setSingleStep(0.99)
            self.price_spin.setValue(0.00)
            self.price_spin.setPrefix("$ ")
            self.price_spin.setStyleSheet("""
                QDoubleSpinBox {
                    padding: 8px;
                    border: 1px solid #e0e0e0;
                    border-radius: 10px;
                    background-color: #fafafa;
                    color: #333333;
                }
            """)
            price_row.addWidget(self.price_spin)
            price_row.addStretch()
            price_layout.addLayout(price_row)
            
            self.record_check = QCheckBox("Save stream on server")
            self.record_check.setChecked(True)
            self.record_check.setStyleSheet("color: #333333; spacing: 8px;")
            price_layout.addWidget(self.record_check)
            
            price_group.setLayout(price_layout)
            layout.addWidget(price_group)
            
            layout.addStretch()
            scroll_area.setWidget(container)
            content_layout.addWidget(scroll_area)
            
            # Button row (modern with smooth rounded corners)
            button_container = QWidget()
            button_container.setStyleSheet("background-color: white; border-bottom-left-radius: 20px; border-bottom-right-radius: 20px;")
            button_layout = QHBoxLayout(button_container)
            button_layout.setContentsMargins(30, 15, 30, 20)
            button_layout.setSpacing(15)
            
            self.start_btn = QPushButton("Start Stream")
            self.start_btn.setObjectName("startBtn")
            self.start_btn.clicked.connect(self.accept)
            self.start_btn.setFixedHeight(45)
            self.start_btn.setCursor(Qt.PointingHandCursor)
            self.start_btn.setStyleSheet("""
                QPushButton#startBtn {
                    background-color: #006994;
                    color: white;
                    border: none;
                    border-radius: 25px;
                    font-size: 14px;
                    font-weight: bold;
                    padding: 10px 20px;
                }
                QPushButton#startBtn:hover {
                    background-color: #0077b3;
                }
                QPushButton#startBtn:pressed {
                    background-color: #005580;
                }
            """)
            
            self.cancel_btn = QPushButton("Cancel")
            self.cancel_btn.setObjectName("cancelBtn")
            self.cancel_btn.clicked.connect(self.reject)
            self.cancel_btn.setFixedHeight(45)
            self.cancel_btn.setCursor(Qt.PointingHandCursor)
            self.cancel_btn.setStyleSheet("""
                QPushButton#cancelBtn {
                    background-color: #f5f5f7;
                    color: #333333;
                    border: 1px solid #dddddd;
                    border-radius: 25px;
                    font-size: 14px;
                    padding: 10px 20px;
                }
                QPushButton#cancelBtn:hover {
                    background-color: #e9e9ed;
                }
                QPushButton#cancelBtn:pressed {
                    background-color: #dddddd;
                }
            """)
            
            button_layout.addWidget(self.start_btn)
            button_layout.addWidget(self.cancel_btn)
            content_layout.addWidget(button_container)
            
            main_layout.addWidget(content_widget)
            
            # Force source to Screen (camera option removed)
            self.source = "Screen"
            self.source_type = 1
            
            logger.info("StreamConfigDialog initialized successfully (Screen-only, continuous default on)")
            
        except Exception as e:
            logger.error(f"Error initializing StreamConfigDialog: {e}")
            logger.error(traceback.format_exc())
    
    def get_stream_config(self):
        """Return all configuration data (source forced to Screen)"""
        try:
            if self.continuous_check.isChecked():
                total_minutes = 0  # 0 means continuous
            else:
                hours = self.hours_spin.value()
                minutes = self.minutes_spin.value()
                total_minutes = hours * 60 + minutes
                if total_minutes == 0:
                    total_minutes = 30  # Default to 30 minutes if 0 and not continuous
            
            config = {
                "title": self.title_edit.text(),
                "description": self.desc_edit.toPlainText(),
                "source": "Screen",           # Forced to Screen
                "source_type": 1,             # 1 = Screen, 0 = Camera (removed)
                "duration_hours": self.hours_spin.value() if not self.continuous_check.isChecked() else 0,
                "duration_minutes": self.minutes_spin.value() if not self.continuous_check.isChecked() else 0,
                "duration_total_minutes": total_minutes,
                "continuous": self.continuous_check.isChecked(),
                "private": self.private_check.isChecked(),
                "price": self.price_spin.value(),
                "record": self.record_check.isChecked()
            }
            
            logger.info(f"Stream configuration created (Screen-only): {config}")
            return config
            
        except Exception as e:
            logger.error(f"Error getting stream configuration: {e}")
            logger.error(traceback.format_exc())
            return {}


class StreamWorker(QThread):
    """Thread for handling C++ process communication"""
    status_update = Signal(str)
    switch_complete = Signal(bool, str)
    
    def __init__(self):
        super().__init__()
        self.process = None
        self.is_running = False
        self.command_queue = []
        self.command_lock = threading.Lock()
        self._mutex = QMutex()
        self.setTerminationEnabled(True)
        
    def run(self):
        with QMutexLocker(self._mutex):
            self.is_running = True
        buffer = ""
        
        while True:
            with QMutexLocker(self._mutex):
                if not self.is_running or not self.process:
                    break
            try:
                line = self.process.stdout.readline()
                if line:
                    line = line.strip()
                    buffer += line + "\n"
                    
                    # Emit status updates
                    self.status_update.emit(line)
                    
                    # Check for switch completion
                    if "SWITCHED_TO_" in line or "SWITCH_FAILED" in line:
                        success = "SWITCHED_TO_" in line
                        source = "SCREEN" if "SCREEN" in line else "CAMERA"
                        self.switch_complete.emit(success, source)
                    
                    # Flush buffer every 10 lines
                    if buffer.count('\n') >= 10:
                        print("[C++ Output]:\n" + buffer)
                        buffer = ""
                        
            except Exception as e:
                print(f"[StreamWorker Error]: {e}")
                break
            
            # Process queued commands
            with self.command_lock:
                if self.command_queue and self.process:
                    try:
                        cmd = self.command_queue.pop(0)
                        self.process.stdin.write(cmd + "\n")
                        self.process.stdin.flush()
                        print(f"[Command Sent]: {cmd}")
                    except Exception as e:
                        print(f"[Command Error]: {e}")
            
            time.sleep(0.01)
    
    def send_command(self, command):
        with self.command_lock:
            self.command_queue.append(command)
    
    def stop(self):
        with QMutexLocker(self._mutex):
            self.is_running = False
        
        if self.process:
            try:
                self.send_command("STOP")
                time.sleep(0.5)
                self.process.terminate()
                self.process.wait(timeout=3)
            except:
                if self.process:
                    self.process.kill()
            finally:
                self.process = None
        
        self.quit()
        self.wait(2000)
        if self.isRunning():
            self.terminate()


class VideoWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        logger.info("Initializing VideoWindow")
        
        # Remove window decorations
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # Set size
        self.setFixedSize(400, 150)
        self.setStyleSheet("background-color: transparent;")
        
        # Initialize variables
        self.stream_worker = StreamWorker()
        self.is_streaming = False
        self.current_source = "Screen"  # Default to Screen
        self.video_enabled = True
        self.audio_enabled = True
        self._is_closing = False
        self._mutex = QMutex()
        self._metadata_sent = False
        
        # ========== AUTHENTICATION CREDENTIALS FROM TOKEN MANAGER ==========
        self.stream_token = STREAM_TOKEN
        self.stream_room = STREAM_ROOM
        self.stream_id = STREAM_ID
        self.server_url = SERVER_URL
        # ===========================================================
        
        # متغيرات جديدة للبيانات الوصفية
        self.correlation_id = None
        self.stream_title = ""
        self.stream_description = ""
        self.stream_price = 0.0
        self.stream_is_private = False
        self.stream_record = True
        self.stream_duration = 30  # المدة الافتراضية بالدقائق
        self.stream_continuous = False
        
        # Setup UI
        self.setup_ui()
        self.setup_signals()
        
        # Load settings
        self.load_settings()
        
        # Display authentication info
        print(f"🔐 Authentication: Token={self.stream_token[:20] if self.stream_token else 'None'}..., Room={self.stream_room}, Stream={self.stream_id}")
        print(f"🌐 Server URL: {self.server_url}")
        
        # Get user data for display
        user_data = get_user_data()
        if user_data:
            username = user_data.get('username') or user_data.get('display_name', 'Unknown')
            print(f"👤 Logged in as: {username}")
        
        # Sync token with server if needed
        if self.stream_token and self.stream_room:
            self.sync_token_with_server()
        
        logger.info("VideoWindow initialized successfully")
    
    def sync_token_with_server(self):
        """Sync token with server to ensure it's valid"""
        try:
            # Get user ID from token manager
            user_data = get_user_data()
            if user_data and user_data.get('id'):
                print("🔄 Syncing token with server...")
                # Use the sync function from token manager
                sync_if_needed("https://localhost:8443")
                print(" Token synced with server")
        except Exception as e:
            logger.error(f"Error syncing token: {e}")

    def setup_ui(self):
        try:
            # Create central widget
            central_widget = QWidget()
            self.setCentralWidget(central_widget)
            
            # Create main layout
            main_layout = QVBoxLayout(central_widget)
            main_layout.setContentsMargins(5, 5, 5, 5)
            main_layout.setAlignment(Qt.AlignCenter)

            # Room info label (small, above buttons)
            self.room_label = QLabel(f"Room: {self.stream_room}")
            self.room_label.setAlignment(Qt.AlignCenter)
            self.room_label.setStyleSheet("""
                QLabel {
                    color: #006994;
                    font-size: 11px;
                    font-weight: bold;
                    background-color: rgba(255, 255, 255, 0.9);
                    border-radius: 10px;
                    padding: 3px 10px;
                    margin-bottom: 5px;
                }
            """)
            main_layout.addWidget(self.room_label)

            # Four circular buttons in a horizontal row
            button_layout = QHBoxLayout()
            button_layout.setSpacing(8)
            button_layout.setAlignment(Qt.AlignCenter)

            # Button 1: Power (Start/Stop)
            self.power_btn = SvgButton(POWER_SVG)
            self.power_btn.clicked.connect(self.toggle_stream)
            button_layout.addWidget(self.power_btn)

            # Button 2: Source (Camera/Screen)
            self.source_btn = SvgButton(SCREEN_SVG)  # Default to screen icon
            self.source_btn.clicked.connect(self.toggle_source)
            button_layout.addWidget(self.source_btn)

            # Button 3: Audio (Mic on/off)
            self.audio_btn = SvgButton(MIC_SVG)
            self.audio_btn.clicked.connect(self.toggle_audio)
            button_layout.addWidget(self.audio_btn)

            # Button 4: Video (Camera on/off)
            self.video_btn = SvgButton(CAMERA_SVG)
            self.video_btn.clicked.connect(self.toggle_video)
            button_layout.addWidget(self.video_btn)

            main_layout.addLayout(button_layout)
            
            # Status label (hidden by default, shown when streaming)
            self.status_label = QLabel("Ready")
            self.status_label.setAlignment(Qt.AlignCenter)
            self.status_label.setStyleSheet("""
                QLabel {
                    color: #333333;
                    font-size: 12px;
                    background-color: rgba(255, 255, 255, 0.8);
                    border-radius: 10px;
                    padding: 5px;
                    margin-top: 5px;
                }
            """)
            self.status_label.hide()
            main_layout.addWidget(self.status_label)
            
            logger.debug("UI setup completed")
            
        except Exception as e:
            logger.error(f"Error in setup_ui: {e}")
            logger.error(traceback.format_exc())

    def setup_signals(self):
        # Connect worker signals
        self.stream_worker.status_update.connect(self.handle_status_update)
        self.stream_worker.switch_complete.connect(self.handle_switch_complete)

    def find_stream_executable(self):
        """Find the stream executable in stream1 folder or current directory"""
        # List of possible executable names
        executable_names = [
            "workingcppstream_secure.exe",
            "workingcppstream.exe",
            "stream.exe",
            "stream_secure.exe"
        ]
        
        # List of possible paths (in priority order)
        possible_paths = []
        
        # Check in stream1 subdirectory of current module directory
        stream1_dir = os.path.join(_THIS_DIR, "stream1")
        for name in executable_names:
            possible_paths.append(os.path.join(stream1_dir, name))
        
        # Check in current directory
        for name in executable_names:
            possible_paths.append(os.path.join(_THIS_DIR, name))
        
        # Check in parent directory's stream1 folder
        parent_stream1 = os.path.join(_PARENT_DIR, "stream1")
        for name in executable_names:
            possible_paths.append(os.path.join(parent_stream1, name))
        
        # Check in parent directory
        for name in executable_names:
            possible_paths.append(os.path.join(_PARENT_DIR, name))
        
        # Check all paths
        for path in possible_paths:
            if os.path.exists(path):
                print(f" [streamer] Found executable: {path}")
                return path
        
        print(f"⚠️ [streamer] No executable found in: {possible_paths[:5]}...")
        return None

    def get_working_directory(self, executable_path):
        """Get the working directory for the executable"""
        # If executable is in stream1 folder, use that as working directory
        stream1_dir = os.path.join(_THIS_DIR, "stream1")
        parent_stream1 = os.path.join(_PARENT_DIR, "stream1")
        
        if os.path.dirname(executable_path) == stream1_dir:
            return stream1_dir
        elif os.path.dirname(executable_path) == parent_stream1:
            return parent_stream1
        elif os.path.dirname(executable_path) == _THIS_DIR:
            return _THIS_DIR
        else:
            return os.path.dirname(executable_path)

    def toggle_stream(self):
        """Start/Stop streaming"""
        if self.is_streaming:
            self.stop_stream()
        else:
            self.show_stream_setup_dialog()

    def show_stream_setup_dialog(self):
        """Show the stream configuration dialog"""
        dialog = StreamConfigDialog(self)
        
        if dialog.exec() == QDialog.Accepted:
            config = dialog.get_stream_config()
            
            # Validate config
            if not config["title"]:
                QMessageBox.warning(self, "Warning", "Please enter a stream title")
                return
            
            # Store config
            self.stream_title = config["title"]
            self.stream_description = config["description"]
            self.current_source = config["source"]
            self.stream_is_private = config["private"]
            self.stream_price = config["price"]
            self.stream_record = config["record"]
            self.stream_duration = config["duration_total_minutes"]
            self.stream_continuous = config["continuous"]
            
            # Generate correlation ID
            self.correlation_id = str(uuid.uuid4())
            
            # Update source button icon
            self.update_source_icon()
            
            # Send metadata to server
            self.send_metadata_to_server()

    def update_source_icon(self):
        """Update source button icon based on current source"""
        try:
            if self.current_source == "Camera":
                self.source_btn.load_svg(VIDEO_SVG)
                logger.debug("Source icon updated to Camera")
            else:
                self.source_btn.load_svg(SCREEN_SVG)
                logger.debug("Source icon updated to Screen")
            self.source_btn.update()
        except Exception as e:
            logger.error(f"Error updating source icon: {e}")
            logger.error(traceback.format_exc())

    def update_video_icon(self):
        """Update video button icon based on video state"""
        try:
            if self.video_enabled:
                self.video_btn.load_svg(CAMERA_SVG)
                logger.debug("Video icon updated to ON")
            else:
                self.video_btn.load_svg(CAMERA_OFF_SVG)
                logger.debug("Video icon updated to OFF")
            self.video_btn.update()
        except Exception as e:
            logger.error(f"Error updating video icon: {e}")
            logger.error(traceback.format_exc())

    def update_audio_icon(self):
        """Update audio button icon based on audio state"""
        try:
            if self.audio_enabled:
                self.audio_btn.load_svg(MIC_SVG)
                logger.debug("Audio icon updated to ON")
            else:
                self.audio_btn.load_svg(MIC_OFF_SVG)
                logger.debug("Audio icon updated to OFF")
            self.audio_btn.update()
        except Exception as e:
            logger.error(f"Error updating audio icon: {e}")
            logger.error(traceback.format_exc())

    def update_button_states(self):
        """Update all button states based on current status"""
        try:
            logger.debug(f"Updating button states - Streaming: {self.is_streaming}, Source: {self.current_source}")
            self.power_btn.set_active(self.is_streaming)
            self.update_source_icon()
            self.update_audio_icon()
            self.update_video_icon()
            
            # Update room label
            if self.is_streaming:
                self.room_label.setText(f"🔴 LIVE • Room: {self.stream_room}")
                self.room_label.setStyleSheet("""
                    QLabel {
                        color: white;
                        font-size: 11px;
                        font-weight: bold;
                        background-color: #ff3b30;
                        border-radius: 10px;
                        padding: 3px 10px;
                        margin-bottom: 5px;
                    }
                """)
            else:
                self.room_label.setText(f"Room: {self.stream_room}")
                self.room_label.setStyleSheet("""
                    QLabel {
                        color: #006994;
                        font-size: 11px;
                        font-weight: bold;
                        background-color: rgba(255, 255, 255, 0.9);
                        border-radius: 10px;
                        padding: 3px 10px;
                        margin-bottom: 5px;
                    }
                """)
            
            # Show/hide status label
            if self.is_streaming:
                self.status_label.show()
                duration_text = "Continuous" if self.stream_continuous else f"{self.stream_duration} min"
                self.status_label.setText(f"Streaming: {self.stream_title} ({duration_text})")
            else:
                self.status_label.hide()
                
        except Exception as e:
            logger.error(f"Error updating button states: {e}")
            logger.error(traceback.format_exc())

    def send_metadata_to_server(self):
        """Send stream metadata to server via HTTPS"""
        if self._is_closing or self._metadata_sent:
            return
        
        self.status_label.show()
        self.status_label.setText("Sending stream data to server...")
        
        metadata = {
            "correlation_id": self.correlation_id,
            "title": self.stream_title,
            "description": self.stream_description,
            "is_private": self.stream_is_private,
            "price": self.stream_price,
            "duration_minutes": self.stream_duration if not self.stream_continuous else 0,
            "continuous": self.stream_continuous,
            "source": self.current_source,
            "room_id": self.stream_room,
            "token": self.stream_token,
            "timestamp": time.time()
        }
        
        print(f"\n📤 Sending metadata to server over HTTPS:")
        print(f"   🆔 Correlation ID: {self.correlation_id}")
        print(f"   📝 Title: {self.stream_title}")
        print(f"   📹 Source: {self.current_source}")
        print(f"   🔒 Private: {self.stream_is_private}")
        print(f"   💰 Price: ${self.stream_price}")
        print(f"   ⏱️ Duration: {'Continuous' if self.stream_continuous else f'{self.stream_duration} minutes'}")
        
        # Save local backup using proper path
        backup_dir = get_metadata_backup_path()
        try:
            os.makedirs(backup_dir, exist_ok=True)
            filename = os.path.join(backup_dir, f"pending_{self.correlation_id}.json")
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, ensure_ascii=False, indent=2)
            print(f"💾 Backup saved to: {filename}")
        except Exception as e:
            print(f"⚠️ Failed to save backup: {e}")
        
        try:
            # Use verify=False for self-signed certificates
            response = requests.post(
                f"{self.server_url}/api/stream/metadata",
                json=metadata,
                timeout=5,
                verify=False,  # Accept self-signed certificates
                headers={"Content-Type": "application/json", "Connection": "close"}
            )
            
            if response.status_code == 200:
                self._metadata_sent = True
                print(" Metadata sent to server successfully over HTTPS")
                self.status_label.setText("Starting stream...")
                QTimer.singleShot(500, self.start_stream)
            else:
                print(f"❌ Failed to send metadata: {response.status_code}")
                self.status_label.setText("Failed to connect to server")
                if not self._is_closing:
                    QMessageBox.critical(self, "Error", "Failed to connect to server. Make sure the server is running.")
                
        except requests.exceptions.ConnectionError:
            print("❌ Cannot connect to server - make sure server is running on https://localhost:8766")
            self.status_label.setText("Server not connected")
            if not self._is_closing:
                QMessageBox.critical(self, "Error", 
                    "Cannot connect to server.\n"
                    "Make sure the Go server (main.go) is running on port 8766 with TLS")
        except Exception as e:
            print(f"❌ Error sending metadata: {e}")
            self.status_label.setText("Connection error")
            if not self._is_closing:
                QMessageBox.warning(self, "Error", f"An error occurred: {str(e)}")

    def start_stream(self):
        """Start the stream with authentication"""
        if self._is_closing:
            return
        
        self.status_label.setText("Starting stream with TLS authentication...")
        
        try:
            # Find the executable
            cpp_executable = self.find_stream_executable()
            
            if not cpp_executable:
                self.status_label.setText("ERROR: C++ executable not found!")
                print(f"[Stream] ERROR: No executable found in stream1 folder or current directory")
                if not self._is_closing:
                    QMessageBox.critical(self, "Error", 
                        "C++ executable not found in stream1 folder.\n"
                        "Please make sure workingcppstream_secure.exe is in the stream1 folder.")
                return
            
            # Get working directory
            working_dir = self.get_working_directory(cpp_executable)
            
            print(f"[Stream] Using executable: {cpp_executable}")
            print(f"[Stream] Working directory: {working_dir}")
            
            # Calculate duration in seconds
            if self.stream_continuous or self.stream_duration <= 0:
                duration_seconds = 999999  # Continuous streaming
                duration_display = "Continuous"
            else:
                duration_seconds = self.stream_duration * 60  # Convert minutes to seconds
                duration_display = f"{self.stream_duration} minutes"
            
            print(f"\n🚀 Starting {cpp_executable} with parameters over TLS:")
            print(f"   🔐 Token: {self.stream_token[:20] if self.stream_token else 'None'}...")
            print(f"   🏠 Room: {self.stream_room}")
            print(f"   🆔 Correlation ID: {self.correlation_id}")
            print(f"   📹 Source: {self.current_source}")
            print(f"   ⏱️ Duration: {duration_display} ({duration_seconds} seconds)")
            print(f"   🔒 TLS: Enabled (SSL_read/SSL_write)")
            
            with QMutexLocker(self._mutex):
                self.stream_worker.process = subprocess.Popen(
                    [cpp_executable],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    bufsize=1,
                    universal_newlines=True,
                    encoding='utf-8',
                    errors='ignore',
                    cwd=working_dir  # Set working directory
                )
            
            # Send initial parameters to C++
            def send_initial_params():
                if self._is_closing:
                    return
                try:
                    time.sleep(0.5)
                    
                    # 1. Send token
                    if self.stream_token:
                        self.stream_worker.process.stdin.write(f"{self.stream_token}\n")
                        self.stream_worker.process.stdin.flush()
                        print(f"[Stream] Sent token: {self.stream_token[:20]}...")
                    else:
                        self.stream_worker.process.stdin.write("\n")
                        self.stream_worker.process.stdin.flush()
                    time.sleep(0.05)
                    
                    # 2. Send room
                    if self.stream_room:
                        self.stream_worker.process.stdin.write(f"{self.stream_room}\n")
                        self.stream_worker.process.stdin.flush()
                        print(f"[Stream] Sent room: {self.stream_room}")
                    else:
                        self.stream_worker.process.stdin.write("\n")
                        self.stream_worker.process.stdin.flush()
                    time.sleep(0.05)
                    
                    # 3. Send correlation ID
                    if self.correlation_id:
                        self.stream_worker.process.stdin.write(f"{self.correlation_id}\n")
                        self.stream_worker.process.stdin.flush()
                        print(f"[Stream] Sent correlation ID: {self.correlation_id}")
                    else:
                        self.stream_worker.process.stdin.write("\n")
                        self.stream_worker.process.stdin.flush()
                    time.sleep(0.05)
                    
                    # 4. Send pre-approved tokens (empty)
                    self.stream_worker.process.stdin.write("\n")
                    self.stream_worker.process.stdin.flush()
                    time.sleep(0.05)
                    
                    # 5. Send duration
                    self.stream_worker.process.stdin.write(f"{duration_seconds}\n")
                    self.stream_worker.process.stdin.flush()
                    print(f"[Stream] Sent duration: {duration_seconds} seconds ({duration_display})")
                    time.sleep(0.1)
                    
                    print(f"[Stream] TLS Authentication complete: Token={self.stream_token[:20] if self.stream_token else 'None'}..., Room={self.stream_room}, Correlation={self.correlation_id}")
                    print(f"[Stream] Stream duration: {duration_display}")
                    
                except Exception as e:
                    print(f"[Stream] Error sending parameters: {e}")
                    self.status_label.setText("Failed to send stream parameters")
            
            # Start parameter sending in a separate thread
            threading.Thread(target=send_initial_params, daemon=True).start()
            
            # Start worker thread
            self.stream_worker.start()
            
            # Update UI state
            self.is_streaming = True
            self.update_button_states()
            
            print(f"\n [Stream] TLS Stream started with {self.current_source}")
            print(f"   📝 Title: {self.stream_title}")
            print(f"   🆔 Correlation ID: {self.correlation_id}")
            print(f"   🏠 Room: {self.stream_room}, Token: {self.stream_token[:20] if self.stream_token else 'None'}...")
            print(f"   ⏱️ Duration: {duration_display}")
            print(f"   🔒 Connection: Encrypted (TLS/SSL)")
            
            # Start timer for auto-stop if not continuous
            if not self.stream_continuous and duration_seconds < 999999:
                QTimer.singleShot(duration_seconds * 1000, self.auto_stop_stream)
            
        except Exception as e:
            print(f"[Stream] Failed to start: {e}")
            self.status_label.setText(f"Failed to start stream: {str(e)[:30]}...")
            self.is_streaming = False
            if not self._is_closing:
                QMessageBox.critical(self, "Error", f"Failed to start stream: {str(e)}")

    def auto_stop_stream(self):
        """Auto-stop stream when duration ends"""
        if self.is_streaming and not self._is_closing:
            print(f"\n⏱️ Stream duration ended. Auto-stopping...")
            self.status_label.setText("Stream duration ended - stopping...")
            self.stop_stream()

    def stop_stream(self):
        """Stop the stream"""
        self.status_label.setText("Stopping stream...")
        
        with QMutexLocker(self._mutex):
            if self.stream_worker.isRunning():
                self.stream_worker.stop()
        
        self.is_streaming = False
        self.update_button_states()
        
        print("[Stream] Stream stopped")
        
        self.correlation_id = None
        self._metadata_sent = False
        
        self.save_settings()
        gc.collect()

    def toggle_source(self):
        """Toggle between Screen and Camera - Camera disabled in this version"""
        # If trying to switch to Camera (from Screen)
        if self.current_source == "Screen":
            # Show message that camera is not supported yet
            self.status_label.show()
            self.status_label.setText("📷 Camera support coming in next version!")
            self.status_label.setStyleSheet("""
                QLabel {
                    color: white;
                    font-size: 12px;
                    background-color: #006994;
                    border-radius: 10px;
                    padding: 5px;
                    margin-top: 5px;
                }
            """)
            # Hide message after 3 seconds
            QTimer.singleShot(3000, lambda: self.status_label.hide() if not self.is_streaming else None)
            # Reset style after hiding
            QTimer.singleShot(3000, lambda: self.status_label.setStyleSheet("""
                QLabel {
                    color: #333333;
                    font-size: 12px;
                    background-color: rgba(255, 255, 255, 0.8);
                    border-radius: 10px;
                    padding: 5px;
                    margin-top: 5px;
                }
            """) if not self.is_streaming else None)
            return
        
        # If currently on Camera (should not happen), allow switching back to Screen
        if not self.is_streaming:
            self.current_source = "Screen"
            self.update_button_states()
            self.status_label.show()
            self.status_label.setText(f"Source: {self.current_source}")
            QTimer.singleShot(2000, lambda: self.status_label.hide() if not self.is_streaming else None)
            return
        
        # If streaming, only allow switching to Screen (Camera is disabled)
        if self.current_source == "Camera":
            command = "SWITCH_TO_SCREEN"
            self.stream_worker.send_command(command)
            self.status_label.show()
            self.status_label.setText("Switching to Screen...")

    def toggle_video(self):
        """Toggle video on/off"""
        if not self.is_streaming:
            self.video_enabled = not self.video_enabled
            self.update_button_states()
            self.status_label.show()
            self.status_label.setText(f"Video {'enabled' if self.video_enabled else 'disabled'}")
            QTimer.singleShot(2000, lambda: self.status_label.hide() if not self.is_streaming else None)
            return
        
        # If streaming, send command to engine
        command = "UNMUTE_VIDEO" if not self.video_enabled else "MUTE_VIDEO"
        self.stream_worker.send_command(command)
        self.video_enabled = not self.video_enabled
        self.update_button_states()
        
        self.status_label.show()
        status = "enabled" if self.video_enabled else "disabled"
        self.status_label.setText(f"Video {status}")

    def toggle_audio(self):
        """Toggle audio on/off"""
        if not self.is_streaming:
            self.audio_enabled = not self.audio_enabled
            self.update_button_states()
            self.status_label.show()
            self.status_label.setText(f"Audio {'enabled' if self.audio_enabled else 'disabled'}")
            QTimer.singleShot(2000, lambda: self.status_label.hide() if not self.is_streaming else None)
            return
        
        # If streaming, send command to engine
        command = "UNMUTE_AUDIO" if not self.audio_enabled else "MUTE_AUDIO"
        self.stream_worker.send_command(command)
        self.audio_enabled = not self.audio_enabled
        self.update_button_states()
        
        self.status_label.show()
        status = "enabled" if self.audio_enabled else "disabled"
        self.status_label.setText(f"Audio {status}")

    def handle_status_update(self, status):
        """Handle status updates from C++"""
        if "STREAM_STARTED" in status:
            print("[Stream] C++ confirmed stream started")
            self.status_label.setText(f"Streaming: {self.stream_title}")
        elif "VIDEO_MUTED" in status:
            self.video_enabled = False
            self.update_button_states()
            print("[Stream] Video muted")
        elif "VIDEO_UNMUTED" in status:
            self.video_enabled = True
            self.update_button_states()
            print("[Stream] Video unmuted")
        elif "AUDIO_MUTED" in status:
            self.audio_enabled = False
            self.update_button_states()
            print("[Stream] Audio muted")
        elif "AUDIO_UNMUTED" in status:
            self.audio_enabled = True
            self.update_button_states()
            print("[Stream] Audio unmuted")
        elif "SWITCHED_TO_" in status:
            self.current_source = "Screen" if "SCREEN" in status else "Camera"
            self.update_button_states()
            self.status_label.setText(f"Switched to {self.current_source}")
            print(f"[Stream] Switched to {self.current_source}")
        elif "Connected to streaming server" in status:
            print(f"[Stream] Connected to server with room={self.stream_room}, token={self.stream_token[:20] if self.stream_token else 'None'}...")
        elif "TLS connection established" in status:
            print(f"[Stream] 🔐 TLS encrypted connection established!")
        elif "🔐 Auth" in status:
            print(f"[Stream] {status}")
        elif "🆔 Read correlation ID" in status:
            print(f"[Stream] C++ confirmed correlation ID: {self.correlation_id}")
        elif "💓 Keep-alive received" in status:
            # Ignore keep-alive messages
            pass

    def handle_switch_complete(self, success, source):
        """Handle switch completion"""
        if success:
            self.current_source = "Screen" if "SCREEN" in source else "Camera"
            self.update_button_states()
            self.status_label.setText(f"Switched to {self.current_source}")
            print(f"[Stream] Switch completed to {self.current_source}")
        else:
            self.status_label.setText("Switch failed")
            print("[Stream] Switch failed")

    def load_settings(self):
        """Load saved settings using proper path"""
        settings_path = get_settings_path("stream_settings.json")
        try:
            with open(settings_path, "r") as f:
                settings = json.load(f)
                self.current_source = settings.get("source", "Screen")
                self.video_enabled = settings.get("video_enabled", True)
                self.audio_enabled = settings.get("audio_enabled", True)
                self.update_button_states()
                print(f" [streamer] Settings loaded from {settings_path}")
        except FileNotFoundError:
            self.current_source = "Screen"  # Default to Screen
            print(f"ℹ️ [streamer] No settings file found, using defaults")
        except Exception as e:
            print(f"⚠️ [streamer] Error loading settings: {e}")

    def save_settings(self):
        """Save current settings using proper path"""
        settings = {
            "source": self.current_source,
            "video_enabled": self.video_enabled,
            "audio_enabled": self.audio_enabled
        }
        settings_path = get_settings_path("stream_settings.json")
        try:
            with open(settings_path, "w") as f:
                json.dump(settings, f)
            print(f" [streamer] Settings saved to {settings_path}")
        except Exception as e:
            print(f"⚠️ [streamer] Error saving settings: {e}")

    def closeEvent(self, event):
        """Clean shutdown"""
        self._is_closing = True
        logger.info("Closing VideoWindow")
        
        if self.is_streaming:
            self.stop_stream()
        
        with QMutexLocker(self._mutex):
            if self.stream_worker.isRunning():
                self.stream_worker.stop()
        
        self.save_settings()
        gc.collect()
        event.accept()


# ============================================================================
# MAIN FUNCTION - Can be called standalone or imported
# ============================================================================

def run_streamer():
    """Function to run the streamer application (can be called from main app)"""
    logger.info("=" * 50)
    logger.info("Starting Stream Application with Advanced UI")
    logger.info("=" * 50)
    
    # Validate token and room before starting
    if not STREAM_TOKEN or not STREAM_ROOM:
        print("\n❌ ERROR: Cannot start streamer. No valid token or room found in token_manager!")
        print("   Please log in first through the main application.")
        print("   The token_manager should have valid credentials before launching streamer.\n")
        return False
    
    # Check if token is authenticated
    if not is_authenticated():
        print("\n❌ ERROR: Token is not authenticated or has expired!")
        print("   Please log in again through the main application.\n")
        return False
    
    # Print authentication banner
    print("=" * 60)
    print("  TEACHER STREAMING APP - ADVANCED UI")
    print("=" * 60)
    print(f"  🔐 Token: {STREAM_TOKEN[:20] if STREAM_TOKEN else 'None'}...")
    print(f"  🏠 Room: {STREAM_ROOM}")
    print(f"  📹 Stream ID: {STREAM_ID}")
    print(f"  🌐 Server URL: {SERVER_URL}")
    print(f"  🔒 TLS: Enabled")
    
    # Show user info
    user_data = get_user_data()
    if user_data:
        username = user_data.get('username') or user_data.get('display_name', 'Unknown')
        print(f"  👤 User: {username}")
    
    print("=" * 60)
    print("  Make sure Go server is running with TLS:")
    print("  go run main.go")
    print("=" * 60)
    print()
    
    return True


def main():
    """Standalone main function"""
    if not run_streamer():
        input("Press Enter to exit...")
        sys.exit(1)
    
    try:
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        logger.debug("QApplication created and style set")

        window = VideoWindow()
        window.show()
        logger.info("Main window displayed")
        
        return app.exec()
        
    except Exception as e:
        logger.critical(f"Fatal error in main: {e}")
        logger.critical(traceback.format_exc())
        return 1


# Allow this module to be imported without running main
if __name__ == "__main__":
    sys.exit(main())