# main.py - Complete merged whiteboard with Wrapper class
# ====================================================================
# Merged Whiteboard Application - All-in-One File
# Includes: DrawingApp, TokenManager, all widgets, tools, and utilities
# ====================================================================

import sys
import os
import json
import logging
import traceback
import math
import requests
import urllib3
from requests.packages.urllib3.exceptions import InsecureRequestWarning
import time
import hashlib
import re
import urllib.parse
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
import warnings
import pandas as pd
import numpy as np

# Qt imports
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QWidget, QMessageBox,
    QColorDialog, QInputDialog, QFileDialog, QDialog,
    QTextEdit, QHBoxLayout, QLabel, QSlider, QDialogButtonBox,
    QMenu, QPushButton, QWidgetAction, QFontDialog, QGraphicsDropShadowEffect,
    QProgressBar, QLineEdit, QComboBox, QSpinBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QScrollArea, QFrame, QCheckBox,
    QSizePolicy, QFormLayout, QButtonGroup
)
from PySide6.QtGui import (
    QPainter, QPen, QColor, QFont, QFontMetrics, QPainterPath,
    QPolygonF, QPixmap, QImage, QCursor, QIcon, QAction, QBrush,
    QLinearGradient, QConicalGradient, QRadialGradient,
    QIntValidator, QMovie, QTransform,QActionGroup
)
from PySide6.QtCore import (
    Qt, QPointF, QRectF, QSize, QTimer, QPoint, QThread, Signal,
    QPropertyAnimation, QEasingCurve, QUrl, QRect, QObject,
    QRunnable, QThreadPool, Slot, QMetaObject
)
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
from PySide6.QtSvg import QSvgRenderer

# Matplotlib setup
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# Disable SSL warnings globally
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

# ====================================================================
# 1. CONSTANTS (from utils/constants.py)
# ====================================================================

# Server URLs
SERVER_URL = 'https://localhost:5000'
SEARCH_SERVER_URL = 'https://127.0.0.1:8000'
LESSON_SERVER_URL = 'https://localhost:5000'

# SSL verification
VERIFY_SSL = False

# AI API settings (replace with your key)
AI_API_KEY = 'YOUR_API_KEY_HERE'
AI_API_URL = 'https://open.bigmodel.cn/api/paas/v4/chat/completions'
AI_MODEL = 'glm-4-flash'
AI_MAX_TOKENS = 1000
AI_TEMPERATURE = 0.8
AI_TIMEOUT = 45
AI_TOP_P = 0.9
AI_FREQUENCY_PENALTY = 0.3
AI_PRESENCE_PENALTY = 0.3

# Rate limiting
MAX_REQUESTS_PER_MINUTE = 10
MAX_REQUESTS_PER_HOUR = 50
MAX_HISTORY_SIZE = 100

# Upload config
ALLOWED_EXTENSIONS = ['png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff', 'webp']
MAX_FILE_SIZE = 16 * 1024 * 1024
UPLOAD_BASE_DIR = './server_storage'
WHITEBOARD_META_DIR = './whiteboard_metadata'

# Storage paths
TEMP_DIR = None
LESSON_IMAGES_DIR = 'lesson_images'
DOWNLOADED_IMAGES_DIR = 'downloaded_images'
GRAPHS_DIR = 'graphs'
SAVES_DIR = 'saves'
LOGS_DIR = 'logs'

# Application settings
APP_NAME = 'Professional Whiteboard with AI Features'
APP_VERSION = '2.0.0'
AUTO_SAVE_INTERVAL = 30000
STATE_FILE = 'drawing_state.json'

# Drawing defaults
DEFAULT_PEN_COLOR = '#4A90E2'
DEFAULT_PEN_WIDTH = 3
DEFAULT_FONT_FAMILY = 'Arial'
DEFAULT_FONT_SIZE = 12
DEFAULT_ERASER_WIDTH = 20

# Image quality presets
IMAGE_QUALITY_PRESETS = {
    'low': {'graph_dpi': 100, 'save_quality': 70, 'display_scaling': 'FastTransformation', 'preserve_aspect_ratio': False},
    'medium': {'graph_dpi': 150, 'save_quality': 85, 'display_scaling': 'SmoothTransformation', 'preserve_aspect_ratio': True},
    'high': {'graph_dpi': 150, 'save_quality': 95, 'display_scaling': 'SmoothTransformation', 'preserve_aspect_ratio': True}
}
DEFAULT_IMAGE_QUALITY = 'high'
MAX_IMAGE_DISPLAY_WIDTH = 600
MAX_IMAGE_DISPLAY_HEIGHT = 600

# Canvas settings
DEFAULT_WINDOW_WIDTH = 1200
DEFAULT_WINDOW_HEIGHT = 800
CANVAS_BACKGROUND_COLOR = '#ffffff'
CANVAS_GRID_COLOR = '#f0f0f0'

# Tool settings
TOOLS = {'pen':0, 'rectangle':1, 'circle':2, 'line':3, 'arrow':4, 'text':5, 'eraser':6, 'triangle':7, 'image':4}
SHAPE_TOOLS = ['rectangle', 'circle', 'line', 'arrow', 'triangle']

# Cursor icons
CURSOR_ICONS = {
    'pen': 'icons/pen.png', 'rectangle': 'icons/shapes.png', 'circle': 'icons/shapes.png',
    'line': 'icons/shapes.png', 'arrow': 'icons/shapes.png', 'triangle': 'icons/shapes.png',
    'text': 'icons/text.png', 'eraser': 'icons/eraser.png', 'image': 'icons/addimg.png',
    'default': 'icons/mouse.png', 'move': 'icons/mouse.png', 'resize': 'icons/mouse.png'
}


# Base dir supports running from source and from a frozen bundle (PyInstaller/Nuitka)
BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))

# Use a per-user application data directory so packaged apps can write files
APP_DATA_DIR = os.path.join(os.path.expanduser("~"), ".teacher")
try:
    os.makedirs(APP_DATA_DIR, exist_ok=True)
except Exception:
    # Fallback to module directory if we cannot create the user folder
    APP_DATA_DIR = BASE_DIR

# File paths (use app data dir)
TOKEN_FILE = os.path.join(APP_DATA_DIR, "token.txt")
USER_DATA_FILE = os.path.join(APP_DATA_DIR, "user_data.json")



DEFAULT_ROOM = 'room1'
TOKEN_EXPIRY_HOURS = 24

# Lesson generation
MAX_LESSON_NAME_WORDS = 6
MIN_LESSON_NAME_LENGTH = 2
LESSON_RESPONSE_PATTERNS = {
    'explanation_start': 'EXPLANATION:',
    'summary_start': 'SUMMARY:',
    'topics_start': 'IMAGE_TOPICS:',
    'topics_separator': '|'
}
MAX_IMAGE_TOPICS = 3

# Search settings
DEFAULT_SEARCH_PER_PAGE = 8
MAX_SEARCH_PER_PAGE = 20
MIN_SEARCH_PER_PAGE = 1
SEARCH_TIMEOUT = 30
BING_SEARCH_URL = 'https://cn.bing.com/images/search'

# Graph settings
DEFAULT_GRAPH_CHART_TYPE = 'Line'
DEFAULT_GRAPH_TITLE = 'Chart'
DEFAULT_GRAPH_X_LABEL = 'X-Axis'
DEFAULT_GRAPH_Y_LABEL = 'Y-Axis'
GRAPH_DPI = 150
GRAPH_FIGURE_WIDTH = 10
GRAPH_FIGURE_HEIGHT = 6
GRAPH_COLORS = ['#4A90E2', '#FF6B9D', '#FFD6E5', '#7B68EE', '#2ECC71', '#F39C12', '#E74C3C', '#9B59B6', '#1ABC9C', '#34495E']

# UI sizes
AI_LESSON_DIALOG_WIDTH = 330
AI_LESSON_DIALOG_HEIGHT = 450
IMAGE_SEARCH_DIALOG_WIDTH = 800
IMAGE_SEARCH_DIALOG_HEIGHT = 500
GRAPH_DIALOG_WIDTH = 860
GRAPH_DIALOG_HEIGHT = 560
FLOATING_TOOLBAR_WIDTH = 390
FLOATING_TOOLBAR_HEIGHT = 50
MODERN_TOOLBAR_HEIGHT = 50
UPLOAD_OVERLAY_WIDTH = 400
UPLOAD_OVERLAY_HEIGHT = 600

# Movement settings
MOVE_AMOUNT = 10
MOVE_BUTTON_SIZE = 30
MIN_OBJECT_SIZE = 10
RESIZE_HANDLE_SIZE = 10
RESIZE_FACTOR = 1.1
SHRINK_FACTOR = 0.9
MIN_SCALE = 0.5
MAX_SCALE = 5.0
MIN_FONT_SIZE = 6
MAX_FONT_SIZE = 100

# Color palettes
DEFAULT_COLORS = ['#000000','#FF0000','#00FF00','#0000FF','#FFFF00','#FF00FF','#00FFFF','#FF6B9D','#4A90E2','#2ECC71','#F39C12','#E74C3C','#9B59B6','#1ABC9C','#34495E']
UI_PRIMARY_COLOR = '#4A90E2'
UI_SECONDARY_COLOR = '#FF6B9D'
UI_SUCCESS_COLOR = '#2ECC71'
UI_WARNING_COLOR = '#F39C12'
UI_ERROR_COLOR = '#E74C3C'
UI_BACKGROUND_COLOR = '#FFFFFF'
UI_TEXT_COLOR = '#2C3E50'
UI_LIGHT_BG = '#F8F9FA'

# ====================================================================
# 2. HELPER FUNCTIONS (from utils/helpers.py)
# ====================================================================

def find_icon_file(name: str):
    base = name.lower().strip()
    base = ''.join(c if c.isalnum() or c in ('_', '-') else '_' for c in base)
    project_root = os.path.dirname(os.path.abspath(__file__))
    possible_dirs = [
        project_root,
        os.path.join(project_root, 'images'),
        os.path.join(project_root, 'icons'),
        os.path.join(project_root, 'downloaded_images'),
        os.path.join(project_root, 'lesson_images'),
        os.path.join(project_root, 'widgets'),
        os.path.join(project_root, 'tools'),
        os.path.join(project_root, 'utils'),
    ]
    names_to_try = [base, base.replace(' ', '_'), base.replace('-', '_')]
    for d in possible_dirs:
        for n in names_to_try:
            for ext in ['.png', '.jpg', '.jpeg']:
                p = os.path.join(d, f"{n}{ext}")
                if os.path.exists(p):
                    return p
    return None

def setup_logging():
    logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s',
                        filename='drawing_app.log', filemode='w')
    os.environ["QT_LOGGING_RULES"] = "*.debug=false;qt.gui.icc=false"
    return logging.getLogger(__name__)

def create_directories():
    for d in ['images', 'icons', 'downloaded_images', 'lesson_images', 'graphs', 'saves']:
        os.makedirs(d, exist_ok=True)

def get_relative_path(path):
    project_root = os.path.dirname(os.path.abspath(__file__))
    return os.path.relpath(path, project_root)

# ====================================================================
# 3. SVG ICON HELPERS (for widgets)
# ====================================================================

def svg_to_qicon(svg_str, size=18):
    renderer = QSvgRenderer(bytearray(svg_str, encoding='utf-8'))
    image = QImage(size, size, QImage.Format_ARGB32)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    renderer.render(painter)
    painter.end()
    return QIcon(QPixmap.fromImage(image))

def svg_to_qimage(svg_str):
    renderer = QSvgRenderer(bytearray(svg_str, encoding='utf-8'))
    image = QImage(24, 24, QImage.Format_ARGB32)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    renderer.render(painter)
    painter.end()
    return image

# ====================================================================
# 4. TOKEN MANAGER (from token_manager.py)
# ====================================================================

class TokenManager:
    _instance = None
    _token: Optional[str] = None
    _user_data: Optional[Dict[str, Any]] = None
    _username: Optional[str] = None
    _user_id: Optional[str] = None
    _current_room: Optional[str] = None
    _available_rooms: List[str] = []
    _token_file: Optional[str] = None
    _user_data_file: Optional[str] = None
    _account_dir: Optional[str] = None
    _token_expiry: Optional[datetime] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            base_dir = os.path.dirname(os.path.abspath(__file__))
            cls._account_dir = os.path.join(base_dir, "account")
            cls._token_file = os.path.join(cls._account_dir, "token.txt")
            cls._user_data_file = os.path.join(cls._account_dir, "user_data.json")
            cls._load_from_files()
            cls._set_default_room()
        return cls._instance

    @classmethod
    def _load_from_files(cls):
        try:
            if cls._user_data_file and os.path.exists(cls._user_data_file):
                with open(cls._user_data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    cls._user_data = data.get('user_data')
                    cls._username = data.get('username')
                    cls._user_id = data.get('user_id')
                    cls._current_room = data.get('current_room', 'room1')
                    cls._available_rooms = data.get('available_rooms', ['room1'])
                    expiry_str = data.get('token_expiry')
                    if expiry_str:
                        try:
                            cls._token_expiry = datetime.fromisoformat(expiry_str)
                        except:
                            cls._token_expiry = None
            if cls._token_file and os.path.exists(cls._token_file):
                with open(cls._token_file, 'r', encoding='utf-8') as f:
                    cls._token = f.read().strip()
        except Exception:
            pass

    @classmethod
    def _set_default_room(cls):
        if not cls._current_room:
            cls._current_room = 'room1'
        if not cls._available_rooms:
            cls._available_rooms = ['room1']

    @classmethod
    def _save_to_files(cls):
        try:
            os.makedirs(cls._account_dir, exist_ok=True)
            if cls._token_file and cls._token:
                with open(cls._token_file, 'w', encoding='utf-8') as f:
                    f.write(cls._token)
            if cls._user_data_file:
                data = {
                    'user_data': cls._user_data,
                    'username': cls._username,
                    'user_id': cls._user_id,
                    'current_room': cls._current_room,
                    'available_rooms': cls._available_rooms,
                    'token_expiry': cls._token_expiry.isoformat() if cls._token_expiry else None,
                    'saved_at': datetime.now().isoformat()
                }
                with open(cls._user_data_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    @classmethod
    def set_token(cls, token: str, user_data: Dict[str, Any] = None, username: str = None):
        cls._token = token
        cls._user_data = user_data
        if username:
            cls._username = username
        elif user_data:
            cls._username = (user_data.get('username') or user_data.get('display_name') or
                             user_data.get('first_name') or user_data.get('email', '').split('@')[0] or 'user')
        if user_data:
            cls._user_id = user_data.get('id')
            if 'joined_rooms' in user_data:
                joined = user_data.get('joined_rooms', [])
                if joined and isinstance(joined, list):
                    cls._available_rooms = joined
                    cls._current_room = joined[0] if joined else 'room1'
        cls._token_expiry = datetime.now() + timedelta(hours=24)
        cls._save_to_files()

    @classmethod
    def get_token(cls) -> Optional[str]:
        if cls._token_expiry and datetime.now() > cls._token_expiry:
            return None
        return cls._token

    @classmethod
    def get_user_data(cls) -> Optional[Dict[str, Any]]:
        return cls._user_data

    @classmethod
    def get_user_id(cls) -> Optional[str]:
        return cls._user_id

    @classmethod
    def get_username(cls) -> Optional[str]:
        return cls._username

    @classmethod
    def get_current_room(cls) -> str:
        return cls._current_room or 'room1'

    @classmethod
    def set_current_room(cls, room: str):
        if room in cls._available_rooms:
            cls._current_room = room
            cls._save_to_files()
        else:
            cls.add_room(room)
            cls._current_room = room

    @classmethod
    def get_available_rooms(cls) -> List[str]:
        return cls._available_rooms or ['room1']

    @classmethod
    def set_available_rooms(cls, rooms: List[str]):
        cls._available_rooms = rooms
        if cls._current_room not in rooms and rooms:
            cls._current_room = rooms[0]
        cls._save_to_files()

    @classmethod
    def add_room(cls, room: str):
        if room not in cls._available_rooms:
            cls._available_rooms.append(room)
            cls._save_to_files()

    @classmethod
    def remove_room(cls, room: str):
        if room in cls._available_rooms and len(cls._available_rooms) > 1:
            cls._available_rooms.remove(room)
            if cls._current_room == room:
                cls._current_room = cls._available_rooms[0]
            cls._save_to_files()

    @classmethod
    def get_auth_headers(cls) -> Dict[str, str]:
        token = cls.get_token()
        headers = {'Content-Type': 'application/json'}
        if token:
            headers['Authorization'] = f'Bearer {token}'
        if cls.get_user_id():
            headers['X-User-ID'] = cls.get_user_id()
        if cls.get_username():
            headers['X-Username'] = cls.get_username()
        if cls.get_current_room():
            headers['X-Room'] = cls.get_current_room()
        return headers

    @classmethod
    def clear(cls):
        cls._token = None
        cls._user_data = None
        cls._username = None
        cls._user_id = None
        cls._current_room = 'room1'
        cls._available_rooms = ['room1']
        cls._token_expiry = None
        try:
            if cls._token_file and os.path.exists(cls._token_file):
                os.remove(cls._token_file)
            if cls._user_data_file and os.path.exists(cls._user_data_file):
                os.remove(cls._user_data_file)
        except Exception:
            pass

    @classmethod
    def is_authenticated(cls) -> bool:
        token = cls.get_token()
        return token is not None and (cls._token_expiry is None or datetime.now() <= cls._token_expiry)

    @classmethod
    def get_token_info(cls) -> Dict[str, Any]:
        return {
            'has_token': cls._token is not None,
            'username': cls._username,
            'user_id': cls._user_id,
            'current_room': cls._current_room,
            'available_rooms': cls._available_rooms,
            'token_expiry': cls._token_expiry.isoformat() if cls._token_expiry else None,
            'is_valid': cls.is_authenticated()
        }

    @classmethod
    def update_user_data(cls, user_data: Dict[str, Any]):
        cls._user_data = user_data
        if user_data:
            new_username = user_data.get('username') or user_data.get('display_name') or user_data.get('first_name')
            if new_username:
                cls._username = new_username
            if 'id' in user_data:
                cls._user_id = user_data.get('id')
            if 'joined_rooms' in user_data:
                joined = user_data.get('joined_rooms', [])
                if joined and isinstance(joined, list):
                    cls._available_rooms = joined
                    if cls._current_room not in joined and joined:
                        cls._current_room = joined[0]
        cls._save_to_files()

    @classmethod
    def sync_with_server(cls, api_base_url: str = "https://localhost:8443") -> bool:
        return True

    @classmethod
    def sync_if_needed(cls, api_base_url: str = "https://localhost:8443") -> bool:
        return True

# Lazy singleton for TokenManager ------------------------------------------------
_token_manager_instance = None

def get_token_manager():
    """Return a singleton TokenManager instance, creating it on first use."""
    global _token_manager_instance
    if _token_manager_instance is None:
        try:
            _token_manager_instance = TokenManager()
        except Exception as e:
            print(f"[Whiteboard TokenManager] Failed to initialize: {e}")
            _token_manager_instance = None
    return _token_manager_instance

class _LazyTokenManagerProxy:
    """Proxy object that lazily initializes the real TokenManager on first attribute access."""
    def __getattr__(self, name):
        mgr = get_token_manager()
        if mgr is None:
            raise AttributeError(f"TokenManager is not available (tried to access {name})")
        return getattr(mgr, name)

# Backwards compatible symbol used by the rest of the app
token_manager = _LazyTokenManagerProxy()

# Helper functions that forward to the real manager (safe if token_manager is a proxy)
def get_token():
    try:
        return token_manager.get_token()
    except AttributeError:
        return None

def get_username():
    try:
        return token_manager.get_username()
    except AttributeError:
        return None

def get_user_id():
    try:
        return token_manager.get_user_id()
    except AttributeError:
        return None

def get_current_room():
    try:
        return token_manager.get_current_room()
    except AttributeError:
        return None

def get_auth_headers():
    try:
        return token_manager.get_auth_headers()
    except AttributeError:
        return {}

def is_authenticated():
    try:
        return token_manager.is_authenticated()
    except AttributeError:
        return False

def set_token(token, user_data=None, username=None):
    mgr = get_token_manager()
    if mgr:
        return mgr.set_token(token, user_data, username)
    return False

def clear_token():
    mgr = get_token_manager()
    if mgr:
        return mgr.clear()
    return False

def update_user_data(user_data):
    mgr = get_token_manager()
    if mgr:
        return mgr.update_user_data(user_data)
    return False

def set_current_room(room):
    mgr = get_token_manager()
    if mgr:
        return mgr.set_current_room(room)
    return False

def get_available_rooms():
    try:
        return token_manager.get_available_rooms()
    except AttributeError:
        return []

def get_user_data():
    try:
        return token_manager.get_user_data()
    except AttributeError:
        return None

def get_token_info():
    try:
        return token_manager.get_token_info()
    except AttributeError:
        return {}
# ====================================================================
# 5. DRAWING TOOLS (from tools/drawing_tools.py)
# ====================================================================

class DrawingTools:
    @staticmethod
    def draw_path(painter, path_data):
        painter.setPen(QPen(QColor(path_data["color"]), path_data["width"],
                          Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        if len(path_data["points"]) < 2:
            return
        path = QPainterPath()
        path.moveTo(QPointF(path_data["points"][0]["x"], path_data["points"][0]["y"]))
        for point in path_data["points"][1:]:
            path.lineTo(QPointF(point["x"], point["y"]))
        painter.drawPath(path)

    @staticmethod
    def draw_cached_path(painter, path_data):
        DrawingTools.draw_path(painter, path_data)

    @staticmethod
    def draw_shape(painter, shape_data):
        painter.setPen(QPen(QColor(shape_data["color"]), shape_data["width"],
                          Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        start_x = shape_data["start"]["x"]
        start_y = shape_data["start"]["y"]
        end_x = shape_data["end"]["x"]
        end_y = shape_data["end"]["y"]
        if shape_data["type"] == "rectangle":
            rect = QRectF(min(start_x,end_x), min(start_y,end_y), abs(end_x-start_x), abs(end_y-start_y))
            painter.drawRect(rect)
        elif shape_data["type"] == "circle":
            radius = math.hypot(end_x-start_x, end_y-start_y)
            painter.drawEllipse(QPointF(start_x,start_y), radius, radius)
        elif shape_data["type"] == "line":
            painter.drawLine(QPointF(start_x,start_y), QPointF(end_x,end_y))
        elif shape_data["type"] == "arrow":
            painter.drawLine(QPointF(start_x,start_y), QPointF(end_x,end_y))
            angle = math.atan2(end_y-start_y, end_x-start_x)
            arrow_size = 10
            p1 = QPointF(end_x - arrow_size*math.cos(angle-math.pi/6),
                         end_y - arrow_size*math.sin(angle-math.pi/6))
            p2 = QPointF(end_x - arrow_size*math.cos(angle+math.pi/6),
                         end_y - arrow_size*math.sin(angle+math.pi/6))
            arrow_head = QPolygonF([QPointF(end_x,end_y), p1, p2])
            painter.drawPolygon(arrow_head)
        elif shape_data["type"] == "triangle":
            cx = (start_x+end_x)/2
            cy = (start_y+end_y)/2
            triangle = QPolygonF([QPointF(cx,start_y), QPointF(start_x,end_y), QPointF(end_x,end_y)])
            painter.drawPolygon(triangle)

    @staticmethod
    def draw_text(painter, text_data):
        font = QFont(text_data.get("font", "Arial"), text_data.get("size",12) * text_data.get("scale",1.0))
        painter.setFont(font)
        painter.setPen(QColor(text_data["color"]))
        painter.drawText(QPointF(text_data["position"]["x"], text_data["position"]["y"]), text_data["text"])

    @staticmethod
    def draw_image(painter, image_data, show_frame=False):
        try:
            pixmap = image_data.get("original_pixmap")
            if pixmap is None:
                pixmap = QPixmap()
                if not pixmap.load(image_data["file_path"]):
                    return
            if not pixmap.isNull():
                painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
                painter.setRenderHint(QPainter.Antialiasing, True)
                target_size = QSize(int(image_data["size"]["width"]), int(image_data["size"]["height"]))
                scaled = pixmap.scaled(target_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                x = image_data["position"]["x"]
                y = image_data["position"]["y"]
                if pixmap.width()/pixmap.height() != target_size.width()/target_size.height():
                    x += (target_size.width() - scaled.width())/2
                    y += (target_size.height() - scaled.height())/2
                painter.drawPixmap(QPointF(x,y), scaled)
                if show_frame:
                    painter.setPen(QPen(Qt.red,2))
                    painter.drawRect(x,y,scaled.width(),scaled.height())
        except Exception:
            pass

    @staticmethod
    def ensure_image_data_structure(image_item):
        if "data" not in image_item:
            return image_item
        data = image_item["data"]
        if "original_pixmap" not in data or data["original_pixmap"] is None:
            if "file_path" in data and os.path.exists(data["file_path"]):
                pixmap = QPixmap(data["file_path"])
                if not pixmap.isNull():
                    data["original_pixmap"] = pixmap
                    data["original_size"] = data.get("original_size", {"width": pixmap.width(), "height": pixmap.height()})
        if "original_aspect" not in data:
            w = data.get("original_size", {}).get("width", 1)
            h = data.get("original_size", {}).get("height", 1)
            data["original_aspect"] = w/h if h>0 else 1.0
        if "quality" not in data:
            data["quality"] = "high"
        return image_item

# ====================================================================
# 6. NETWORK TOOLS (from tools/network_tools.py)
# ====================================================================

class NetworkManager:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.manager = QNetworkAccessManager()
        return cls._instance
    def get_manager(self): return self.manager

class ImageDownloader:
    def __init__(self):
        self.network_manager = NetworkManager().get_manager()
        self.logger = logging.getLogger(__name__)

    def download_image(self, url, callback):
        request = QNetworkRequest(QUrl(url))
        request.setRawHeader(b'User-Agent', b'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        reply = self.network_manager.get(request)
        reply.finished.connect(lambda: self._handle_download_finished(reply, callback))

    def _handle_download_finished(self, reply, callback):
        try:
            if reply.error() == QNetworkReply.NoError:
                data = reply.readAll()
                pixmap = QPixmap()
                if pixmap.loadFromData(data):
                    callback(pixmap, True, "")
                else:
                    callback(None, False, "Invalid image data")
            else:
                callback(None, False, reply.errorString())
        except RuntimeError:
            callback(None, False, "Object deleted")
        finally:
            reply.deleteLater()

class ImageSearchThread(QThread):
    search_finished = Signal(list, bool, str)
    progress_updated = Signal(int)

    def __init__(self, query, per_page, search_server_url=None):
        super().__init__()
        self.query = query
        self.per_page = per_page
        self.search_server_url = (search_server_url or SEARCH_SERVER_URL).rstrip('/')
        self.logger = logging.getLogger(__name__)
        self.session = requests.Session()
        self.session.verify = VERIFY_SSL
        self.session.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})

    def run(self):
        try:
            self.logger.info(f"Searching images: '{self.query}'")
            encoded = urllib.parse.quote(self.query)
            url = f"{self.search_server_url}/search/{encoded}?per_page={self.per_page}"
            self.progress_updated.emit(30)
            response = self.session.get(url, timeout=30)
            self.progress_updated.emit(70)
            if response.status_code == 200:
                data = response.json()
                results = data.get('results', [])
                self.search_finished.emit(results, True, f"Found {len(results)} images")
            else:
                self.search_finished.emit([], False, f"Server error: {response.status_code}")
        except requests.exceptions.SSLError as e:
            self.search_finished.emit([], False, f"SSL Error: {str(e)}")
        except requests.exceptions.ConnectionError:
            self.search_finished.emit([], False, "Connection error - Is search server running?")
        except Exception as e:
            self.search_finished.emit([], False, f"Search error: {str(e)}")

class AILessonGenerator(QThread):
    lesson_generated = Signal(str, str, list, bool, str)

    def __init__(self, lesson_name, server_url=None):
        super().__init__()
        self.lesson_name = lesson_name
        self.server_url = (server_url or LESSON_SERVER_URL).rstrip('/')
        self.logger = logging.getLogger(__name__)
        self.session = requests.Session()
        self.session.verify = VERIFY_SSL

    def run(self):
        try:
            self.logger.info(f"Generating AI lesson: '{self.lesson_name}'")
            data = {"lesson_name": self.lesson_name}
            headers = {}
            if is_authenticated():
                headers = get_auth_headers()
            url = f"{self.server_url}/generate_lesson"
            response = self.session.post(url, json=data, headers=headers, timeout=AI_TIMEOUT)
            if response.status_code == 200:
                result = response.json()
                explanation = result.get('explanation', '')
                summary = result.get('summary', '')
                image_topics = result.get('image_topics', [])
                self.lesson_generated.emit(explanation, summary, image_topics, True, "Success")
            else:
                self.lesson_generated.emit("", "", [], False, f"Server error: {response.status_code}")
        except Exception as e:
            self.lesson_generated.emit("", "", [], False, f"Error: {str(e)}")

# ====================================================================
# 7. WIDGETS (from widgets/canvas.py)
# ====================================================================

class CanvasWidget(QWidget):
    def __init__(self, parent, drawing_app):
        super().__init__(parent)
        self.drawing_app = drawing_app
        self.setContentsMargins(0,0,0,0)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")

    def show_context_menu(self, pos):
        pos_in_parent = self.mapToParent(pos)
        for item in reversed(self.drawing_app.paths):
            if item["type"] == "text":
                font = QFont(item["data"].get("font","Arial"),
                             item["data"].get("size",12)*item["data"].get("scale",1.0))
                metrics = QFontMetrics(font)
                text_rect = QRectF(item["data"]["position"]["x"],
                                   item["data"]["position"]["y"] - metrics.height(),
                                   metrics.horizontalAdvance(item["data"]["text"]),
                                   metrics.height())
                if text_rect.contains(pos_in_parent):
                    self.drawing_app.show_text_context_menu(item, self.mapToGlobal(pos))
                    return
        for item in reversed(self.drawing_app.paths):
            if item["type"] == "image":
                img_rect = QRectF(item["data"]["position"]["x"], item["data"]["position"]["y"],
                                  item["data"]["size"]["width"], item["data"]["size"]["height"])
                if img_rect.contains(pos_in_parent):
                    self.drawing_app.show_image_context_menu(item, self.mapToGlobal(pos))
                    return

    def paintEvent(self, event):
        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.Antialiasing, True)
            painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
            painter.setRenderHint(QPainter.TextAntialiasing, True)
            radius = 20
            clip_path = QPainterPath()
            clip_path.addRoundedRect(QRectF(0,0,self.width(),self.height()), radius, radius)
            painter.setClipPath(clip_path)
            # Draw grid
            painter.setPen(QPen(QColor(200,200,200,100),1))
            for x in range(0,self.width(),50):
                painter.drawLine(x,0,x,self.height())
            for y in range(0,self.height(),50):
                painter.drawLine(0,y,self.width(),y)
            # Border
            painter.setPen(QPen(QColor(180,180,180,100),2))
            painter.setBrush(Qt.NoBrush)
            painter.drawPath(clip_path)
            # Draw saved items
            for item in self.drawing_app.paths:
                if item["type"] == "path":
                    DrawingTools.draw_path(painter, item["data"])
                elif item["type"] == "shape":
                    DrawingTools.draw_shape(painter, item["data"])
                elif item["type"] == "text":
                    if not (self.drawing_app.moving_text and self.drawing_app.moving_text == item):
                        DrawingTools.draw_text(painter, item["data"])
                elif item["type"] == "image":
                    if not (self.drawing_app.moving_image and self.drawing_app.moving_image == item):
                        DrawingTools.draw_image(painter, item["data"])
            # Current drawing
            if self.drawing_app.current_path:
                DrawingTools.draw_path(painter, self.drawing_app.current_path)
            if self.drawing_app.current_shape:
                DrawingTools.draw_shape(painter, self.drawing_app.current_shape)
            if self.drawing_app.current_text:
                DrawingTools.draw_text(painter, self.drawing_app.current_text)
            if self.drawing_app.current_image:
                DrawingTools.draw_image(painter, self.drawing_app.current_image, True)
            if self.drawing_app.moving_image:
                DrawingTools.draw_image(painter, self.drawing_app.moving_image["data"], True)
            if self.drawing_app.moving_text:
                DrawingTools.draw_text(painter, self.drawing_app.moving_text["data"])
            # Help text
            if self.drawing_app.moving_image and self.drawing_app.current_image:
                painter.setPen(QColor(100,100,100,200))
                painter.setFont(QFont("Arial",12,QFont.Bold))
                help_text = "Click anywhere to place the image"
                text_rect = painter.fontMetrics().boundingRect(help_text)
                painter.drawText((self.width()-text_rect.width())//2, 40, help_text)
        except Exception:
            pass
        finally:
            painter.end()

    def resizeEvent(self, event):
        super().resizeEvent(event)

# ====================================================================
# 8. MODERN TOOLBAR (from widgets/modern_toolbar.py)
# ====================================================================

# SVG icons used in toolbar
SVG_ICONS = {
    'search': '''<svg xmlns="https://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor">
        <path stroke-linecap="round" stroke-linejoin="round" d="m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.607 10.607Z" />
    </svg>''',
}

class ResizeRunnable(QRunnable):
    class Signals(QObject):
        finished = Signal(QPixmap)
    def __init__(self, pixmap, target_width, target_height, callback):
        super().__init__()
        self.pixmap = pixmap
        self.target_width = target_width
        self.target_height = target_height
        self.callback = callback
        self.setAutoDelete(True)
        self.signals = self.Signals()
        self.signals.finished.connect(callback)
    def run(self):
        scaled = self.pixmap.scaled(self.target_width, self.target_height,
                                    Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.signals.finished.emit(scaled)

class ModernInput(QLineEdit):
    def __init__(self, placeholder="", icon_text="", icon_type="emoji", parent=None, has_number_input=False):
        super().__init__(parent)
        self.setPlaceholderText(placeholder)
        self.setFixedHeight(32)
        self.has_number_input = has_number_input
        base_style = """
            QLineEdit {
                background-color: #f8f9fa;
                border: 1px solid #e0e0e0;
                border-radius: 16px;
                font-size: 13px;
                color: #333;
                selection-background-color: #4A90E2;
                selection-color: white;
        """
        if has_number_input:
            base_style += "padding-left: 36px; padding-right: 50px;"
        else:
            base_style += "padding-left: 36px; padding-right: 12px;"
        base_style += """
            }
            QLineEdit:focus { background-color: white; border: 1px solid #4A90E2; }
            QLineEdit::placeholder { color: #888; font-size: 13px; }
        """
        self.setStyleSheet(base_style)
        self.icon_label = QLabel(self)
        self.icon_label.setText(icon_text)
        self.icon_label.setStyleSheet("color: #888; font-size: 13px; background: transparent;")
        self.icon_label.setFixedSize(32,32)
        self.icon_label.setAlignment(Qt.AlignCenter)
        if has_number_input:
            self.number_widget = QWidget(self)
            self.number_widget.setFixedSize(45,28)
            self.number_widget.setStyleSheet("background: transparent; border: none;")
            number_layout = QHBoxLayout(self.number_widget)
            number_layout.setContentsMargins(0,0,0,0)
            number_layout.setSpacing(0)
            self.number_label = QLabel("×")
            self.number_label.setStyleSheet("color: #888; font-size: 12px;")
            number_layout.addWidget(self.number_label)
            self.number_input = QLineEdit()
            self.number_input.setPlaceholderText("8")
            self.number_input.setFixedWidth(35)
            self.number_input.setMaxLength(2)
            self.number_input.setValidator(QIntValidator(1,50,self))
            self.number_input.setStyleSheet("""
                QLineEdit { background: white; border: 1px solid #e0e0e0; border-radius: 8px; padding: 4px; font-size: 11px; }
                QLineEdit:focus { border: 1px solid #4A90E2; }
            """)
            number_layout.addWidget(self.number_input)
        self.update_icon_position()

    def update_icon_position(self):
        icon_x = 8
        icon_y = (self.height()-self.icon_label.height())//2
        self.icon_label.move(icon_x, icon_y)
        if hasattr(self, 'number_widget'):
            w_x = self.width() - self.number_widget.width() - 8
            w_y = (self.height()-self.number_widget.height())//2
            self.number_widget.move(w_x, w_y)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_icon_position()

    def focusInEvent(self, event):
        super().focusInEvent(event)
        self.icon_label.setStyleSheet("color: #4A90E2; font-size: 13px; background: transparent;")

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        self.icon_label.setStyleSheet("color: #888; font-size: 13px; background: transparent;")

    def get_image_count(self):
        if hasattr(self, 'number_input'):
            text = self.number_input.text().strip()
            if text:
                try:
                    return max(1, min(50, int(text)))
                except:
                    pass
        return 8

class ImageSlotWidget(QWidget):
    add_clicked = Signal(str)
    def __init__(self, parent=None):
        super().__init__(parent)
        self.image_url = None
        self.setFixedSize(180,160)
        self.setStyleSheet("background: transparent; border: none;")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)
        layout.setSpacing(5)
        self.image_container = QWidget()
        self.image_container.setFixedSize(180,120)
        self.image_container.setStyleSheet("background: #f8f9fa; border-radius:8px; border:1px solid #e0e0e0;")
        container_layout = QVBoxLayout(self.image_container)
        container_layout.setContentsMargins(0,0,0,0)
        self.image_label = QLabel()
        self.image_label.setFixedSize(180,120)
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("background: transparent; border: none;")
        container_layout.addWidget(self.image_label)
        self.loading_label = QLabel(self.image_container)
        self.loading_label.setAlignment(Qt.AlignCenter)
        self.loading_label.setStyleSheet("background: transparent;")
        self.loading_label.setFixedSize(40,40)
        self.loading_label.setText("⟳")
        self.loading_label.setStyleSheet("background: transparent; color: #4A90E2; font-size:30px; font-weight:bold;")
        self.loading_label.hide()
        self.loading_label.move((self.image_container.width()-40)//2, (self.image_container.height()-40)//2)
        self.rotation_timer = QTimer()
        self.rotation_timer.timeout.connect(self._rotate_loading)
        self.rotation_angle = 0
        self.info_label = QLabel("")
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setStyleSheet("font-size:10px; color:#666; background:transparent; border:none;")
        layout.addWidget(self.image_container)
        layout.addWidget(self.info_label)
        self.add_button = QPushButton(self)
        self.add_button.setFixedSize(32,32)
        self.add_button.setCursor(Qt.PointingHandCursor)
        self.add_button.setToolTip("Add this image to board")
        self.add_button.setText("+")
        self.add_button.setStyleSheet("""
            QPushButton { background-color: #2ecc71; color: white; border: 2px solid white; border-radius:16px;
                           font-weight:bold; font-size:20px; }
            QPushButton:hover { background-color: #27ae60; font-size:24px; }
            QPushButton:pressed { background-color: #1e8e4a; }
        """)
        self.add_button.hide()
        self.add_button.clicked.connect(self.on_add_clicked)

    def _rotate_loading(self):
        self.rotation_angle = (self.rotation_angle + 45) % 360
        self.loading_label.setStyleSheet(f"background: transparent; color:#4A90E2; font-size:30px; font-weight:bold; transform:rotate({self.rotation_angle}deg);")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        btn_x = self.image_container.x() + self.image_container.width() - self.add_button.width() - 5
        btn_y = self.image_container.y() + 5
        self.add_button.move(btn_x, btn_y)
        lx = self.image_container.x() + (self.image_container.width()-self.loading_label.width())//2
        ly = self.image_container.y() + (self.image_container.height()-self.loading_label.height())//2
        self.loading_label.move(lx, ly)

    def on_add_clicked(self):
        if self.image_url:
            self.add_clicked.emit(self.image_url)

    def set_image(self, pixmap):
        if pixmap and not pixmap.isNull():
            self._stop_loading()
            scaled = pixmap.scaled(180,120,Qt.KeepAspectRatio,Qt.SmoothTransformation)
            self.image_label.setPixmap(scaled)
            self.image_label.setAlignment(Qt.AlignCenter)
            self.image_label.setStyleSheet("background: transparent; border: none;")
            self.add_button.show()
            return True
        return False

    def set_loading(self):
        self.image_label.clear()
        self.image_label.setStyleSheet("background: transparent; border: none;")
        self.add_button.hide()
        self.loading_label.show()
        self.rotation_timer.start(100)

    def _stop_loading(self):
        self.loading_label.hide()
        self.rotation_timer.stop()

    def set_error(self):
        self._stop_loading()
        self.image_label.setText("❌ Failed to load")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("color:#e74c3c; font-size:12px; background:transparent;")
        self.add_button.hide()

    def set_info(self, text):
        self.info_label.setText(text)

    def set_url(self, url):
        self.image_url = url

class ImageResultsFrame(QWidget):
    def __init__(self, parent=None, drawing_app=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.Popup | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(900,280)
        self.drawing_app = drawing_app
        self.all_images = []
        self.current_page = 0
        self.images_per_page = 4
        self.network_manager = QNetworkAccessManager()
        self.image_slots = []
        self._pixmap_cache = {}
        self._pending_replies = {}
        self._pending_add_downloads = {}
        self.thread_pool = QThreadPool.globalInstance()
        self.setup_ui()

    def setup_ui(self):
        container = QWidget(self)
        container.setStyleSheet("background: white; border-radius:12px; border:1px solid #e0e0e0;")
        container.setGeometry(0,0,900,280)
        layout = QVBoxLayout(container)
        layout.setContentsMargins(20,20,20,20)
        layout.setSpacing(15)
        self.title_label = QLabel("Search Results")
        self.title_label.setStyleSheet("font-size:16px; font-weight:bold; color:#333; padding-bottom:10px;")
        layout.addWidget(self.title_label)
        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(0,0,0,0)
        content_layout.setSpacing(0)
        self.left_scroll_btn = QPushButton("<")
        self.left_scroll_btn.setFixedSize(40,160)
        self.left_scroll_btn.setCursor(Qt.PointingHandCursor)
        self.left_scroll_btn.setStyleSheet("""
            QPushButton { background: #f8f9fa; border: none; border-radius:8px 0 0 8px; font-size:20px; font-weight:bold; color:#666; }
            QPushButton:hover { background: rgba(74,144,226,0.1); color:#4A90E2; }
            QPushButton:disabled { background:#f8f9fa; color:#ccc; }
        """)
        self.left_scroll_btn.clicked.connect(self.scroll_left)
        content_layout.addWidget(self.left_scroll_btn)
        self.images_container = QWidget()
        self.images_layout = QHBoxLayout(self.images_container)
        self.images_layout.setContentsMargins(10,0,10,0)
        self.images_layout.setSpacing(20)
        for i in range(4):
            slot = ImageSlotWidget()
            slot.add_clicked.connect(self.on_add_clicked)
            self.images_layout.addWidget(slot)
            self.image_slots.append(slot)
        content_layout.addWidget(self.images_container)
        self.right_scroll_btn = QPushButton(">")
        self.right_scroll_btn.setFixedSize(40,160)
        self.right_scroll_btn.setCursor(Qt.PointingHandCursor)
        self.right_scroll_btn.setStyleSheet("""
            QPushButton { background: #f8f9fa; border: none; border-radius:0 8px 8px 0; font-size:20px; font-weight:bold; color:#666; }
            QPushButton:hover { background: rgba(74,144,226,0.1); color:#4A90E2; }
            QPushButton:disabled { background:#f8f9fa; color:#ccc; }
        """)
        self.right_scroll_btn.clicked.connect(self.scroll_right)
        content_layout.addWidget(self.right_scroll_btn)
        layout.addWidget(content_widget)
        bottom = QWidget()
        bottom_layout = QHBoxLayout(bottom)
        bottom_layout.setContentsMargins(0,10,0,0)
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("font-size:12px; color:#666;")
        self.page_label = QLabel("")
        self.page_label.setStyleSheet("font-size:12px; color:#4A90E2; font-weight:bold;")
        self.page_label.setAlignment(Qt.AlignRight)
        bottom_layout.addWidget(self.status_label)
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.page_label)
        layout.addWidget(bottom)

    def on_add_clicked(self, image_url):
        self.add_image_to_board(image_url)

    def show_results(self, query, image_data, requested_count):
        self.title_label.setText(f"Search Results for: '{query}' (Found: {len(image_data)})")
        self.all_images = image_data
        self.current_page = 0
        self.update_display()
        self.show()
        self.raise_()

    def update_display(self):
        start_idx = self.current_page * self.images_per_page
        end_idx = min(start_idx + self.images_per_page, len(self.all_images))
        for slot, reply in list(self._pending_replies.items()):
            try:
                reply.abort()
                reply.deleteLater()
            except:
                pass
        self._pending_replies.clear()
        for slot in self.image_slots:
            slot.set_loading()
            slot.set_url(None)
            slot.set_info("")
        for i in range(start_idx, end_idx):
            slot_idx = i - start_idx
            if slot_idx < len(self.image_slots):
                img_data = self.all_images[i]
                image_url = img_data.get('url', '')
                photographer = img_data.get('photographer', 'Unknown')
                slot = self.image_slots[slot_idx]
                slot.set_url(image_url)
                slot.set_info(f"📷 {photographer[:15]}...")
                if image_url in self._pixmap_cache:
                    slot.set_image(self._pixmap_cache[image_url])
                else:
                    slot.set_loading()
                    request = QNetworkRequest(QUrl(image_url))
                    request.setHeader(QNetworkRequest.UserAgentHeader, "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
                    reply = self.network_manager.get(request)
                    self._pending_replies[slot] = reply
                    reply.finished.connect(lambda r=reply, s=slot, url=image_url: self.on_image_downloaded(r,s,url))
        total_pages = max(1, (len(self.all_images)+self.images_per_page-1)//self.images_per_page)
        self.page_label.setText(f"Page {self.current_page+1} of {total_pages}")
        self.status_label.setText(f"Found {len(self.all_images)} images")
        self.left_scroll_btn.setEnabled(self.current_page > 0)
        self.right_scroll_btn.setEnabled(self.current_page < total_pages-1)
        images_on_page = end_idx - start_idx
        for i in range(len(self.image_slots)):
            self.image_slots[i].setVisible(i < images_on_page)

    def on_image_downloaded(self, reply, slot, image_url):
        if slot in self._pending_replies:
            del self._pending_replies[slot]
        if reply.error() == QNetworkReply.NoError:
            data = reply.readAll()
            pixmap = QPixmap()
            if pixmap.loadFromData(data) and not pixmap.isNull():
                self._pixmap_cache[image_url] = pixmap
                slot.set_image(pixmap)
            else:
                slot.set_error()
        else:
            slot.set_error()
        reply.deleteLater()

    def scroll_left(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.update_display()

    def scroll_right(self):
        total_pages = max(1, (len(self.all_images)+self.images_per_page-1)//self.images_per_page)
        if self.current_page < total_pages - 1:
            self.current_page += 1
            self.update_display()

    def add_image_to_board(self, image_url):
        if image_url in self._pixmap_cache:
            pixmap = self._pixmap_cache[image_url]
            self._start_add_task(pixmap, image_url)
            return
        if image_url in self._pending_add_downloads:
            return
        request = QNetworkRequest(QUrl(image_url))
        request.setHeader(QNetworkRequest.UserAgentHeader, "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        reply = self.network_manager.get(request)
        self._pending_add_downloads[image_url] = reply
        reply.finished.connect(lambda r=reply, url=image_url: self._on_add_image_downloaded(r, url))

    def _on_add_image_downloaded(self, reply, image_url):
        if image_url in self._pending_add_downloads:
            del self._pending_add_downloads[image_url]
        if reply.error() == QNetworkReply.NoError:
            data = reply.readAll()
            pixmap = QPixmap()
            if pixmap.loadFromData(data) and not pixmap.isNull():
                self._pixmap_cache[image_url] = pixmap
                self._start_add_task(pixmap, image_url)
            else:
                QMessageBox.warning(self, "Error", "Failed to load image data")
        else:
            QMessageBox.warning(self, "Error", f"Failed to download image: {reply.errorString()}")
        reply.deleteLater()

    def _start_add_task(self, pixmap, image_url):
        original_width = pixmap.width()
        original_height = pixmap.height()
        max_size = 400
        if original_width > max_size:
            display_width = max_size
            display_height = int(original_height * (max_size / original_width))
        else:
            display_width = original_width
            display_height = original_height
        runnable = ResizeRunnable(pixmap, display_width, display_height,
                                  lambda scaled: self._add_scaled_image_to_board(scaled, pixmap, original_width, original_height, image_url))
        self.thread_pool.start(runnable)

    def _add_scaled_image_to_board(self, scaled_pixmap, original_pixmap, original_width, original_height, image_url):
        if self.drawing_app:
            cursor_pos = self.drawing_app.canvas.mapFromGlobal(QCursor.pos())
            image_data = {
                "type": "image",
                "position": {"x": cursor_pos.x() - scaled_pixmap.width()/2,
                             "y": cursor_pos.y() - scaled_pixmap.height()/2},
                "size": {"width": scaled_pixmap.width(), "height": scaled_pixmap.height()},
                "file_path": "",
                "original_pixmap": original_pixmap,
                "original_size": {"width": original_width, "height": original_height},
                "original_aspect": original_width/original_height if original_height>0 else 1.0,
                "quality": "high",
                "scale": scaled_pixmap.width()/original_width if original_width>0 else 1.0,
                "image_url": image_url
            }
            self.drawing_app.paths.append({"type": "image", "data": image_data})
            self.drawing_app.canvas.update()
            self.hide()
            QMessageBox.information(self, "Success", "Image added to the board!")
        else:
            QMessageBox.warning(self, "Error", "Drawing app not found")

    def closeEvent(self, event):
        for slot, reply in list(self._pending_replies.items()):
            try:
                reply.abort()
                reply.deleteLater()
            except:
                pass
        self._pending_replies.clear()
        for url, reply in list(self._pending_add_downloads.items()):
            try:
                reply.abort()
                reply.deleteLater()
            except:
                pass
        self._pending_add_downloads.clear()
        event.accept()

class ImageSearchWorker(QThread):
    finished = Signal(list, int, str)
    error = Signal(str)

    def __init__(self, query, per_page, token, room, search_server_url=None):
        super().__init__()
        self.query = query
        self.per_page = per_page
        self.token = token
        self.room = room
        self.search_server_url = (search_server_url or SEARCH_SERVER_URL).rstrip('/')
        self._running = True
        self.session = requests.Session()
        self.session.verify = VERIFY_SSL if VERIFY_SSL is not None else True
        if not self.session.verify:
            import urllib3
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    def run(self):
        try:
            if not self._running:
                return
            encoded = urllib.parse.quote(self.query)
            url = f"{self.search_server_url}/search/{encoded}?per_page={self.per_page}"
            headers = {
                'Authorization': f'Bearer {self.token}',
                'X-Room': self.room,
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = self.session.get(url, headers=headers, timeout=30)
            if not self._running:
                return
            if response.status_code == 200:
                data = response.json()
                images = data.get('results', [])
                self.finished.emit(images, 200, 'allowed')
            elif response.status_code == 403:
                try:
                    error_data = response.json()
                    if 'subscription' in str(error_data).lower() or 'upgrade' in str(error_data).lower():
                        self.finished.emit([], 403, 'plan_required')
                        return
                except:
                    pass
                self.error.emit(f"Access denied: {response.text}")
            else:
                self.error.emit(f"Server error: {response.status_code}")
        except Exception as e:
            self.error.emit(f"Search failed: {str(e)}")

    def stop(self):
        self._running = False
        self.quit()
        self.wait(1000)

class ModernToolbar(QWidget):
    profile_changed = Signal(str)
    def __init__(self, parent=None, drawing_app=None, server_url="https://localhost:8080"):
        super().__init__(parent)
        self.drawing_app = drawing_app
        self.server_url = server_url.rstrip('/')
        self.setFixedHeight(50)
        self.setStyleSheet("background: white; border-bottom:1px solid #e0e0e0;")
        self.image_results_frame = None
        self.search_worker = None
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("font-size:11px; color:#666; padding:0px 10px;")
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20,8,20,8)
        layout.setSpacing(15)
        layout.addStretch()
        self.search_input = ModernInput(
            placeholder="Search for images...",
            icon_text="🔍",
            icon_type="emoji",
            has_number_input=True
        )
        self.search_input.setFixedWidth(350)
        self.search_input.returnPressed.connect(self.on_search)
        layout.addWidget(self.search_input)
        self.search_btn = QPushButton("Search")
        self.search_btn.setFixedSize(80,32)
        self.search_btn.setCursor(Qt.PointingHandCursor)
        self.search_btn.setStyleSheet("""
            QPushButton { background-color: #4A90E2; color: white; border: none; border-radius:16px; font-size:13px; font-weight:500; }
            QPushButton:hover { background-color: #357ABD; }
            QPushButton:pressed { background-color: #2968A3; }
            QPushButton:disabled { background-color: #a0c4e8; }
        """)
        self.search_btn.clicked.connect(self.on_search)
        layout.addWidget(self.search_btn)
        layout.addWidget(self.status_label)
        layout.addStretch()

    def on_search(self):
        if not is_authenticated():
            QMessageBox.warning(self, "Authentication Required", "Please log in to search for images.")
            self.status_label.setText("❌ Please log in")
            return
        query = self.search_input.text().strip()
        if query:
            self.search_images(query)
        else:
            if self.image_results_frame and self.image_results_frame.isVisible():
                self.image_results_frame.hide()
            self.status_label.setText("Please enter a search term")

    def search_images(self, query):
        token = get_token()
        room = get_current_room() or "room1"
        if not token:
            QMessageBox.warning(self, "Authentication Required", "You are not logged in.")
            self.status_label.setText("❌ Not logged in")
            return
        requested_count = self.search_input.get_image_count()
        self._show_loading_indicator()
        if self.search_worker:
            self.search_worker.stop()
            self.search_worker.deleteLater()
        search_url = getattr(self.drawing_app, 'search_server_url', SEARCH_SERVER_URL)
        self.search_worker = ImageSearchWorker(query, requested_count, token, room, search_url)
        self.search_worker.finished.connect(self.on_search_finished)
        self.search_worker.error.connect(self.on_search_error)
        self.search_worker.start()

    def _show_loading_indicator(self):
        self.search_input.setEnabled(False)
        self.search_input.setPlaceholderText("Searching...")
        self.search_btn.setEnabled(False)
        self.search_btn.setText("Searching...")
        self.status_label.setText("🔍 Searching...")
        QApplication.processEvents()

    def _hide_loading_indicator(self):
        self.search_input.setEnabled(True)
        self.search_input.setPlaceholderText("Search images...")
        self.search_btn.setEnabled(True)
        self.search_btn.setText("Search")
        QApplication.processEvents()

    def on_search_finished(self, images, status_code, plan_status):
        self._hide_loading_indicator()
        if plan_status == 'plan_required':
            QMessageBox.warning(self, "Upgrade Required",
                                "Image Search is a Premium Feature.\nYour current plan does not include image search.\nPlease upgrade to access this feature.")
            self.status_label.setText("⚠️ Upgrade required")
            if self.image_results_frame and self.image_results_frame.isVisible():
                self.image_results_frame.hide()
            return
        if images:
            if not self.image_results_frame:
                self.image_results_frame = ImageResultsFrame(self, self.drawing_app)
            main_window = self.window()
            if main_window:
                window_rect = main_window.geometry()
                center_x = window_rect.x() + window_rect.width()//2
                width = 900
                height = 280
                x = center_x - width//2
                search_global = self.search_input.mapToGlobal(QPoint(0, self.search_input.height()+5))
                y = search_global.y()
                screen = QApplication.primaryScreen().geometry()
                x = max(10, min(x, screen.width()-width-10))
                y = max(10, min(y, screen.height()-height-10))
                self.image_results_frame.move(x, y)
            requested_count = self.search_input.get_image_count()
            self.image_results_frame.show_results(self.search_input.text().strip(), images, requested_count)
            self.status_label.setText(f"✓ Found {len(images)} images")
        else:
            QMessageBox.information(self, "Info", "No images found")
            if self.image_results_frame and self.image_results_frame.isVisible():
                self.image_results_frame.hide()
            self.status_label.setText("No images found")
        if self.search_worker:
            self.search_worker.deleteLater()
            self.search_worker = None

    def on_search_error(self, error_msg):
        self._hide_loading_indicator()
        QMessageBox.warning(self, "Error", error_msg)
        self.status_label.setText("❌ Search failed")
        if self.search_worker:
            self.search_worker.deleteLater()
            self.search_worker = None

    def update_status(self, message):
        self.status_label.setText(message)

# ====================================================================
# 9. FLOATING TOOLBAR (from widgets/floating_toolbar.py)
# ====================================================================

# SVG icons for floating toolbar
FLOATING_SVG_ICONS = {
    'pen': '''<svg width="24" height="24" viewBox="0 0 24 24"><defs><linearGradient id="g1" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#4A90E2"/><stop offset="100%" stop-color="#6B5B95"/></linearGradient></defs><path d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.5H3v-3.5L15.232 5.732z" stroke="url(#g1)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>''',
    'text': '''<svg width="24" height="24" viewBox="0 0 24 24"><defs><linearGradient id="g3" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#FF6B9D"/><stop offset="100%" stop-color="#FF1493"/></linearGradient></defs><rect x="3" y="3" width="18" height="18" rx="4" fill="url(#g3)"/><path d="M7 7h10v1.5H7zM7 11h10v1.5H7zM7 15h6v1.5H7z" fill="white"/></svg>''',
    'eraser': '''<svg width="24" height="24" viewBox="0 0 24 24"><defs><linearGradient id="g4" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#FFD6E5"/><stop offset="100%" stop-color="#FFB6C1"/></linearGradient></defs><rect x="10" y="2" width="4" height="14" rx="1" fill="url(#g4)"/><rect x="7" y="15" width="10" height="7" rx="3" fill="#FF6B9D"/></svg>''',
    'shapes': '''<svg width="24" height="24" viewBox="0 0 24 24"><defs><linearGradient id="g2" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#4A90E2"/><stop offset="100%" stop-color="#7B68EE"/></linearGradient></defs><rect x="4" y="4" width="16" height="16" rx="4" fill="url(#g2)"/></svg>''',
    'graph': '''<svg width="24" height="24" viewBox="0 0 24 24"><rect x="3" y="15" width="4" height="6" fill="#4A90E2" rx="1"/><rect x="9" y="10" width="4" height="11" fill="#2ECC71" rx="1"/><rect x="15" y="4" width="4" height="17" fill="#E74C3C" rx="1"/><rect x="3" y="21" width="18" height="2" fill="#95A5A6" rx="1"/></svg>''',
    'check': '''<svg width="24" height="24" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" fill="#4A90E2" fill-opacity="0.2"/><path d="M6 12l4 4 8-8" stroke="#4A90E2" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'''
}

class FloatingToolbar(QWidget):
    def __init__(self, parent, drawing_app):
        super().__init__(parent)
        self.parent_widget = parent
        self.drawing_app = drawing_app
        self.setFixedSize(FLOATING_TOOLBAR_WIDTH, FLOATING_TOOLBAR_HEIGHT)
        self.setStyleSheet("background: transparent;")
        self.custom_colors = []
        self.current_color_index = 0
        self.current_shape = None
        self.setup_ui()
        self.make_draggable()
        QTimer.singleShot(50, self.reposition)

    def reposition(self):
        if not self.parent_widget:
            return
        parent_rect = self.parent_widget.rect()
        margin = 20
        x = margin
        y = parent_rect.height() - self.height() - margin
        x = max(margin, min(x, parent_rect.width() - self.width() - margin))
        y = max(margin, min(y, parent_rect.height() - self.height() - margin))
        self.move(x, y)

    def setup_ui(self):
        layout = QHBoxLayout()
        layout.setContentsMargins(8,8,8,8)
        layout.setSpacing(2)
        self.tool_buttons = {}

        def create_tool_button(icon_key, tool, checked=False, tooltip=""):
            btn = QPushButton()
            btn.setFixedSize(34,34)
            btn.setCheckable(True)
            btn.setChecked(checked)
            btn.setToolTip(tooltip)
            icon_path = find_icon_file(tool) if tool else None
            if icon_path:
                btn.setIcon(QIcon(icon_path))
                btn.setIconSize(QSize(18,18))
            elif icon_key in FLOATING_SVG_ICONS:
                btn.setIcon(QIcon(QPixmap.fromImage(svg_to_qimage(FLOATING_SVG_ICONS[icon_key]))))
                btn.setIconSize(QSize(18,18))
            if checked:
                btn.setStyleSheet("border:2px solid #4A90E2; border-radius:17px; background:rgba(74,144,226,0.1);")
            btn.clicked.connect(lambda: self.select_tool(tool, btn))
            return btn

        self.tool_buttons['pen'] = create_tool_button('pen', 'pen', True, "Pen Tool")
        self.shape_btn = QPushButton()
        self.shape_btn.setFixedSize(34,34)
        self.shape_btn.setToolTip("Shapes")
        shapes_icon = find_icon_file('shapes')
        if shapes_icon:
            self.shape_btn.setIcon(QIcon(shapes_icon))
            self.shape_btn.setIconSize(QSize(18,18))
        else:
            self.shape_btn.setIcon(QIcon(QPixmap.fromImage(svg_to_qimage(FLOATING_SVG_ICONS['shapes']))))
            self.shape_btn.setIconSize(QSize(18,18))
        self.shape_btn.clicked.connect(self.show_shapes_menu)
        self.tool_buttons['text'] = create_tool_button('text', 'text', False, "Text Tool")
        self.tool_buttons['eraser'] = create_tool_button('eraser', 'eraser', False, "Eraser")
        self.tool_buttons['image'] = create_tool_button('image', 'addimg', False, "Image Tool")
        self.graph_btn = QPushButton()
        self.graph_btn.setFixedSize(34,34)
        self.graph_btn.setToolTip("Generate Graph")
        self.graph_btn.clicked.connect(self.drawing_app.generate_graph)
        graph_icon = find_icon_file('graph')
        if graph_icon:
            self.graph_btn.setIcon(QIcon(graph_icon))
            self.graph_btn.setIconSize(QSize(18,18))
        else:
            self.graph_btn.setIcon(QIcon(QPixmap.fromImage(svg_to_qimage(FLOATING_SVG_ICONS['graph']))))
            self.graph_btn.setIconSize(QSize(18,18))
        self.graph_btn.setStyleSheet("border:none; border-radius:17px; background:transparent;")
        self.graph_btn.setStyleSheet(self.graph_btn.styleSheet() + "QPushButton:hover { background: rgba(0,0,0,0.05); }")

        layout.addWidget(self.tool_buttons['pen'])
        layout.addWidget(self.shape_btn)
        layout.addWidget(self.tool_buttons['text'])
        layout.addWidget(self.tool_buttons['eraser'])
        layout.addWidget(self.tool_buttons['image'])
        layout.addWidget(self.graph_btn)

        line = QFrame()
        line.setFrameShape(QFrame.VLine)
        line.setFixedSize(1,20)
        line.setStyleSheet("background: rgba(0,0,0,0.1);")
        layout.addWidget(line)

        color_container = QWidget()
        color_container.setFixedSize(34,34)
        self.color_btn = QPushButton(color_container)
        self.color_btn.setFixedSize(34,34)
        self.color_btn.setStyleSheet(f"background: {DEFAULT_PEN_COLOR}; border-radius:17px;")
        self.color_btn.clicked.connect(self.change_color)
        self.small_color_btn = QPushButton(color_container)
        self.small_color_btn.setFixedSize(12,12)
        self.small_color_btn.setStyleSheet(f"background: {DEFAULT_PEN_COLOR}; border-radius:6px;")
        self.small_color_btn.move(22,22)
        self.small_color_btn.clicked.connect(self.show_color_picker)
        layout.addWidget(color_container)

        layout.addWidget(QLabel("Size:"))
        self.width_slider = QSlider(Qt.Horizontal)
        self.width_slider.setRange(1,20)
        self.width_slider.setValue(3)
        self.width_slider.setFixedWidth(55)
        self.width_slider.valueChanged.connect(lambda v: self.drawing_app.set_width(v))
        layout.addWidget(self.width_slider)
        self.setLayout(layout)
        self.drawing_app.pen.setColor(QColor(DEFAULT_PEN_COLOR))

    def select_tool(self, tool, button):
        for btn in self.tool_buttons.values():
            btn.setChecked(False)
            btn.setStyleSheet("")
        self.shape_btn.setStyleSheet("")
        shapes_icon = find_icon_file('shapes')
        if shapes_icon:
            self.shape_btn.setIcon(QIcon(shapes_icon))
        else:
            self.shape_btn.setIcon(QIcon(QPixmap.fromImage(svg_to_qimage(FLOATING_SVG_ICONS['shapes']))))
        self.shape_btn.setIconSize(QSize(18,18))
        self.current_shape = None
        self.drawing_app.is_shape_mode = False
        self.drawing_app.selected_shape_type = None
        button.setChecked(True)
        button.setStyleSheet("border:2px solid #4A90E2; border-radius:17px; background:rgba(74,144,226,0.1);")
        tool_map = {"pen":0, "rectangle":1, "circle":2, "line":3, "arrow":4, "text":5, "eraser":6, "triangle":7, "image":8, "addimg":8}
        if tool in tool_map:
            self.drawing_app.set_tool(tool_map[tool])

    def show_shapes_menu(self):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { 
                background: white; 
                border: 1px solid #ddd; 
                border-radius: 12px; 
                padding: 8px; 
            } 
            QMenu::item { 
                padding: 8px 30px 8px 12px; 
                border-radius: 6px; 
                color: #000; 
                font-weight: 500; 
            } 
            QMenu::item:selected { 
                background: rgba(74,144,226,0.15); 
            }
        """)
        shapes = [("Rectangle","rectangle"), ("Circle","circle"), ("Line","line"), ("Arrow","arrow"), ("Triangle","triangle")]
        group = QActionGroup(menu)
        group.setExclusive(True)
        for name, stype in shapes:
            action = QAction(name, menu)
            icon_path = find_icon_file(stype)
            if icon_path:
                action.setIcon(QIcon(icon_path))
                action.setIconSize(QSize(16,16))
            action.setCheckable(True)
            if self.current_shape == stype:
                action.setChecked(True)
            group.addAction(action)
            action.triggered.connect(lambda checked=False, st=stype: self.select_shape(st))
            menu.addAction(action)
        pos = self.shape_btn.mapToGlobal(QPoint(0,self.shape_btn.height()))
        menu.exec(pos)

    def select_shape(self, shape_type):
        for btn in self.tool_buttons.values():
            btn.setChecked(False); btn.setStyleSheet("")
        self.shape_btn.setStyleSheet("border:2px solid #4A90E2; border-radius:17px; background:rgba(74,144,226,0.1);")
        check_icon = find_icon_file('check')
        if check_icon:
            self.shape_btn.setIcon(QIcon(check_icon))
        else:
            self.shape_btn.setIcon(QIcon(QPixmap.fromImage(svg_to_qimage(FLOATING_SVG_ICONS['check']))))
        self.shape_btn.setIconSize(QSize(18,18))
        self.current_shape = shape_type
        shape_map = {"rectangle":1,"circle":2,"line":3,"arrow":4,"triangle":7}
        if shape_type in shape_map:
            self.drawing_app.set_tool(shape_map[shape_type])

    def change_color(self):
        if self.custom_colors:
            self.current_color_index = (self.current_color_index+1) % len(self.custom_colors)
            c = self.custom_colors[self.current_color_index]
            self.color_btn.setStyleSheet(f"background:{c}; border-radius:17px;")
            self.drawing_app.pen.setColor(QColor(c))

    def show_color_picker(self):
        from PySide6.QtWidgets import QColorDialog
        color = QColorDialog.getColor()
        if color.isValid():
            if color.name() not in self.custom_colors:
                self.custom_colors.append(color.name())
            self.current_color_index = self.custom_colors.index(color.name())
            self.color_btn.setStyleSheet(f"background:{color.name()}; border-radius:17px;")
            self.small_color_btn.setStyleSheet(f"background:{color.name()}; border-radius:6px;")
            self.drawing_app.pen.setColor(color)

    def make_draggable(self):
        self.drag_start_position = None

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        gradient = QLinearGradient(0,0,0,self.height())
        gradient.setColorAt(0, QColor("#f5c4d5"))
        gradient.setColorAt(1, QColor("#ffd6e5"))
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(self.rect(),25,25)
        painter.setPen(QPen(QColor(255,255,255,150),2))
        painter.drawRoundedRect(self.rect(),25,25)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_start_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton and self.drag_start_position:
            new_pos = event.globalPosition().toPoint() - self.drag_start_position
            parent_rect = self.parent_widget.rect()
            new_pos.setX(max(10, min(new_pos.x(), parent_rect.width()-self.width()-10)))
            new_pos.setY(max(10, min(new_pos.y(), parent_rect.height()-self.height()-10)))
            self.move(new_pos)

# ====================================================================
# 10. OVERLAY (from widgets/overlay.py)
# ====================================================================

WHITEBOARD_CAPTURE_PATH = os.path.join(tempfile.gettempdir(), "whiteboard_capture.png")

class UploadOverlay(QWidget):
    def __init__(self, parent=None, drawing_app=None):
        super().__init__(parent)
        self.drawing_app = drawing_app
        self.setup_ui()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(300)
        self.animation.setEasingCurve(QEasingCurve.OutCubic)
        self.file_path = WHITEBOARD_CAPTURE_PATH
        if os.path.exists(self.file_path):
            self.display_image(self.file_path)
        else:
            self.image_label.setText("No saved whiteboard image found.")
        self.load_subjects()

    def setup_ui(self):
        self.container = QWidget(self)
        self.container.setObjectName("uploadContainer")
        self.container.setStyleSheet("background:#ffffff; border-radius:8px; border:1px solid #e6e6e6;")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0,0,0,0)
        main_layout.addWidget(self.container)
        container_layout = QVBoxLayout(self.container)
        container_layout.setSpacing(0)
        container_layout.setContentsMargins(0,0,0,0)

        header_widget = QWidget()
        header_widget.setStyleSheet("background:#f8f9fa; border-top-left-radius:8px; border-top-right-radius:8px; border-bottom:1px solid #e6e6e6;")
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(15,10,10,10)
        title_label = QLabel("Upload to Server")
        title_label.setStyleSheet("font-size:14px; font-weight:600; color:#2c3e50;")
        self.close_btn = QPushButton("×")
        self.close_btn.setFixedSize(24,24)
        self.close_btn.setStyleSheet("background:transparent; border:1px solid #d1d1d1; border-radius:12px; font-size:14px; color:#7f8c8d;")
        self.close_btn.setStyleSheet(self.close_btn.styleSheet() + "QPushButton:hover { background:#e74c3c; color:white; border-color:#e74c3c; }")
        self.close_btn.clicked.connect(self.hide_overlay)
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.close_btn)
        container_layout.addWidget(header_widget)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("border:none; background:transparent;")
        self.scroll_widget = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_widget)
        self.scroll_layout.setSpacing(0)
        self.scroll_layout.setContentsMargins(0,0,0,0)

        # Preview
        preview_widget = QWidget()
        preview_widget.setStyleSheet("background:#f8fafc;")
        preview_layout = QVBoxLayout(preview_widget)
        preview_layout.setSpacing(8)
        preview_layout.setContentsMargins(12,10,12,10)
        preview_title = QLabel("Image Preview")
        preview_title.setStyleSheet("font-size:13px; font-weight:600; color:#3498db; margin-bottom:5px;")
        preview_layout.addWidget(preview_title)
        self.preview_container = QWidget()
        self.preview_container.setFixedHeight(200)
        self.preview_container.setStyleSheet("background:#f1f8ff; border:2px solid #4A90E2; border-radius:6px;")
        preview_container_layout = QVBoxLayout(self.preview_container)
        preview_container_layout.setAlignment(Qt.AlignCenter)
        preview_container_layout.setContentsMargins(0,0,0,0)
        self.image_label = QLabel("Select an image to preview")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("color:#7f8c8d; font-size:11px; background:transparent; border:none;")
        preview_container_layout.addWidget(self.image_label)
        preview_layout.addWidget(self.preview_container)
        self.scroll_layout.addWidget(preview_widget)

        # Form sections
        self.username_edit = QLineEdit()
        self.room_edit = QLineEdit()
        self.lesson_edit = QLineEdit()
        self.subject_combo = QComboBox()
        self.education_combo = QComboBox()
        self.filename_edit = QLineEdit()
        self.description_edit = QTextEdit()

        sections = [
            ("Basic Information", [("Username", self.username_edit), ("Room", self.room_edit), ("Lesson Title", self.lesson_edit)], "#f9fcf7", "#27ae60"),
            ("Educational Details", [("Subject", self.subject_combo), ("Education Level", self.education_combo), ("Image Level", self.create_level_widget())], "#fff9f0", "#e67e22"),
            ("Advanced Options", [("Custom Name", self.filename_edit), ("Description", self.description_edit)], "#f9f0ff", "#9b59b6")
        ]

        for title, fields, bg, tc in sections:
            sw = QWidget()
            sw.setStyleSheet(f"background:{bg}; border:none; margin:0px; padding:0px;")
            sl = QVBoxLayout(sw)
            sl.setSpacing(6)
            sl.setContentsMargins(12,8,12,8)
            st = QLabel(title)
            st.setStyleSheet(f"font-size:13px; font-weight:600; color:{tc}; margin-bottom:5px;")
            sl.addWidget(st)
            for label_text, widget in fields:
                fc = QWidget()
                fc.setStyleSheet("background:transparent;")
                fl = QHBoxLayout(fc)
                fl.setContentsMargins(0,0,0,0)
                fl.setSpacing(2)
                lbl = QLabel(label_text)
                lbl.setStyleSheet("font-size:12px; font-weight:500; color:#2c3e50; min-width:0px; margin:0px;")
                lbl.setVisible(False)
                if isinstance(widget, QLineEdit):
                    widget.setPlaceholderText(f"Enter {label_text.lower()}...")
                    widget.setMinimumHeight(28)
                    widget.setMaximumWidth(360)
                    widget.setStyleSheet("background:white; border:1px solid #d1d1d1; border-radius:5px; padding:6px 8px; font-size:11px; color:#2c3e50;")
                elif isinstance(widget, QComboBox):
                    if label_text == "Education Level":
                        widget.addItems(['Primary','Intermediate','Secondary','University','Postgraduate'])
                    widget.setMinimumHeight(28)
                    widget.setMaximumWidth(360)
                    widget.setStyleSheet("background:white; border:1px solid #d1d1d1; border-radius:5px; padding:6px 8px; font-size:11px; color:#2c3e50;")
                elif isinstance(widget, QTextEdit):
                    widget.setPlaceholderText("Enter image description (optional)...")
                    widget.setMaximumHeight(52)
                    widget.setMaximumWidth(380)
                    widget.setStyleSheet("background:white; border:1px solid #d1d1d1; border-radius:5px; padding:6px 8px; font-size:11px; color:#2c3e50;")
                fl.addWidget(lbl); fl.addWidget(widget,1)
                sl.addWidget(fc)
            self.scroll_layout.addWidget(sw)

        # Buttons
        bw = QWidget()
        bw.setStyleSheet("background:#f5f5f5; border:none; margin:0px; padding:0px;")
        bl = QHBoxLayout(bw)
        bl.setSpacing(8)
        bl.setContentsMargins(15,15,15,15)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setStyleSheet("background:#95a5a6; color:white; border:none; border-radius:5px; padding:6px 12px; font-size:11px; font-weight:500;")
        self.cancel_btn.clicked.connect(self.hide_overlay)
        self.upload_btn = QPushButton("Upload Image")
        self.upload_btn.setStyleSheet("background:#2ecc71; color:white; border:none; border-radius:5px; padding:6px 12px; font-size:11px; font-weight:500;")
        self.upload_btn.clicked.connect(self.start_upload)
        bl.addWidget(self.cancel_btn)
        bl.addWidget(self.upload_btn)
        self.scroll_layout.addWidget(bw)

        # Progress
        pw = QWidget()
        pw.setStyleSheet("background:#f5f5f5; border-bottom-left-radius:8px; border-bottom-right-radius:8px;")
        pl = QVBoxLayout(pw)
        pl.setContentsMargins(15,0,15,15)
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("Uploading: %p%")
        self.progress_bar.setVisible(False)
        self.progress_bar.setStyleSheet("border:1px solid #d1d1d1; border-radius:3px; background:white; text-align:center; color:#2c3e50; font-weight:500; height:20px; font-size:11px;")
        pl.addWidget(self.progress_bar)
        self.scroll_layout.addWidget(pw)

        scroll.setWidget(self.scroll_widget)
        container_layout.addWidget(scroll)

    def create_level_widget(self):
        lw = QWidget()
        lw.setStyleSheet("background:transparent;")
        ll = QHBoxLayout(lw)
        ll.setContentsMargins(0,0,0,0)
        ll.setSpacing(8)
        self.level_spin = QSpinBox()
        self.level_spin.setRange(1,10)
        self.level_spin.setValue(5)
        self.level_spin.setPrefix("Level ")
        self.level_spin.setSuffix("/10")
        self.level_spin.setMinimumHeight(32)
        self.level_spin.setStyleSheet("background:white; border:1px solid #d1d1d1; border-radius:5px; padding:6px 10px; font-size:12px; color:#2c3e50;")
        self.stars_label = QLabel("⭐⭐⭐⭐⭐☆☆☆☆☆")
        self.stars_label.setStyleSheet("font-size:14px; color:#f39c12; padding-top:2px;")
        self.level_spin.valueChanged.connect(lambda v: self.stars_label.setText("⭐"*v + "☆"*(10-v)))
        ll.addWidget(self.level_spin)
        ll.addWidget(self.stars_label)
        ll.addStretch()
        return lw

    def load_subjects(self):
        try:
            import urllib3
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            response = requests.get("https://localhost:5000/subjects", verify=False, timeout=5)
            if response.status_code == 200:
                subjects = response.json().get('subjects', [])
                for s in subjects:
                    clean = s.lstrip('🔢⚛️🧪🖋️🔤📜🗺️🕌🇸🇦🔬🌿🎨⚽💻 ')
                    self.subject_combo.addItem(clean)
            else:
                self.add_default_subjects()
        except:
            self.add_default_subjects()

    def add_default_subjects(self):
        defaults = ['Mathematics','Physics','Chemistry','Arabic','English','History','Geography','Islamic Education','National Education','Science','Biology','Arts','Physical Education','Computer Science']
        self.subject_combo.addItems(defaults)

    def display_image(self, file_path):
        try:
            pixmap = QPixmap(file_path)
            if not pixmap.isNull():
                tw = max(8, self.preview_container.width()-16)
                th = max(8, self.preview_container.height()-8)
                scaled = pixmap.scaled(tw, th, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.image_label.setPixmap(scaled)
                self.image_label.setText("")
                self.filename_edit.setText(os.path.splitext(os.path.basename(file_path))[0])
            else:
                self.image_label.setText("❌ Invalid image format")
        except:
            self.image_label.setText("❌ Error loading image")

    def show_overlay(self):
        try:
            self.animation.finished.disconnect()
        except:
            pass
        if self.animation.state() == QPropertyAnimation.Running:
            self.animation.stop()
        parent_rect = self.parent().geometry()
        w = 400; h = min(600, parent_rect.height()-100)
        x = parent_rect.right() - w - 20
        y = parent_rect.top() + 60
        start_rect = QRect(x+w, y, w, h)
        end_rect = QRect(x, y, w, h)
        self.setGeometry(start_rect)
        self.animation.setStartValue(start_rect)
        self.animation.setEndValue(end_rect)
        self.show()
        self.raise_()
        self.animation.start()
        self.username_edit.setFocus()
        self.file_path = WHITEBOARD_CAPTURE_PATH
        if os.path.exists(self.file_path):
            self.display_image(self.file_path)
        else:
            self.image_label.setText("No saved whiteboard image found.")

    def hide_overlay(self):
        try:
            self.animation.finished.disconnect()
        except:
            pass
        if self.animation.state() == QPropertyAnimation.Running:
            self.animation.stop()
        parent_rect = self.parent().geometry()
        start_rect = self.geometry()
        end_rect = QRect(parent_rect.right()+20, start_rect.y(), start_rect.width(), start_rect.height())
        self.animation.setStartValue(start_rect)
        self.animation.setEndValue(end_rect)
        self.animation.finished.connect(self._on_hide_animation_finished)
        self.animation.start()

    def _on_hide_animation_finished(self):
        try:
            self.animation.finished.disconnect()
        except:
            pass
        self.hide()

    def start_upload(self):
        if not self.validate_form():
            return
        data = self.get_data()
        self.drawing_app.upload_image(data)

    def validate_form(self):
        data = self.get_data()
        if not data['username']:
            QMessageBox.warning(self, "Validation Error", "Please enter your username")
            self.username_edit.setFocus()
            return False
        if not data['room']:
            QMessageBox.warning(self, "Validation Error", "Please enter room number")
            self.room_edit.setFocus()
            return False
        if not data['lesson_title']:
            QMessageBox.warning(self, "Validation Error", "Please enter lesson title")
            self.lesson_edit.setFocus()
            return False
        if not data['file_path'] or not os.path.exists(data['file_path']):
            QMessageBox.warning(self, "Validation Error", "Please select a valid image")
            return False
        return True

    def get_data(self):
        return {
            'username': self.username_edit.text().strip(),
            'room': self.room_edit.text().strip(),
            'lesson_title': self.lesson_edit.text().strip(),
            'description': self.description_edit.toPlainText().strip(),
            'custom_filename': self.filename_edit.text().strip(),
            'subject': self.subject_combo.currentText().strip(),
            'image_level': str(self.level_spin.value()),
            'education_level': self.education_combo.currentText().strip(),
            'file_path': self.file_path
        }

    def clear_form(self):
        self.username_edit.clear()
        self.room_edit.clear()
        self.lesson_edit.clear()
        self.description_edit.clear()
        self.filename_edit.clear()
        self.subject_combo.setCurrentIndex(0)
        self.education_combo.setCurrentIndex(0)
        self.level_spin.setValue(5)
        self.file_path = ""
        self.image_label.setText("Select an image to preview")
        self.image_label.setPixmap(QPixmap())

# ====================================================================
# 11. DIALOGS (from widgets/dialogs.py)
# ====================================================================

# Debug colors (used in dialogs)
class DebugColors:
    HEADER = '\033[95m'; BLUE = '\033[94m'; CYAN = '\033[96m'; GREEN = '\033[92m'; YELLOW = '\033[93m'; RED = '\033[91m'; END = '\033[0m'; BOLD = '\033[1m'

def debug_log(level, message, data=None):
    colors = {'DEBUG':(DebugColors.CYAN, logging.DEBUG), 'INFO':(DebugColors.BLUE, logging.INFO),
              'SUCCESS':(DebugColors.GREEN, logging.INFO), 'WARNING':(DebugColors.YELLOW, logging.WARNING),
              'ERROR':(DebugColors.RED, logging.ERROR)}
    color, log_level = colors.get(level, (DebugColors.END, logging.INFO))
    print(f"{color}[{level}] {message}{DebugColors.END}")
    if data:
        print(f"{DebugColors.CYAN}  └─ Data: {data}{DebugColors.END}")
    logger = logging.getLogger('AILessonDialog')
    logger.log(log_level, f"{level} - {message} - Data: {data}")

def get_star_pixmap(size=120):
    pixmap = QPixmap(size,size)
    pixmap.fill(Qt.transparent)
    possible_paths = ["star.png","icons/star.png","images/star.png",
                      os.path.join(os.path.dirname(__file__), "star.png"),
                      os.path.join(os.path.dirname(__file__), "icons", "star.png"),
                      os.path.join(os.path.dirname(__file__), "images", "star.png")]
    for path in possible_paths:
        if os.path.exists(path):
            loaded = QPixmap(path)
            if not loaded.isNull():
                scaled = loaded.scaled(size,size,Qt.KeepAspectRatio,Qt.SmoothTransformation)
                painter = QPainter(pixmap)
                painter.drawPixmap((size-scaled.width())//2, (size-scaled.height())//2, scaled)
                painter.end()
                return pixmap
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setBrush(QBrush(QColor("#FFD700")))
    painter.setPen(Qt.NoPen)
    center = QPointF(size/2, size/2)
    outer = size*0.4
    inner = size*0.15
    points = []
    for i in range(10):
        angle = (i*36 - 90) * 3.14159/180
        r = outer if i%2==0 else inner
        points.append(QPointF(center.x()+r*math.cos(angle), center.y()+r*math.sin(angle)))
    path = QPainterPath()
    path.moveTo(points[0])
    for p in points[1:]:
        path.lineTo(p)
    path.closeSubpath()
    painter.drawPath(path)
    painter.end()
    return pixmap

class ImageFetchWorker(QThread):
    finished = Signal(list)
    progress = Signal(int)
    error = Signal(str)

    def __init__(self, topics, max_images=3):
        super().__init__()
        self.topics = topics
        self.max_images = max_images
        self.search_server = SEARCH_SERVER_URL
        self.images_dir = "lesson_images"
        os.makedirs(self.images_dir, exist_ok=True)
        self.session = requests.Session()
        self.session.verify = VERIFY_SSL
        debug_log('INFO', "ImageFetchWorker initialized", f"topics={topics}")

    def run(self):
        downloaded = [None]*len(self.topics)
        with ThreadPoolExecutor(max_workers=len(self.topics)) as executor:
            future_to_idx = {}
            for i, topic in enumerate(self.topics):
                future = executor.submit(self._search_single, topic)
                future_to_idx[future] = i
            images_found = {}
            for future in as_completed(future_to_idx):
                idx = future_to_idx[future]
                try:
                    img_info = future.result(timeout=10)
                    if img_info:
                        images_found[idx] = img_info
                        debug_log('SUCCESS', f"Found image for topic {idx}", self.topics[idx])
                except Exception as e:
                    debug_log('ERROR', f"Error searching topic {idx}", str(e))
            if images_found:
                dl_futures = {}
                for idx, info in images_found.items():
                    future = executor.submit(self._download_single, info, self.topics[idx], idx)
                    dl_futures[future] = idx
                for future in as_completed(dl_futures):
                    idx = dl_futures[future]
                    try:
                        path = future.result(timeout=15)
                        downloaded[idx] = path
                        if path:
                            debug_log('SUCCESS', f"Downloaded image for topic {idx}", os.path.basename(path))
                    except Exception as e:
                        debug_log('ERROR', f"Error downloading image {idx}", str(e))
        successful = len([p for p in downloaded if p])
        debug_log('SUCCESS', f"Image fetch completed: {successful}/{len(self.topics)} images")
        self.finished.emit(downloaded)

    def _search_single(self, query):
        try:
            encoded = urllib.parse.quote(query)
            url = f"{self.search_server}/search/{encoded}?per_page=5"
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            if is_authenticated():
                headers.update(get_auth_headers())
            resp = self.session.get(url, headers=headers, timeout=8)
            if resp.status_code == 200:
                results = resp.json().get('results', [])
                return results[0] if results else None
            return None
        except Exception:
            return None

    def _download_single(self, image_info, topic, idx):
        url = image_info.get('url', '')
        if not url:
            return None
        try:
            filename = hashlib.md5(url.encode()).hexdigest() + f"_{idx}.jpg"
            filepath = os.path.join(self.images_dir, filename)
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            r = self.session.get(url, headers=headers, timeout=15, stream=True)
            if r.status_code == 200:
                with open(filepath, 'wb') as f:
                    for chunk in r.iter_content(1024):
                        f.write(chunk)
                pixmap = QPixmap(filepath)
                if not pixmap.isNull():
                    return filepath
                else:
                    os.remove(filepath)
                    return None
            return None
        except Exception:
            return None

class AILessonDialog(QDialog):
    def __init__(self, parent=None, server_url=None):
        super().__init__(parent)
        self.setWindowTitle("AI Lesson Generator")
        self.setModal(True)
        self.setGeometry(100,100,AI_LESSON_DIALOG_WIDTH,AI_LESSON_DIALOG_HEIGHT)
        self.drawing_app = parent
        self.server_url = server_url or LESSON_SERVER_URL
        self.session = requests.Session()
        self.session.verify = VERIFY_SSL
        debug_log('INFO', "AILessonDialog initialized", f"server={self.server_url}")
        self.setup_ui()
        self.apply_styles()

    def apply_styles(self):
        self.setStyleSheet("""
            QDialog { background-color: #f8f9fa; border-radius:16px; }
            QLabel { color: #212529; font-size:13px; }
            QLineEdit { border:1px solid #ced4da; border-radius:8px; padding:8px 12px; font-size:14px; background:white; }
            QLineEdit:focus { border-color:#80bdff; }
            QPushButton { border-radius:8px; padding:8px 16px; font-size:14px; font-weight:500; }
            QPushButton#generate_btn { background:#007bff; color:white; border:none; }
            QPushButton#generate_btn:hover { background:#0069d9; }
            QPushButton#generate_btn:disabled { background:#6c757d; }
            QPushButton#cancel_btn { background:#6c757d; color:white; border:none; }
            QPushButton#cancel_btn:hover { background:#5a6268; }
            QProgressBar { border:1px solid #ced4da; border-radius:8px; text-align:center; height:20px; background:#e9ecef; }
            QProgressBar::chunk { background:#007bff; border-radius:8px; }
            QLabel#word_count_label { font-size:11px; color:#6c757d; }
        """)

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(20,20,20,20)
        star_label = QLabel()
        star_pixmap = get_star_pixmap(120)
        star_label.setPixmap(star_pixmap)
        star_label.setAlignment(Qt.AlignCenter)
        star_label.setFixedHeight(130)
        layout.addWidget(star_label)
        title_layout = QHBoxLayout()
        title_layout.addWidget(QLabel("Lesson Name:"))
        self.lesson_input = QLineEdit()
        self.lesson_input.setPlaceholderText("Enter lesson name (max 6 words)...")
        self.lesson_input.textChanged.connect(self.on_text_changed)
        title_layout.addWidget(self.lesson_input)
        self.word_count_label = QLabel("0/6 words")
        self.word_count_label.setObjectName("word_count_label")
        title_layout.addWidget(self.word_count_label)
        layout.addLayout(title_layout)
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setFixedHeight(20)
        layout.addWidget(self.progress_bar)
        button_layout = QHBoxLayout()
        self.generate_btn = QPushButton("Generate Lesson")
        self.generate_btn.setObjectName("generate_btn")
        self.generate_btn.clicked.connect(self.generate_lesson)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setObjectName("cancel_btn")
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addStretch()
        button_layout.addWidget(self.cancel_btn)
        button_layout.addWidget(self.generate_btn)
        layout.addLayout(button_layout)

    def on_text_changed(self, text):
        words = text.split()
        count = len(words)
        self.word_count_label.setText(f"{count}/6 words")
        self.word_count_label.setStyleSheet("color: #dc3545; font-size:11px;" if count>6 else "color: #6c757d; font-size:11px;")

    def generate_lesson(self):
        lesson_name = self.lesson_input.text().strip()
        if not lesson_name:
            QMessageBox.warning(self, "Warning", "Please enter a lesson name")
            return
        if len(lesson_name.split()) > 6:
            QMessageBox.warning(self, "Warning", "Lesson name must not exceed 6 words")
            return
        if not is_authenticated():
            QMessageBox.warning(self, "Authentication Required", "Please log in first.")
            return
        reply = QMessageBox.question(self, "Confirm", "Current board will be cleared. Continue?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.No:
            return
        self.generate_btn.setEnabled(False)
        self.cancel_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.lesson_input.setEnabled(False)
        self.progress_bar.setValue(20)
        self.ai_generator = AILessonGenerator(lesson_name, server_url=self.server_url)
        self.ai_generator.lesson_generated.connect(self.handle_ai_response)
        self.ai_generator.start()

    def handle_ai_response(self, explanation, summary, image_topics, success, message):
        self.progress_bar.setValue(50)
        if not success:
            self.progress_bar.setVisible(False)
            self.generate_btn.setEnabled(True)
            self.cancel_btn.setEnabled(True)
            self.lesson_input.setEnabled(True)
            QMessageBox.warning(self, "Error", message)
            return
        self.lesson_data = {'explanation': explanation, 'summary': summary, 'image_topics': image_topics}
        self.progress_bar.setValue(70)
        self.image_worker = ImageFetchWorker(image_topics)
        self.image_worker.finished.connect(self.handle_images_fetched)
        self.image_worker.start()

    def handle_images_fetched(self, image_paths):
        self.progress_bar.setValue(90)
        self.image_paths = [p for p in image_paths if p is not None]
        if not self.image_paths:
            QMessageBox.warning(self, "Warning", "No images could be downloaded. Continuing with text only.")
        self.finalize_lesson_creation()

    def finalize_lesson_creation(self):
        self.clear_board()
        if hasattr(self, 'image_paths') and self.image_paths:
            self.add_images_to_board()
        self.add_text_to_board()
        self.progress_bar.setValue(100)
        QMessageBox.information(self, "Success", "Lesson created successfully!")
        self.accept()

    def clear_board(self):
        self.drawing_app.paths.clear()
        self.drawing_app.current_path = None
        self.drawing_app.current_shape = None
        self.drawing_app.current_text = None
        self.drawing_app.current_image = None
        self.drawing_app.moving_image = None
        self.drawing_app.moving_text = None
        self.drawing_app.drawing = False
        self.drawing_app.canvas.update()

    def add_images_to_board(self):
        canvas = self.drawing_app.canvas
        cw = canvas.width()
        ch = canvas.height()
        positions = [
            {"width_ratio":0.25, "x":20, "y":ch-200-20},
            {"width_ratio":0.3, "x":cw-300-20, "y":60},
            {"width_ratio":0.2, "x":cw-200-20, "y":ch-150-20}
        ]
        for i, path in enumerate(self.image_paths[:3]):
            if not os.path.exists(path):
                continue
            pixmap = QPixmap(path)
            if pixmap.isNull():
                continue
            config = positions[i]
            iw = int(cw * config["width_ratio"])
            aspect = pixmap.height()/pixmap.width()
            ih = int(iw*aspect)
            max_heights = [200,250,150]
            if ih > max_heights[i]:
                ih = max_heights[i]
                iw = int(ih/aspect)
            img_data = {
                "type":"image",
                "position":{"x":config["x"], "y":config["y"]},
                "size":{"width":iw, "height":ih},
                "file_path":path,
                "original_pixmap":pixmap,
                "original_size":{"width":pixmap.width(),"height":pixmap.height()},
                "original_aspect":aspect,
                "quality":"high"
            }
            self.drawing_app.paths.append({"type":"image","data":img_data})

    def add_text_to_board(self):
        explanation = self.lesson_data['explanation']
        summary = self.lesson_data['summary']
        canvas = self.drawing_app.canvas
        cw = canvas.width()
        ch = canvas.height()
        # Title
        title_font = QFont("Arial",24,QFont.Bold)
        metrics = QFontMetrics(title_font)
        tw = metrics.horizontalAdvance(summary)
        tx = (cw - tw)//2
        title_data = {"type":"text","position":{"x":tx,"y":40},"text":summary,"color":"#0066CC","font":"Arial","size":24,"scale":1.0}
        self.drawing_app.paths.append({"type":"text","data":title_data})
        # Body
        font = QFont("Arial",14)
        metrics = QFontMetrics(font)
        avail = int(cw*0.7)
        words = explanation.split()
        lines=[]; current=""
        for w in words:
            test = current + (" " if current else "") + w
            if metrics.horizontalAdvance(test) <= avail:
                current = test
            else:
                if current:
                    lines.append(current)
                current = w
        if current:
            lines.append(current)
        line_h = metrics.height()+5
        total_h = len(lines)*line_h
        start_y = (ch-total_h)//2
        for i,line in enumerate(lines):
            lw = metrics.horizontalAdvance(line)
            x = (cw-lw)//2
            y = start_y + i*line_h
            data = {"type":"text","position":{"x":x,"y":y},"text":line,"color":"#000000","font":"Arial","size":14,"scale":1.0}
            self.drawing_app.paths.append({"type":"text","data":data})
        self.drawing_app.canvas.update()

    def reject(self):
        super().reject()

class ImageSearchDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Image Search - Server")
        self.setModal(True)
        self.setGeometry(100,100,800,500)
        self.selected_image_path = None
        self.image_downloader = ImageDownloader()
        self.drawing_app = parent
        self.search_server_url = getattr(parent, 'search_server_url', SEARCH_SERVER_URL) if parent else SEARCH_SERVER_URL
        self.session = requests.Session()
        self.session.verify = VERIFY_SSL
        debug_log('INFO', "ImageSearchDialog initialized", f"server={self.search_server_url}")
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Enter image topic...")
        self.search_input.returnPressed.connect(self.search_images)
        self.images_count = QSpinBox()
        self.images_count.setRange(1,20)
        self.images_count.setValue(8)
        self.search_button = QPushButton("Search")
        self.search_button.clicked.connect(self.search_images)
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(QLabel("Number of images:"))
        search_layout.addWidget(self.images_count)
        search_layout.addWidget(self.search_button)
        search_layout.addStretch()
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.scroll_area = QScrollArea()
        self.scroll_widget = QWidget()
        self.images_layout = QHBoxLayout(self.scroll_widget)
        self.images_layout.setSpacing(5)
        self.scroll_area.setWidget(self.scroll_widget)
        self.scroll_area.setWidgetResizable(True)
        button_layout = QHBoxLayout()
        self.close_button = QPushButton("Close")
        self.close_button.clicked.connect(self.reject)
        self.insert_button = QPushButton("Insert Selected Image")
        self.insert_button.clicked.connect(self.accept)
        self.insert_button.setEnabled(False)
        button_layout.addWidget(self.insert_button)
        button_layout.addWidget(self.close_button)
        layout.addLayout(search_layout)
        layout.addWidget(self.progress_bar)
        layout.addWidget(self.scroll_area)
        layout.addLayout(button_layout)
        self.image_labels = []
        self.image_urls = []

    def search_images(self):
        query = self.search_input.text().strip()
        if not query:
            QMessageBox.warning(self, "Warning", "Please enter a search topic")
            return
        if not is_authenticated():
            QMessageBox.warning(self, "Authentication Required", "Please log in first.")
            return
        self.search_button.setEnabled(False)
        self.search_button.setText("Searching...")
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.clear_previous_results()
        per_page = self.images_count.value()
        self.search_thread = ImageSearchThread(query, per_page, search_server_url=self.search_server_url)
        self.search_thread.search_finished.connect(self.handle_search_results)
        self.search_thread.progress_updated.connect(self.progress_bar.setValue)
        self.search_thread.start()

    def clear_previous_results(self):
        for i in reversed(range(self.images_layout.count())):
            item = self.images_layout.itemAt(i)
            if item.widget():
                item.widget().deleteLater()
        self.image_labels.clear()
        self.image_urls.clear()
        self.selected_image_path = None
        self.insert_button.setEnabled(False)

    def handle_search_results(self, image_urls, success, message):
        self.search_button.setEnabled(True)
        self.search_button.setText("Search")
        self.progress_bar.setVisible(False)
        if not success:
            QMessageBox.warning(self, "Error", message)
            return
        if not image_urls:
            QMessageBox.information(self, "No results", message)
            return
        self.image_urls = image_urls
        self.display_images()

    def display_images(self):
        for i, img_data in enumerate(self.image_urls):
            container = QVBoxLayout()
            container.setSpacing(2)
            info = QLabel(f"Photographer: {img_data.get('photographer','Unknown')}")
            info.setStyleSheet("color:#666; font-size:10px;")
            info.setFixedHeight(15)
            label = QLabel()
            label.setMinimumSize(150,100)
            label.setMaximumSize(200,150)
            label.setStyleSheet("border:1px solid #ddd; background:#f9f9f9; border-radius:5px; padding:5px;")
            label.setAlignment(Qt.AlignCenter)
            label.setText("Loading...")
            label.mousePressEvent = lambda event, idx=i: self.select_image(idx)
            container.addWidget(info)
            container.addWidget(label)
            w = QWidget()
            w.setLayout(container)
            w.setFixedWidth(180)
            self.images_layout.addWidget(w)
            self.image_labels.append(label)
            self.download_image(label, img_data.get('url',''), i)

    def download_image(self, label, image_url, index):
        def handle(pixmap, success, msg):
            try:
                if success and pixmap and not pixmap.isNull():
                    scaled = pixmap.scaled(150,100,Qt.KeepAspectRatio,Qt.SmoothTransformation)
                    label.setPixmap(scaled)
                else:
                    label.setText("Download failed")
            except RuntimeError:
                pass
        self.image_downloader.download_image(QUrl(image_url), handle)

    def select_image(self, index):
        if 0 <= index < len(self.image_urls):
            url = self.image_urls[index].get('url','')
            self.download_and_save_image(url, index)

    def download_and_save_image(self, image_url, index):
        def handle(pixmap, success, msg):
            if success and not pixmap.isNull():
                os.makedirs("downloaded_images", exist_ok=True)
                filename = hashlib.md5(image_url.encode()).hexdigest() + "_high_quality.jpg"
                filepath = os.path.join("downloaded_images", filename)
                if pixmap.save(filepath, "JPG", quality=95):
                    self.selected_image_path = filepath
                    self.insert_button.setEnabled(True)
                    self.add_image_to_board_moving(filepath)
                    QMessageBox.information(self, "Downloaded", "Image saved with high quality! Click to place.")
            else:
                QMessageBox.warning(self, "Error", f"Failed to download: {msg}")
        self.image_downloader.download_image(QUrl(image_url), handle)

    def add_image_to_board_moving(self, image_path):
        image = QImage(image_path)
        if image.isNull():
            return
        pixmap = QPixmap.fromImage(image)
        cursor_pos = self.drawing_app.canvas.mapFromGlobal(QCursor.pos())
        orig_w = pixmap.width()
        orig_h = pixmap.height()
        max_size=600; min_size=200
        if orig_w > orig_h:
            w = min(max_size, orig_w)
            scale = w/orig_w
            h = int(orig_h*scale)
            if h < min_size:
                h=min_size; w=int(orig_w*(h/orig_h))
        else:
            h = min(max_size, orig_h)
            scale = h/orig_h
            w = int(orig_w*scale)
            if w < min_size:
                w=min_size; h=int(orig_h*(w/orig_w))
        self.drawing_app.current_image = {
            "type":"image",
            "position":{"x":cursor_pos.x()-w/2, "y":cursor_pos.y()-h/2},
            "size":{"width":w, "height":h},
            "file_path":image_path,
            "original_pixmap":pixmap,
            "original_size":{"width":orig_w,"height":orig_h},
            "original_aspect":w/h,
            "quality":"high"
        }
        self.drawing_app.drawing = True
        self.drawing_app.moving_image = {"type":"image","data":self.drawing_app.current_image}
        self.drawing_app.canvas.update()
        self.drawing_app.canvas.setCursor(Qt.ClosedHandCursor)
        self.accept()

class GraphGeneratorDialog(QDialog):
    def __init__(self, parent=None, entrance='right'):
        super().__init__(parent)
        self.setWindowTitle("Graph Generator")
        self.setModal(True)
        self.resize(860,560)
        self.setMinimumWidth(720)
        self.drawing_app = parent
        self.entrance = entrance
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self._entrance_anim = QPropertyAnimation(self, b"geometry")
        self._entrance_anim.setDuration(360)
        self._entrance_anim.setEasingCurve(QEasingCurve.OutCubic)
        self._animated = False
        self._exit_anim = QPropertyAnimation(self, b"geometry")
        self._exit_anim.setDuration(260)
        self._exit_anim.setEasingCurve(QEasingCurve.InCubic)
        self._exiting = False
        debug_log('INFO', "GraphGeneratorDialog initialized")
        self.setup_ui()

    def setup_ui(self):
        self.container = QWidget(self)
        self.container.setObjectName("graphContainer")
        self.container.setStyleSheet("background:#ffffff; border-radius:8px; border:1px solid #e6e6e6;")
        main = QVBoxLayout(self)
        main.setContentsMargins(0,0,0,0)
        main.addWidget(self.container)
        cl = QVBoxLayout(self.container)
        cl.setContentsMargins(0,0,0,0)
        cl.setSpacing(0)

        header = QWidget()
        header.setStyleSheet("background:#f8f9fa; border-top-left-radius:8px; border-top-right-radius:8px; border-bottom:1px solid #e6e6e6;")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(12,10,12,10)
        title = QLabel("Graph Generator")
        title.setStyleSheet("font-size:14px; font-weight:600; color:#0077be;")
        hl.addWidget(title); hl.addStretch()
        self.close_btn = QPushButton("×")
        self.close_btn.setFixedSize(24,24)
        self.close_btn.setStyleSheet("background:transparent; border:1px solid #d1d1d1; border-radius:12px; font-size:14px; color:#7f8c8d;")
        self.close_btn.setStyleSheet(self.close_btn.styleSheet() + "QPushButton:hover { background:#e74c3c; color:white; border-color:#e74c3c; }")
        self.close_btn.clicked.connect(self.reject)
        hl.addWidget(self.close_btn)
        cl.addWidget(header)

        body = QWidget()
        bl = QVBoxLayout(body)
        bl.setContentsMargins(12,12,12,12)
        bl.setSpacing(10)

        # Chart type
        chart_layout = QHBoxLayout()
        chart_layout.addWidget(QLabel("Chart Type:"))
        self.chart_type = QComboBox()
        self.chart_type.addItems(["Line","Bar","Pie","Scatter"])
        self.chart_type.setMinimumHeight(28)
        self.chart_type.setStyleSheet("background:white; border:1px solid #d1d1d1; border-radius:5px; padding:6px 8px; color:#0077be; font-weight:bold;")
        chart_layout.addWidget(self.chart_type)
        bl.addLayout(chart_layout)

        # Import data
        import_layout = QHBoxLayout()
        import_layout.addWidget(QLabel("Import Data:"))
        self.import_btn = QPushButton()
        self.import_btn.setFixedSize(50,50)
        self.import_btn.setCursor(Qt.PointingHandCursor)
        self.import_btn.setToolTip("Import data from Excel or CSV file")
        self.import_btn.clicked.connect(self.show_import_menu)
        self.import_btn.setStyleSheet("""
            QPushButton { border:3px solid #006400; border-radius:25px; background: qradialgradient(cx:0.5, cy:0.5, radius:0.5, fx:0.5, fy:0.5, stop:0 rgba(0,255,127,150), stop:0.5 rgba(32,178,170,180), stop:1 rgba(0,100,0,200)); font-size:16px; font-weight:bold; color:white; }
            QPushButton:hover { border:3px solid #00FF00; background: qradialgradient(cx:0.5, cy:0.5, radius:0.5, fx:0.5, fy:0.5, stop:0 rgba(0,255,127,200), stop:0.5 rgba(64,224,208,220), stop:1 rgba(0,128,0,240)); }
        """)
        self.import_btn.setText("📊")
        import_layout.addWidget(self.import_btn)
        import_layout.addStretch()
        bl.addLayout(import_layout)

        # Title and axes
        title_layout = QHBoxLayout()
        title_layout.addWidget(QLabel("Chart Title:"))
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Enter chart title...")
        self.title_input.setMinimumHeight(28)
        self.title_input.setStyleSheet("background:white; border:1px solid #d1d1d1; border-radius:5px; padding:6px 8px; color:#0077be; font-weight:bold;")
        title_layout.addWidget(self.title_input)
        bl.addLayout(title_layout)

        axes_layout = QHBoxLayout()
        axes_layout.addWidget(QLabel("X-Axis:"))
        self.x_label = QLineEdit()
        self.x_label.setPlaceholderText("X-axis label")
        self.x_label.setMinimumHeight(28)
        self.x_label.setStyleSheet("background:white; border:1px solid #d1d1d1; border-radius:5px; padding:6px 8px; color:#0077be; font-weight:bold;")
        axes_layout.addWidget(self.x_label)
        axes_layout.addWidget(QLabel("Y-Axis:"))
        self.y_label = QLineEdit()
        self.y_label.setPlaceholderText("Y-axis label")
        self.y_label.setMinimumHeight(28)
        self.y_label.setStyleSheet("background:white; border:1px solid #d1d1d1; border-radius:5px; padding:6px 8px; color:#0077be; font-weight:bold;")
        axes_layout.addWidget(self.y_label)
        bl.addLayout(axes_layout)

        # Data table
        bl.addWidget(QLabel("Data:"))
        self.data_table = QTableWidget(5,2)
        self.data_table.setHorizontalHeaderLabels(["X","Y"])
        self.data_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.data_table.setStyleSheet("border:1px solid #e6e6e6; border-radius:4px; color:#0077be; font-weight:bold;")
        sample = [("January","10"),("February","15"),("March","20"),("April","25"),("May","30")]
        for i,(x,y) in enumerate(sample):
            self.data_table.setItem(i,0,QTableWidgetItem(x))
            self.data_table.setItem(i,1,QTableWidgetItem(y))
        bl.addWidget(self.data_table)

        # Table buttons
        tb = QHBoxLayout()
        add_row = QPushButton("Add Row")
        add_row.setStyleSheet("background:#3498db; color:white; border:none; border-radius:5px; padding:6px 12px; font-weight:bold;")
        add_row.clicked.connect(self.add_row)
        remove_row = QPushButton("Remove Row")
        remove_row.setStyleSheet("background:#95a5a6; color:white; border:none; border-radius:5px; padding:6px 12px; font-weight:bold;")
        remove_row.clicked.connect(self.remove_row)
        tb.addWidget(add_row); tb.addWidget(remove_row)
        bl.addLayout(tb)

        # Action buttons
        bw = QWidget()
        bwl = QHBoxLayout(bw)
        bwl.setContentsMargins(0,0,0,0)
        bwl.setSpacing(8)
        self.generate_btn = QPushButton("Generate Graph")
        self.generate_btn.setStyleSheet("background:#2ecc71; color:white; border:none; border-radius:5px; padding:6px 12px;")
        self.generate_btn.clicked.connect(self.generate_graph)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setStyleSheet("background:#95a5a6; color:white; border:none; border-radius:5px; padding:6px 12px;")
        self.cancel_btn.clicked.connect(self.reject)
        bwl.addStretch()
        bwl.addWidget(self.cancel_btn)
        bwl.addWidget(self.generate_btn)
        bl.addWidget(bw)
        cl.addWidget(body)

    def showEvent(self, event):
        super().showEvent(event)
        if not self._animated:
            try:
                self.animate_entrance(self.entrance)
            except:
                pass
            self._animated = True

    def animate_entrance(self, mode='right'):
        try:
            parent = self.parent()
            if parent:
                parent_rect = parent.frameGeometry()
                parent_top_left = parent.mapToGlobal(QPoint(0,0))
                parent_geo = QRect(parent_top_left.x(), parent_top_left.y(), parent_rect.width(), parent_rect.height())
            else:
                screen = QApplication.primaryScreen()
                parent_geo = screen.availableGeometry()
        except:
            screen = QApplication.primaryScreen()
            parent_geo = screen.availableGeometry()
        w=self.width(); h=self.height()
        margin=18
        if mode=='bottom':
            end_x = parent_geo.x() + (parent_geo.width()-w)//2
            end_y = parent_geo.y() + parent_geo.height() - h - margin
            start_rect = QRect(end_x, parent_geo.y()+parent_geo.height()+10, w, h)
            end_rect = QRect(end_x, end_y, w, h)
        else:
            end_x = parent_geo.x() + parent_geo.width() - w - margin
            end_y = parent_geo.y() + margin
            start_rect = QRect(parent_geo.x()+parent_geo.width()+10, end_y, w, h)
            end_rect = QRect(end_x, end_y, w, h)
        try:
            self.setGeometry(start_rect)
            self._entrance_anim.stop()
            self._entrance_anim.setStartValue(start_rect)
            self._entrance_anim.setEndValue(end_rect)
            self._entrance_anim.start()
        except:
            self.setGeometry(end_rect)

    def close_with_animation(self):
        if self._exiting:
            return
        self._exiting = True
        try:
            parent = self.parent()
            if parent:
                parent_rect = parent.frameGeometry()
                parent_top_left = parent.mapToGlobal(QPoint(0,0))
                parent_geo = QRect(parent_top_left.x(), parent_top_left.y(), parent_rect.width(), parent_rect.height())
            else:
                screen = QApplication.primaryScreen()
                parent_geo = screen.availableGeometry()
        except:
            screen = QApplication.primaryScreen()
            parent_geo = screen.availableGeometry()
        start_rect = self.geometry()
        end_rect = QRect(start_rect.x(), parent_geo.y()+parent_geo.height()+30, start_rect.width(), start_rect.height())
        try:
            self._exit_anim.stop()
            self._exit_anim.setStartValue(start_rect)
            self._exit_anim.setEndValue(end_rect)
            self._exit_anim.finished.connect(self._on_exit_finished)
            self._exit_anim.start()
        except:
            super().reject()
            self._exiting = False

    def _on_exit_finished(self):
        try:
            super().reject()
        finally:
            self._exiting = False

    def reject(self):
        if self._exiting:
            return
        try:
            self.close_with_animation()
        except:
            super().reject()

    def add_row(self):
        self.data_table.insertRow(self.data_table.rowCount())

    def remove_row(self):
        row = self.data_table.currentRow()
        if row >= 0:
            self.data_table.removeRow(row)

    def show_import_menu(self):
        menu = QMenu(self)
        excel_action = QAction("📗 Import from Excel (.xlsx, .xls)", self)
        excel_action.triggered.connect(lambda: self.import_data('excel'))
        menu.addAction(excel_action)
        csv_action = QAction("📄 Import from CSV (.csv)", self)
        csv_action.triggered.connect(lambda: self.import_data('csv'))
        menu.addAction(csv_action)
        btn_pos = self.import_btn.mapToGlobal(QPoint(0,self.import_btn.height()))
        menu.exec(btn_pos)

    def import_data(self, file_type):
        try:
            if file_type == 'excel':
                file_filter = "Excel Files (*.xlsx *.xls);;All Files (*)"
            else:
                file_filter = "CSV Files (*.csv);;All Files (*)"
            file_path, _ = QFileDialog.getOpenFileName(self, "Select File", "", file_filter)
            if not file_path:
                return
            if file_type == 'excel':
                try:
                    df = pd.read_excel(file_path, engine='openpyxl')
                except:
                    df = pd.read_excel(file_path, engine='xlrd')
            else:
                try:
                    df = pd.read_csv(file_path, encoding='utf-8')
                except:
                    df = pd.read_csv(file_path, sep=';', encoding='utf-8')
            if df.empty:
                QMessageBox.warning(self, "Error", "File is empty.")
                return
            self.process_imported_data(df, file_path)
        except Exception as e:
            QMessageBox.critical(self, "Import Error", str(e))

    def process_imported_data(self, df, file_path):
        rows, cols = df.shape
        if rows==0 or cols==0:
            QMessageBox.warning(self, "Empty Data", "No valid data.")
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("Select Data Columns")
        dialog.setFixedSize(400,350)
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel(f"File: {os.path.basename(file_path)}"))
        layout.addWidget(QLabel(f"Dimensions: {rows} rows, {cols} columns"))
        layout.addWidget(QLabel("\nSelect columns for X and Y axes:"))
        x_combo = QComboBox()
        y_combo = QComboBox()
        x_combo.addItem("(Use Row Numbers)")
        y_combo.addItem("(Use Row Numbers)")
        for col in df.columns:
            x_combo.addItem(str(col))
            y_combo.addItem(str(col))
        if cols >= 2:
            x_combo.setCurrentIndex(1)
            y_combo.setCurrentIndex(2)
        form = QFormLayout()
        form.addRow("X-Axis Column:", x_combo)
        form.addRow("Y-Axis Column:", y_combo)
        layout.addLayout(form)
        options = QWidget()
        opt_layout = QVBoxLayout(options)
        self.first_row_header = QCheckBox("First row contains column names")
        self.first_row_header.setChecked(True)
        opt_layout.addWidget(self.first_row_header)
        self.limit_rows = QCheckBox(f"Limit to first {min(100, rows)} rows")
        self.limit_rows.setChecked(rows>100)
        opt_layout.addWidget(self.limit_rows)
        layout.addWidget(options)
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(dialog.accept)
        button_box.rejected.connect(dialog.reject)
        layout.addWidget(button_box)
        if dialog.exec() == QDialog.Accepted:
            self.apply_imported_data(df, x_combo.currentText(), y_combo.currentText())

    def apply_imported_data(self, df, x_col, y_col):
        try:
            x_col_clean = x_col.split(' [')[0] if ' [' in x_col else x_col
            y_col_clean = y_col.split(' [')[0] if ' [' in y_col else y_col
            use_row_numbers_x = (x_col_clean == "(Use Row Numbers)")
            use_row_numbers_y = (y_col_clean == "(Use Row Numbers)")
            max_rows = 100 if self.limit_rows.isChecked() else len(df)
            data = df.head(max_rows)
            self.data_table.clearContents()
            self.data_table.setRowCount(0)
            self.data_table.setRowCount(len(data))
            for i, (idx, row) in enumerate(data.iterrows()):
                if use_row_numbers_x:
                    xv = str(i+1)
                else:
                    xv = str(row[x_col_clean]) if x_col_clean in row else ""
                if use_row_numbers_y:
                    yv = str(i+1)
                else:
                    yv = str(row[y_col_clean]) if y_col_clean in row else ""
                self.data_table.setItem(i,0,QTableWidgetItem(xv))
                self.data_table.setItem(i,1,QTableWidgetItem(yv))
            self.data_table.resizeRowsToContents()
            if not use_row_numbers_x and x_col_clean != "(Use Row Numbers)":
                self.x_label.setText(x_col_clean)
            if not use_row_numbers_y and y_col_clean != "(Use Row Numbers)":
                self.y_label.setText(y_col_clean)
            QMessageBox.information(self, "Success", f"Imported {len(data)} data points.")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def generate_graph(self):
        x_data=[]; y_data=[]
        for row in range(self.data_table.rowCount()):
            x_item = self.data_table.item(row,0)
            y_item = self.data_table.item(row,1)
            if x_item and y_item and x_item.text().strip() and y_item.text().strip():
                x_data.append(x_item.text().strip())
                try:
                    y_data.append(float(y_item.text().strip().replace(',','')))
                except:
                    QMessageBox.warning(self, "Error", f"Invalid number at row {row+1}")
                    return
        if len(x_data) < 2:
            QMessageBox.warning(self, "Error", "Need at least 2 data points.")
            return
        try:
            plt.figure(figsize=(10,6), dpi=150)
            plt.rcParams['font.family'] = ['Arial','DejaVu Sans','sans-serif']
            chart = self.chart_type.currentText()
            title = self.title_input.text() or "Chart"
            xl = self.x_label.text() or "X-Axis"
            yl = self.y_label.text() or "Y-Axis"
            if chart == "Line":
                plt.plot(x_data, y_data, marker='o', linewidth=2, markersize=8)
            elif chart == "Bar":
                plt.bar(x_data, y_data, color='skyblue', edgecolor='navy', alpha=0.8, linewidth=1.5)
            elif chart == "Pie":
                plt.pie(y_data, labels=x_data, autopct='%1.1f%%', startangle=90)
                plt.axis('equal')
            elif chart == "Scatter":
                plt.scatter(range(len(x_data)), y_data, s=100, alpha=0.8)
                plt.xticks(range(len(x_data)), x_data)
            tc = '#2c3e50'
            plt.title(title, fontsize=14, fontweight='bold', pad=15, color=tc)
            if chart != "Pie":
                plt.xlabel(xl, fontsize=12, labelpad=10, color=tc)
                plt.ylabel(yl, fontsize=12, labelpad=10, color=tc)
                plt.grid(True, alpha=0.3, linewidth=0.5)
                ax = plt.gca()
                ax.tick_params(colors=tc)
                for spine in ax.spines.values():
                    spine.set_edgecolor('#dfe6ea')
            plt.tight_layout(pad=2.0)
            os.makedirs("graphs", exist_ok=True)
            timestamp = int(time.time())
            graph_path = os.path.join("graphs", f"graph_{timestamp}.png")
            bg = '#f1f8ff'
            plt.savefig(graph_path, dpi=150, bbox_inches='tight', facecolor=bg, edgecolor='none')
            plt.close()
            if not os.path.exists(graph_path) or os.path.getsize(graph_path)==0:
                QMessageBox.critical(self, "Error", "Failed to save graph.")
                return
            self.add_graph_to_board(graph_path)
            QMessageBox.information(self, "Success", "Graph generated and added to board!")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate graph: {str(e)}")

    def add_graph_to_board(self, graph_path):
        pixmap = QPixmap(graph_path)
        if pixmap.isNull():
            QMessageBox.warning(self, "Error", "Failed to load graph image.")
            return
        canvas = self.drawing_app.canvas
        cw = canvas.width(); ch=canvas.height()
        ow = pixmap.width(); oh = pixmap.height()
        max_w = int(cw*0.7); max_h = int(ch*0.7)
        if ow > max_w or oh > max_h:
            scale = min(max_w/ow, max_h/oh)
            dw = int(ow*scale); dh = int(oh*scale)
        else:
            dw=ow; dh=oh
        px = (cw-dw)//2; py = (ch-dh)//2
        img_data = {
            "type":"image",
            "position":{"x":px,"y":py},
            "size":{"width":dw,"height":dh},
            "file_path":graph_path,
            "original_pixmap":pixmap,
            "original_size":{"width":ow,"height":oh},
            "original_aspect":ow/oh if oh>0 else 1.0,
            "quality":"high",
            "is_graph":True
        }
        self.drawing_app.paths.append({"type":"image","data":img_data})
        self.drawing_app.canvas.update()

# ====================================================================
# 12. MAIN APP (from app.py)
# ====================================================================

class DrawingApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")

        self.drawing = False
        self.current_tool = "pen"
        self.pen = QPen(Qt.black, 3, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
        self.current_path = None
        self.current_shape = None
        self.current_text = None
        self.current_image = None
        self.resizing_image = None
        self.moving_image = None
        self.moving_text = None
        self.current_moving_image = None
        self.current_moving_text = None
        self.paths = []

        self.server_url = SERVER_URL
        self.search_server_url = SEARCH_SERVER_URL
        self.lesson_server_url = LESSON_SERVER_URL

        self.is_shape_mode = False
        self.selected_shape_type = None
        self.last_cursor_tool = None
        self.is_dragging = False
        self.teacher_overlay = None

        self.cursor_images = {
            "pen":"icons/pen.png","rectangle":"icons/shapes.png","circle":"icons/shapes.png",
            "line":"icons/shapes.png","arrow":"icons/shapes.png","text":"icons/text.png",
            "eraser":"icons/eraser.png","triangle":"icons/shapes.png","image":"icons/addimg.png",
            "default":"icons/mouse.png","move":"icons/mouse.png","resize":"icons/mouse.png"
        }

        self.image_quality = {'graph_dpi':150, 'save_quality':95, 'display_scaling':Qt.SmoothTransformation, 'preserve_aspect_ratio':True}
        self.font_size_spin = None
        self.text_first_click = False
        self.image_first_click = False

        self.check_auth_status()
        self.init_ui()
        self.update_cursor_icon()
        self.init_timers()

    def check_auth_status(self):
        if is_authenticated():
            print(f"Authenticated as: {get_username()} (Room: {get_current_room()})")
        else:
            print("Not authenticated - login required for search features")

    def find_cursor_file(self, tool_name):
        filename_map = {"pen":"pen.png","rectangle":"shapes.png","circle":"shapes.png","line":"shapes.png",
                        "arrow":"shapes.png","triangle":"shapes.png","text":"text.png","eraser":"eraser.png",
                        "image":"addimg.png","default":"mouse.png","move":"mouse.png","resize":"mouse.png"}
        filename = filename_map.get(tool_name, "mouse.png")
        possible = [os.path.join("icons",filename), os.path.join("images",filename), filename,
                    os.path.join(os.path.dirname(__file__),"icons",filename),
                    os.path.join(os.path.dirname(__file__),"images",filename)]
        for p in possible:
            if os.path.exists(p):
                return p
        return None

    def update_cursor_icon(self, force_default=False):
        try:
            if force_default or self.is_dragging or self.moving_image or self.moving_text:
                cursor_type = "default"
            elif self.current_tool in self.cursor_images:
                cursor_type = self.current_tool
            else:
                cursor_type = "default"
            if hasattr(self, 'last_cursor_tool') and self.last_cursor_tool == cursor_type:
                return
            self.last_cursor_tool = cursor_type
            if hasattr(self, 'canvas') and self.canvas:
                self.canvas.unsetCursor()
            cursor_path = self.find_cursor_file(cursor_type)
            if cursor_path and os.path.exists(cursor_path):
                pixmap = QPixmap(cursor_path)
                if not pixmap.isNull():
                    hotspots = {"pen":(2,30),"eraser":(2,30),"text":(16,16),
                                "rectangle":(16,16),"circle":(16,16),"line":(16,16),
                                "arrow":(16,16),"triangle":(16,16),"image":(16,16),
                                "default":(1,1),"move":(1,1),"resize":(1,1)}
                    hotspot = hotspots.get(cursor_type, (1,1))
                    scaled = pixmap.scaled(32,32,Qt.KeepAspectRatio,Qt.SmoothTransformation)
                    cursor = QCursor(scaled, hotspot[0], hotspot[1])
                    self.canvas.setCursor(cursor)
                    return
            cursor_map = {"pen":Qt.CrossCursor,"text":Qt.IBeamCursor,"image":Qt.OpenHandCursor,
                          "eraser":Qt.CrossCursor,"default":Qt.ArrowCursor,"move":Qt.SizeAllCursor,
                          "resize":Qt.SizeFDiagCursor}
            self.canvas.setCursor(cursor_map.get(cursor_type, Qt.ArrowCursor))
        except Exception:
            try:
                self.canvas.setCursor(Qt.ArrowCursor)
            except:
                pass

    def init_ui(self):
        self.setContentsMargins(0,0,0,0)
        self.toolbar = ModernToolbar(self, self)
        self.toolbar.setStyleSheet("background-color:rgba(255,255,255,0.9); border-bottom:1px solid rgba(224,224,224,0.5); border-radius:16px 16px 0 0;")

        self.canvas_container = QWidget()
        self.canvas_container.setAttribute(Qt.WA_StyledBackground, True)
        self.canvas_container.setStyleSheet("background:transparent; border-radius:24px;")
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(40)
        shadow.setColor(QColor(0,0,0,60))
        shadow.setOffset(0,12)
        self.canvas_container.setGraphicsEffect(shadow)

        canvas_container_layout = QVBoxLayout(self.canvas_container)
        canvas_container_layout.setContentsMargins(0,0,0,0)
        canvas_container_layout.setSpacing(0)

        self.canvas = CanvasWidget(self, self)
        self.canvas.mousePressEvent = self.mouse_press
        self.canvas.mouseMoveEvent = self.mouse_move
        self.canvas.mouseReleaseEvent = self.mouse_release
        canvas_container_layout.addWidget(self.canvas)

        central_widget = QWidget()
        central_widget.setAttribute(Qt.WA_StyledBackground, True)
        central_widget.setStyleSheet("background:transparent;")
        central_layout = QVBoxLayout(central_widget)
        central_layout.setContentsMargins(25,15,25,25)
        central_layout.setSpacing(12)
        central_layout.addWidget(self.toolbar)
        central_layout.addWidget(self.canvas_container, 1)
        self.setCentralWidget(central_widget)

        # Create floating toolbar
        try:
            self.floating_toolbar = FloatingToolbar(self, self)
            self.floating_toolbar.reposition()
            self.floating_toolbar.show()
            self.floating_toolbar.raise_()
            self.floating_toolbar.setVisible(True)
        except Exception as e:
            print(f"Floating toolbar error: {e}")

        self.teacher_overlay = None
        self.update_window_title()
        self.statusBar().hide()

    def update_window_title(self):
        if is_authenticated():
            self.setWindowTitle(f"Professional Whiteboard - {get_username()} @ {get_current_room()}")
        else:
            self.setWindowTitle("Professional Whiteboard (Not Logged In)")

    def init_timers(self):
        self.save_timer = QTimer()
        self.save_timer.timeout.connect(self.save_state)
        self.save_timer.start(30000)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, 'canvas_container'):
            effect = self.canvas_container.graphicsEffect()
            if effect:
                effect.setBlurRadius(40)
        if hasattr(self, 'floating_toolbar') and self.floating_toolbar is not None:
            try:
                self.floating_toolbar.reposition()
                self.floating_toolbar.show()
                self.floating_toolbar.raise_()
            except:
                pass

    # Drawing methods
    def draw_path(self, painter, path_data):
        DrawingTools.draw_path(painter, path_data)
    def draw_cached_path(self, painter, path_data):
        DrawingTools.draw_path(painter, path_data)
    def draw_shape(self, painter, shape_data):
        DrawingTools.draw_shape(painter, shape_data)
    def draw_text(self, painter, text_data):
        DrawingTools.draw_text(painter, text_data)
    def draw_image(self, painter, image_data, show_frame=False):
        DrawingTools.draw_image(painter, image_data, show_frame)

    # Context menus
    def show_text_context_menu(self, text_item, global_pos):
        menu = QMenu(self)
        menu.setStyleSheet("QMenu { background:white; border:1px solid #ccc; border-radius:6px; padding:4px; } QMenu::item { padding:8px 25px; color:#2c3e50; font-size:12px; } QMenu::item:selected { background:#4A90E2; color:white; } QMenu::separator { height:1px; background:#e0e0e0; margin:4px 8px; }")
        size_menu = QMenu("Font Size", menu)
        slider_widget = QWidget()
        slider_layout = QVBoxLayout(slider_widget)
        slider_layout.setContentsMargins(10,5,10,5)
        size_slider = QSlider(Qt.Horizontal)
        size_slider.setRange(8,72)
        current = text_item["data"].get("size",12) * text_item["data"].get("scale",1.0)
        size_slider.setValue(int(current))
        size_slider.setFixedWidth(150)
        size_label = QLabel(f"Size: {int(current)}px")
        size_label.setAlignment(Qt.AlignCenter)
        def update_label(v):
            size_label.setText(f"Size: {v}px")
        def apply_size(v):
            orig = text_item["data"].get("size",12)
            if orig>0:
                text_item["data"]["scale"] = v/orig
                self.canvas.update()
        size_slider.valueChanged.connect(update_label)
        size_slider.sliderReleased.connect(lambda: apply_size(size_slider.value()))
        slider_layout.addWidget(size_slider); slider_layout.addWidget(size_label)
        action = QWidgetAction(size_menu); action.setDefaultWidget(slider_widget); size_menu.addAction(action)
        for s in [8,10,12,14,16,18,20,24,28,32,36,42,48,56,64,72]:
            act = QAction(f"{s}px", size_menu)
            act.triggered.connect(lambda checked=False, sz=s: self.set_text_preset_size(text_item, sz))
            size_menu.addAction(act)
        menu.addMenu(size_menu)
        menu.addSeparator()
        menu.addAction("Zoom In (+10%)", lambda: self.resize_text(text_item, 1.1))
        menu.addAction("Zoom Out (-10%)", lambda: self.resize_text(text_item, 0.9))
        menu.addAction("Reset to original size", lambda: self.reset_text_size(text_item))
        menu.addAction("Move", lambda: self.show_text_move_buttons(text_item))
        menu.addAction("Edit Text", lambda: self.edit_text(text_item))
        menu.addAction("Change Color", lambda: self.change_text_color(text_item))
        menu.addAction("Change Font", lambda: self.change_text_font(text_item))
        menu.addSeparator()
        menu.addAction("Delete Text", lambda: self.delete_text(text_item))
        menu.exec(global_pos)

    def show_image_context_menu(self, image_item, global_pos):
        menu = QMenu(self)
        menu.setStyleSheet("QMenu { background:white; border:1px solid #ccc; border-radius:6px; padding:4px; } QMenu::item { padding:8px 25px; color:#2c3e50; font-size:12px; } QMenu::item:selected { background:#4A90E2; color:white; } QMenu::separator { height:1px; background:#e0e0e0; margin:4px 8px; }")
        menu.addAction("Zoom In (+10%)", lambda: self.resize_image(image_item, 1.1))
        menu.addAction("Zoom Out (-10%)", lambda: self.resize_image(image_item, 0.9))
        menu.addAction("Reset to original size", lambda: self.reset_image_size(image_item))
        menu.addAction("Move", lambda: self.show_move_buttons(image_item))
        menu.addSeparator()
        menu.addAction("Delete Image", lambda: self.delete_image(image_item))
        menu.exec(global_pos)

    def set_text_preset_size(self, text_item, size):
        orig = text_item["data"].get("size",12)
        if orig>0:
            text_item["data"]["scale"] = size/orig
            self.canvas.update()

    def change_text_color(self, text_item):
        color = QColorDialog.getColor(QColor(text_item["data"].get("color","#000000")), self, "Select Text Color")
        if color.isValid():
            text_item["data"]["color"] = color.name()
            self.canvas.update()

    def change_text_font(self, text_item):
        font, ok = QFontDialog.getFont(QFont(text_item["data"].get("font","Arial"), text_item["data"].get("size",12)), self, "Select Font")
        if ok:
            text_item["data"]["font"] = font.family()
            self.canvas.update()

    def resize_text(self, text_item, factor):
        if "scale" not in text_item["data"]:
            text_item["data"]["scale"] = 1.0
        orig = text_item["data"].get("size",12)
        new_scale = max(0.5, min(5.0, text_item["data"]["scale"] * factor))
        actual = orig * new_scale
        if actual < 6:
            new_scale = 6/orig
        elif actual > 100:
            new_scale = 100/orig
        text_item["data"]["scale"] = new_scale
        self.canvas.update()

    def reset_text_size(self, text_item):
        if "scale" in text_item["data"]:
            text_item["data"]["scale"] = 1.0
            self.canvas.update()

    def edit_text(self, text_item):
        dialog = QDialog(self)
        dialog.setWindowTitle("Edit Text")
        dialog.setModal(True)
        dialog.setFixedSize(400,300)
        layout = QVBoxLayout(dialog)
        text_edit = QTextEdit()
        text_edit.setPlainText(text_item["data"]["text"])
        font = QFont(text_item["data"].get("font","Arial"), int(text_item["data"].get("size",12)*text_item["data"].get("scale",1.0)))
        text_edit.setFont(font)
        size_layout = QHBoxLayout()
        size_layout.addWidget(QLabel("Preview Size:"))
        preview_slider = QSlider(Qt.Horizontal)
        preview_slider.setRange(8,48)
        preview_slider.setValue(int(text_item["data"].get("size",12)*text_item["data"].get("scale",1.0)))
        preview_slider.setFixedWidth(150)
        preview_label = QLabel(f"{preview_slider.value()}px")
        def update_preview(v):
            preview_label.setText(f"{v}px")
            new_font = QFont(text_item["data"].get("font","Arial"), v)
            text_edit.setFont(new_font)
        preview_slider.valueChanged.connect(update_preview)
        size_layout.addWidget(preview_slider); size_layout.addWidget(preview_label); size_layout.addStretch()
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(dialog.accept)
        button_box.rejected.connect(dialog.reject)
        layout.addWidget(QLabel("Edit your text:"))
        layout.addWidget(text_edit)
        layout.addLayout(size_layout)
        layout.addWidget(button_box)
        if dialog.exec() == QDialog.Accepted:
            new_text = text_edit.toPlainText()
            if new_text:
                text_item["data"]["text"] = new_text
                preview_size = preview_slider.value()
                orig = text_item["data"].get("size",12)
                if orig>0:
                    text_item["data"]["scale"] = preview_size/orig
                self.canvas.update()

    def delete_text(self, text_item):
        if text_item in self.paths:
            self.paths.remove(text_item)
            self.canvas.update()
            self.hide_move_buttons()

    def show_text_move_buttons(self, text_item):
        if not hasattr(self, 'move_buttons'):
            self.move_buttons = {}
            for d, t in [('top','↑'),('bottom','↓'),('left','←'),('right','→')]:
                btn = QPushButton(t, self.canvas)
                btn.setFixedSize(30,30)
                btn.setStyleSheet("background:white; border:1px solid black; font-weight:bold;")
                btn.setStyleSheet(btn.styleSheet() + "QPushButton:hover { background:#e0e0e0; }")
                self.move_buttons[d] = btn
            self.move_buttons['top'].clicked.connect(lambda: self.move_text(text_item, 'top'))
            self.move_buttons['bottom'].clicked.connect(lambda: self.move_text(text_item, 'bottom'))
            self.move_buttons['left'].clicked.connect(lambda: self.move_text(text_item, 'left'))
            self.move_buttons['right'].clicked.connect(lambda: self.move_text(text_item, 'right'))
        font = QFont(text_item["data"].get("font","Arial"), text_item["data"].get("size",12)*text_item["data"].get("scale",1.0))
        metrics = QFontMetrics(font)
        tw = metrics.horizontalAdvance(text_item["data"]["text"])
        th = metrics.height()
        rect = QRectF(text_item["data"]["position"]["x"], text_item["data"]["position"]["y"]-th, tw, th)
        c = rect.center()
        self.move_buttons['top'].move(int(c.x()-15), int(rect.top()-35))
        self.move_buttons['bottom'].move(int(c.x()-15), int(rect.bottom()+5))
        self.move_buttons['left'].move(int(rect.left()-35), int(c.y()-15))
        self.move_buttons['right'].move(int(rect.right()+5), int(c.y()-15))
        for btn in self.move_buttons.values():
            btn.show()
        self.current_moving_text = text_item
        self.set_move_cursor()

    def move_text(self, text_item, direction):
        if not text_item: return
        amt = 10
        if direction=='top': text_item["data"]["position"]["y"] -= amt
        elif direction=='bottom': text_item["data"]["position"]["y"] += amt
        elif direction=='left': text_item["data"]["position"]["x"] -= amt
        elif direction=='right': text_item["data"]["position"]["x"] += amt
        self.canvas.update()
        if hasattr(self, 'move_buttons') and self.current_moving_text == text_item:
            self.show_text_move_buttons(text_item)

    def hide_move_buttons(self):
        if hasattr(self, 'move_buttons'):
            for btn in self.move_buttons.values():
                btn.hide()
            self.current_moving_image = None
            self.current_moving_text = None
            self.update_cursor_icon()

    def delete_image(self, image_item):
        if image_item in self.paths:
            self.paths.remove(image_item)
            self.canvas.update()
            self.hide_move_buttons()

    def show_move_buttons(self, image_item):
        if not hasattr(self, 'move_buttons'):
            self.move_buttons = {}
            for d,t in [('top','↑'),('bottom','↓'),('left','←'),('right','→')]:
                btn = QPushButton(t, self.canvas)
                btn.setFixedSize(30,30)
                btn.setStyleSheet("background:white; border:1px solid black; font-weight:bold;")
                btn.setStyleSheet(btn.styleSheet() + "QPushButton:hover { background:#e0e0e0; }")
                self.move_buttons[d] = btn
            self.move_buttons['top'].clicked.connect(lambda: self.move_image(image_item, 'top'))
            self.move_buttons['bottom'].clicked.connect(lambda: self.move_image(image_item, 'bottom'))
            self.move_buttons['left'].clicked.connect(lambda: self.move_image(image_item, 'left'))
            self.move_buttons['right'].clicked.connect(lambda: self.move_image(image_item, 'right'))
        rect = QRectF(image_item["data"]["position"]["x"], image_item["data"]["position"]["y"],
                      image_item["data"]["size"]["width"], image_item["data"]["size"]["height"])
        c = rect.center()
        self.move_buttons['top'].move(int(c.x()-15), int(rect.top()-35))
        self.move_buttons['bottom'].move(int(c.x()-15), int(rect.bottom()+5))
        self.move_buttons['left'].move(int(rect.left()-35), int(c.y()-15))
        self.move_buttons['right'].move(int(rect.right()+5), int(c.y()-15))
        for btn in self.move_buttons.values():
            btn.show()
        self.current_moving_image = image_item
        self.set_move_cursor()

    def move_image(self, image_item, direction):
        if not image_item: return
        amt=10
        if direction=='top': image_item["data"]["position"]["y"] -= amt
        elif direction=='bottom': image_item["data"]["position"]["y"] += amt
        elif direction=='left': image_item["data"]["position"]["x"] -= amt
        elif direction=='right': image_item["data"]["position"]["x"] += amt
        self.canvas.update()
        if hasattr(self,'move_buttons') and self.current_moving_image == image_item:
            self.show_move_buttons(image_item)

    def resize_image(self, image_item, factor):
        cw = image_item["data"]["size"]["width"]
        ch = image_item["data"]["size"]["height"]
        nw = max(10, cw*factor)
        nh = max(10, ch*factor)
        image_item["data"]["size"]["width"] = nw
        image_item["data"]["size"]["height"] = nh
        self.canvas.update()

    def reset_image_size(self, image_item):
        pixmap = image_item["data"].get("original_pixmap") or QPixmap(image_item["data"]["file_path"])
        if not pixmap.isNull():
            max_size=600
            w=pixmap.width(); h=pixmap.height()
            if w>h:
                if w>max_size:
                    h=int(h*max_size/w); w=max_size
            else:
                if h>max_size:
                    w=int(w*max_size/h); h=max_size
            image_item["data"]["size"]["width"] = w
            image_item["data"]["size"]["height"] = h
            image_item["data"]["original_aspect"] = w/h
            self.canvas.update()

    def set_tool(self, index):
        self.hide_move_buttons()
        tools = ["pen","rectangle","circle","line","arrow","text","eraser","triangle","image"]
        if index < len(tools):
            self.current_tool = tools[index]
            self.is_shape_mode = self.current_tool in SHAPE_TOOLS
            self.selected_shape_type = self.current_tool if self.is_shape_mode else None
            self.update_cursor_icon()

    def set_width(self, width):
        self.pen.setWidth(width)

    # Eraser methods
    def erase_at_position(self, pos):
        erased = False
        for i in range(len(self.paths)-1, -1, -1):
            item = self.paths[i]
            if item["type"] == "path":
                if self.is_point_near_path(pos, item["data"]):
                    del self.paths[i]; erased=True
            elif item["type"] == "shape":
                if self.is_point_near_shape(pos, item["data"]):
                    del self.paths[i]; erased=True
            elif item["type"] == "text":
                if self.is_point_near_text(pos, item["data"]):
                    del self.paths[i]; erased=True
            elif item["type"] == "image":
                if self.is_point_near_image(pos, item["data"]):
                    del self.paths[i]; erased=True
        if erased:
            self.canvas.update()
        return erased

    def is_point_near_path(self, pos, path_data):
        radius = self.pen.width()*2
        for p in path_data["points"]:
            if (pos.x()-p["x"])**2 + (pos.y()-p["y"])**2 < radius*radius:
                return True
        return False

    def is_point_near_shape(self, pos, shape_data):
        radius = self.pen.width()*2
        sx,sy,ex,ey = shape_data["start"]["x"],shape_data["start"]["y"],shape_data["end"]["x"],shape_data["end"]["y"]
        if shape_data["type"] == "rectangle":
            rect = QRectF(min(sx,ex), min(sy,ey), abs(ex-sx), abs(ey-sy))
            if self.distance_to_rect(pos, rect) < radius:
                return True
        elif shape_data["type"] == "circle":
            center = QPointF(sx,sy)
            r = math.hypot(ex-sx, ey-sy)
            if abs(math.hypot(pos.x()-center.x(), pos.y()-center.y()) - r) < radius:
                return True
        elif shape_data["type"] in ["line","arrow"]:
            if self.distance_to_line(pos, QPointF(sx,sy), QPointF(ex,ey)) < radius:
                return True
        elif shape_data["type"] == "triangle":
            cx,cy=(sx+ex)/2,(sy+ey)/2
            pts = [QPointF(cx,sy), QPointF(sx,ey), QPointF(ex,ey)]
            for i in range(3):
                if self.distance_to_line(pos, pts[i], pts[(i+1)%3]) < radius:
                    return True
        return False

    def is_point_near_text(self, pos, text_data):
        radius = self.pen.width()*2
        font = QFont(text_data.get("font","Arial"), text_data.get("size",12)*text_data.get("scale",1.0))
        metrics = QFontMetrics(font)
        rect = QRectF(text_data["position"]["x"], text_data["position"]["y"]-metrics.height(),
                      metrics.horizontalAdvance(text_data["text"]), metrics.height())
        return self.distance_to_rect(pos, rect) < radius

    def is_point_near_image(self, pos, image_data):
        radius = self.pen.width()*2
        rect = QRectF(image_data["position"]["x"], image_data["position"]["y"],
                      image_data["size"]["width"], image_data["size"]["height"])
        return self.distance_to_rect(pos, rect) < radius

    def distance_to_rect(self, point, rect):
        dx = max(rect.left()-point.x(), 0, point.x()-rect.right())
        dy = max(rect.top()-point.y(), 0, point.y()-rect.bottom())
        return math.hypot(dx, dy)

    def distance_to_line(self, point, p1, p2):
        dx, dy = p2.x()-p1.x(), p2.y()-p1.y()
        if dx==0 and dy==0:
            return math.hypot(point.x()-p1.x(), point.y()-p1.y())
        t = ((point.x()-p1.x())*dx + (point.y()-p1.y())*dy) / (dx*dx+dy*dy)
        t = max(0,min(1,t))
        cx = p1.x()+t*dx
        cy = p1.y()+t*dy
        return math.hypot(point.x()-cx, point.y()-cy)

    # Mouse events
    def mouse_press(self, event):
        self.hide_move_buttons()
        if event.button() == Qt.LeftButton:
            pos = event.position()
            self.drawing = True
            self.current_path = None

            # Check if clicking on image for resize/move
            for item in reversed(self.paths):
                if item["type"] == "image":
                    rect = QRectF(item["data"]["position"]["x"], item["data"]["position"]["y"],
                                  item["data"]["size"]["width"], item["data"]["size"]["height"])
                    if abs(pos.x() - rect.right()) < 10 and abs(pos.y() - rect.bottom()) < 10:
                        self.resizing_image = item
                        self.original_image_size = QSize(item["data"]["size"]["width"], item["data"]["size"]["height"])
                        self.resize_start_pos = pos
                        self.is_dragging = True
                        self.set_move_cursor()
                        return
                    if rect.contains(QPointF(pos.x(), pos.y())):
                        self.moving_image = item
                        self.image_move_start_pos = pos
                        self.original_image_pos = QPointF(item["data"]["position"]["x"], item["data"]["position"]["y"])
                        self.original_image_size = {"width": item["data"]["size"]["width"], "height": item["data"]["size"]["height"]}
                        self.is_dragging = True
                        self.set_move_cursor()
                        return

            if self.current_tool == "pen":
                self.current_path = {"type":"path","color":self.pen.color().name(),"width":self.pen.width(),"points":[{"x":pos.x(),"y":pos.y()}]}
            elif self.current_tool in SHAPE_TOOLS:
                self.current_shape = {"type":self.current_tool,"start":{"x":pos.x(),"y":pos.y()},"end":{"x":pos.x(),"y":pos.y()},"color":self.pen.color().name(),"width":self.pen.width()}
            elif self.current_tool == "text":
                for item in reversed(self.paths):
                    if item["type"] == "text":
                        font = QFont(item["data"].get("font","Arial"), item["data"].get("size",12)*item["data"].get("scale",1.0))
                        metrics = QFontMetrics(font)
                        rect = QRectF(item["data"]["position"]["x"], item["data"]["position"]["y"]-metrics.height(),
                                      metrics.horizontalAdvance(item["data"]["text"]), metrics.height())
                        if rect.contains(QPointF(pos.x(), pos.y())):
                            self.moving_text = item
                            self.text_move_start_pos = pos
                            self.original_text_pos = QPointF(item["data"]["position"]["x"], item["data"]["position"]["y"])
                            self.is_dragging = True
                            self.set_move_cursor()
                            return
                if not self.text_first_click:
                    self.text_position = {"x":pos.x(),"y":pos.y()}
                    self.text_first_click = True
                else:
                    text, ok = QInputDialog.getText(self, "Enter text", "Type your text:")
                    if ok and text:
                        data = {"type":"text","position":self.text_position,"text":text,
                                "color":self.pen.color().name(),"font":"Arial","size":12,"scale":1.0}
                        self.paths.append({"type":"text","data":data})
                        self.text_first_click = False
                        self.canvas.update()
                self.drawing = False
                self.update_cursor_icon()
                return
            elif self.current_tool == "eraser":
                self.drawing = False
                self.current_path = None
                if self.erase_at_position(pos):
                    self.canvas.update()
                return
            elif self.current_tool == "image":
                for item in reversed(self.paths):
                    if item["type"] == "image":
                        rect = QRectF(item["data"]["position"]["x"], item["data"]["position"]["y"],
                                      item["data"]["size"]["width"], item["data"]["size"]["height"])
                        if abs(pos.x() - rect.right()) < 10 and abs(pos.y() - rect.bottom()) < 10:
                            self.resizing_image = item
                            self.original_image_size = QSize(item["data"]["size"]["width"], item["data"]["size"]["height"])
                            self.resize_start_pos = pos
                            self.is_dragging = True
                            self.set_move_cursor()
                            return
                        if rect.contains(QPointF(pos.x(), pos.y())):
                            self.moving_image = item
                            self.image_move_start_pos = pos
                            self.original_image_pos = QPointF(item["data"]["position"]["x"], item["data"]["position"]["y"])
                            self.original_image_size = {"width": item["data"]["size"]["width"], "height": item["data"]["size"]["height"]}
                            self.is_dragging = True
                            self.set_move_cursor()
                            return
                if not self.image_first_click:
                    self.image_position = {"x":pos.x(),"y":pos.y()}
                    self.image_first_click = True
                else:
                    file_path, _ = QFileDialog.getOpenFileName(self, "Choose an image", "", "Image files (*.png *.jpg *.jpeg *.bmp *.tiff *.gif);;All files (*)")
                    if file_path:
                        image = QImage(file_path)
                        if not image.isNull():
                            pixmap = QPixmap.fromImage(image)
                            max_size=600
                            w=pixmap.width(); h=pixmap.height()
                            if w>h:
                                if w>max_size: h=int(h*max_size/w); w=max_size
                            else:
                                if h>max_size: w=int(w*max_size/h); h=max_size
                            img_data = {"type":"image","position":self.image_position,"size":{"width":w,"height":h},
                                        "file_path":file_path,"original_pixmap":pixmap,
                                        "original_size":{"width":pixmap.width(),"height":pixmap.height()},
                                        "original_aspect":w/h,"quality":"high"}
                            self.paths.append({"type":"image","data":img_data})
                            self.image_first_click = False
                            self.canvas.update()
                self.drawing = False
                self.update_cursor_icon()
                return
            self.canvas.update()

    def mouse_move(self, event):
        if self.current_tool == "eraser" and event.buttons() & Qt.LeftButton:
            pos = event.position()
            if self.erase_at_position(pos):
                self.canvas.update()
            return

        if self.drawing and event.buttons() & Qt.LeftButton:
            pos = event.position()
            if self.moving_image:
                delta = pos - self.image_move_start_pos
                self.moving_image["data"]["position"]["x"] = self.original_image_pos.x() + delta.x()
                self.moving_image["data"]["position"]["y"] = self.original_image_pos.y() + delta.y()
                self.canvas.update()
                return
            if self.moving_text:
                delta = pos - self.text_move_start_pos
                self.moving_text["data"]["position"]["x"] = self.original_text_pos.x() + delta.x()
                self.moving_text["data"]["position"]["y"] = self.original_text_pos.y() + delta.y()
                self.canvas.update()
                return
            if self.resizing_image:
                delta_x = pos.x() - self.resize_start_pos.x()
                orig_aspect = self.original_image_size.height() / self.original_image_size.width()
                nw = max(10, self.original_image_size.width() + delta_x)
                nh = nw * orig_aspect
                self.resizing_image["data"]["size"]["width"] = nw
                self.resizing_image["data"]["size"]["height"] = nh
                self.canvas.update()
                return
            if self.current_path:
                self.current_path["points"].append({"x":pos.x(),"y":pos.y()})
                self.canvas.update()
            if self.current_shape:
                self.current_shape["end"]["x"] = pos.x()
                self.current_shape["end"]["y"] = pos.y()
                self.canvas.update()
        else:
            pos = event.position()
            for item in reversed(self.paths):
                if item["type"] == "image":
                    rect = QRectF(item["data"]["position"]["x"], item["data"]["position"]["y"],
                                  item["data"]["size"]["width"], item["data"]["size"]["height"])
                    if abs(pos.x() - rect.right()) < 10 and abs(pos.y() - rect.bottom()) < 10:
                        self.canvas.setCursor(Qt.SizeFDiagCursor)
                        return
                    elif rect.contains(QPointF(pos.x(), pos.y())):
                        self.canvas.setCursor(Qt.OpenHandCursor)
                        return
            if not self.is_dragging:
                self.update_cursor_icon()

    def mouse_release(self, event):
        if event.button() == Qt.LeftButton:
            if self.current_tool == "eraser":
                self.current_path = None
                self.drawing = False
                self.canvas.update()
                return
            if self.drawing:
                self.drawing = False
                self.is_dragging = False
                if self.moving_image:
                    self.moving_image = None
                    self.update_cursor_icon()
                    return
                if self.moving_text:
                    self.moving_text = None
                    self.update_cursor_icon()
                    return
                if self.resizing_image:
                    self.resizing_image = None
                    self.update_cursor_icon()
                    return
                if self.current_path:
                    self.paths.append({"type":"path","data":self.current_path})
                    self.current_path = None
                if self.current_shape:
                    self.paths.append({"type":"shape","data":self.current_shape})
                    self.current_shape = None
                self.canvas.update()
                self.update_cursor_icon()

    # Utility methods
    def ensure_image_data_structure(self, image_item):
        return DrawingTools.ensure_image_data_structure(image_item)

    def set_image_quality(self, quality='high'):
        if quality in IMAGE_QUALITY_PRESETS:
            self.image_quality.update(IMAGE_QUALITY_PRESETS[quality])

    # Action methods
    def generate_ai_lesson(self):
        dialog = AILessonDialog(self)
        dialog.exec()

    def capture_and_upload(self):
        if not hasattr(self, 'upload_overlay'):
            self.upload_overlay = UploadOverlay(self, self)
            self.upload_overlay.setParent(self)
        self.upload_overlay.show_overlay()

    def search_online_images(self):
        if not is_authenticated():
            QMessageBox.warning(self, "Authentication Required", "Please log in first before searching for images.")
            return
        dialog = ImageSearchDialog(self)
        dialog.exec()

    def generate_graph(self):
        dialog = GraphGeneratorDialog(self, entrance='bottom')
        dialog.exec()

    def export_board(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Export Whiteboard", "", "PNG Images (*.png);;JPEG Images (*.jpg *.jpeg);;All Files (*)")
        if file_path:
            pixmap = QPixmap(self.canvas.size())
            pixmap.fill(Qt.white)
            painter = QPainter(pixmap)
            self.canvas.render(painter)
            painter.end()
            if pixmap.save(file_path, "PNG", 100):
                QMessageBox.information(self, "Success", f"Whiteboard exported to:\n{file_path}")

    def upload_image(self, data):
        QMessageBox.information(self, "Upload", "Upload functionality will be implemented separately.")

    # State management
    def save_state(self):
        try:
            state = {
                "paths": self.paths,
                "pen_color": self.pen.color().name(),
                "pen_width": self.pen.width(),
                "current_tool": self.current_tool,
                "auth_info": get_token_info() if is_authenticated() else None,
                "server_urls": {"upload": self.server_url, "search": self.search_server_url, "lesson": self.lesson_server_url}
            }
            for item in state["paths"]:
                if item["type"] == "image" and "data" in item:
                    if "original_pixmap" in item["data"]:
                        item["data"]["original_pixmap"] = None
            with open("drawing_state.json", "w") as f:
                json.dump(state, f)
        except Exception as e:
            print(f"Error saving state: {e}")

    def load_state(self):
        try:
            if os.path.exists("drawing_state.json"):
                with open("drawing_state.json", "r") as f:
                    state = json.load(f)
                self.paths = state.get("paths", [])
                for i, item in enumerate(self.paths):
                    if item["type"] == "image":
                        self.paths[i] = self.ensure_image_data_structure(item)
                self.pen.setColor(QColor(state.get("pen_color", "#000000")))
                self.pen.setWidth(state.get("pen_width", 3))
                self.current_tool = state.get("current_tool", "pen")
                self.canvas.update()
                self.update_window_title()
        except Exception as e:
            print(f"Error loading state: {e}")

    def closeEvent(self, event):
        self.save_state()
        event.accept()

    def set_move_cursor(self):
        self.canvas.setCursor(Qt.ClosedHandCursor)

    def set_default_cursor(self):
        self.update_cursor_icon(force_default=True)


# ====================================================================
# 13. WHITEBOARD APP WRAPPER - For embedding in Teacher Dashboard
# ====================================================================

class WhiteboardAppWrapper(QWidget):
    """Wrapper to embed the Whiteboard as a widget in other applications."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Create the DrawingApp (QMainWindow) and embed it as a widget
        self.whiteboard = DrawingApp()
        self.whiteboard.setWindowFlags(Qt.Widget)   # Make it a child widget, not a window
        self.whiteboard.setParent(self)
        self.whiteboard.setAttribute(Qt.WA_StyledBackground, True)
        self.whiteboard.setStyleSheet("background: transparent;")
        
        layout.addWidget(self.whiteboard)
        
        # Load saved state
        try:
            self.whiteboard.load_state()
        except Exception as e:
            print(f"Note: Could not load Whiteboard state: {e}")
    
    def shutdown(self):
        """Clean up resources when embedding parent is closed."""
        if hasattr(self, 'whiteboard') and self.whiteboard:
            if hasattr(self.whiteboard, 'save_state'):
                self.whiteboard.save_state()
            if hasattr(self.whiteboard, 'close'):
                self.whiteboard.close()
            self.whiteboard = None


# ====================================================================
# 14. MAIN
# ====================================================================

def main():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                        handlers=[logging.FileHandler('whiteboard.log'), logging.StreamHandler()])
    logger = logging.getLogger(__name__)
    logger.info("Starting Professional Whiteboard Application")
    create_directories()
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = DrawingApp()
    window.showMaximized()
    window.load_state()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
