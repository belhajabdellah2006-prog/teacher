# eyesai.py - Teacher Dashboard using TCP/SSL with JSON (simplified)
# Ocean Theme – blue gradient background, gold accents, real profile images
# With Korean/English language switcher inside the popup window
# Optimized profile image loading: cached per student to avoid repeated requests

import sys
import json
import socket
import ssl
import traceback
import time
import hashlib
import numpy as np
from datetime import datetime, timedelta
from collections import defaultdict
from functools import wraps
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtNetwork import QAbstractSocket, QNetworkAccessManager, QNetworkRequest, QNetworkReply
import requests

# Import token manager
try:
    from token_manager import (
        get_token, get_user_id, get_username, get_current_room,
        is_authenticated, get_auth_headers
    )
except ImportError:
    def get_token(): return None
    def get_user_id(): return None
    def get_username(): return "unknown"
    def get_current_room(): return "room1"
    def is_authenticated(): return False
    def get_auth_headers(): return {}


# ========== TRANSLATIONS ==========
TRANSLATIONS = {
    'en': {
        # Window titles
        'window_title': "🧠 Absent-Minded & ⬇️ Low Attention Detection (Teacher)",
        'popup_title': "🧠 Absent-Minded & ⬇️ Low Attention Detection",
        # Popup header
        'popup_header_title': "Student Attention Analysis",
        'popup_student_count': "{count} students",
        'popup_absent_count': "🧠 {count} absent-minded",
        'popup_low_count': "⬇️ {count} low attention",
        # Tabs
        'tab_students': "👥 Students",
        'tab_history': "📊 History",
        'history_header': "📊 Detection History",
        'history_tab_absent': "🧠 Absent-Minded",
        'history_tab_low': "⬇️ Low Attention",
        'history_clear': "🗑️ Clear All History",
        'history_no_data': "No detections yet",
        # Sort buttons
        'sort_by': "Sort by:",
        'sort_highest': "⬆ Highest Attention",
        'sort_lowest': "⬇ Lowest Attention",
        # Buttons
        'btn_close': "✕ Close",
        'btn_retry': "Retry",
        # Status messages
        'status_connecting': "Connecting...",
        'status_connection_failed': "⚠️ Connection Failed",
        'status_upgrade_required': "⚠️ Upgrade Required",
        'status_waiting_data': "Waiting for data...",
        'status_no_students': "No students connected",
        'status_data_timeout': "⏳ No students connected",
        # Error messages
        'error_connection_refused': "Connection refused - server may not be running",
        'error_connection_timeout': "Connection timeout - server not responding",
        'error_invalid_response': "Invalid response from server",
        'error_auth_failed': "No token or room found. Please log in again.",
        'error_subscription': "Subscription Required",
        'error_subscription_message': "Please upgrade your plan to access this feature.",
        # Graph text
        'graph_details': "details",
        'student_widget_desc': "Student",
        # Loading
        'loading_whiteboard': "🔄 Loading Whiteboard...",
        'no_pdf_loaded': "No PDF loaded",
        'load_pdf': "Load PDF File",
    },
    'ko': {
        # Window titles
        'window_title': "🧠 산만함 & ⬇️ 낮은 집중력 감지 (교사)",
        'popup_title': "🧠 산만함 & ⬇️ 낮은 집중력 감지",
        # Popup header
        'popup_header_title': "학생 집중력 분석",
        'popup_student_count': "{count}명의 학생",
        'popup_absent_count': "🧠 {count}명 산만함",
        'popup_low_count': "⬇️ {count}명 낮은 집중력",
        # Tabs
        'tab_students': "👥 학생",
        'tab_history': "📊 기록",
        'history_header': "📊 감지 기록",
        'history_tab_absent': "🧠 산만함",
        'history_tab_low': "⬇️ 낮은 집중력",
        'history_clear': "🗑️ 모든 기록 지우기",
        'history_no_data': "아직 감지된 내용이 없습니다",
        # Sort buttons
        'sort_by': "정렬 기준:",
        'sort_highest': "⬆ 높은 집중력",
        'sort_lowest': "⬇ 낮은 집중력",
        # Buttons
        'btn_close': "✕ 닫기",
        'btn_retry': "재시도",
        # Status messages
        'status_connecting': "연결 중...",
        'status_connection_failed': "⚠️ 연결 실패",
        'status_upgrade_required': "⚠️ 업그레이드 필요",
        'status_waiting_data': "데이터 대기 중...",
        'status_no_students': "연결된 학생 없음",
        'status_data_timeout': "⏳ 연결된 학생 없음",
        # Error messages
        'error_connection_refused': "연결 거부됨 - 서버가 실행 중이 아닐 수 있습니다",
        'error_connection_timeout': "연결 시간 초과 - 서버가 응답하지 않습니다",
        'error_invalid_response': "서버로부터 잘못된 응답",
        'error_auth_failed': "토큰이나 방을 찾을 수 없습니다. 다시 로그인하세요.",
        'error_subscription': "구독 필요",
        'error_subscription_message': "이 기능에 접근하려면 플랜을 업그레이드하세요.",
        # Graph text
        'graph_details': "상세",
        'student_widget_desc': "학생",
        # Loading
        'loading_whiteboard': "🔄 화이트보드 로딩 중...",
        'no_pdf_loaded': "로드된 PDF 없음",
        'load_pdf': "PDF 파일 로드",
    }
}


# ============ HELPER: TRANSLATION UTILITY ============
def get_translation(lang, key, **kwargs):
    """Get translated text with formatting."""
    text = TRANSLATIONS.get(lang, TRANSLATIONS['en']).get(key, key)
    if kwargs:
        return text.format(**kwargs)
    return text


# ============ TRANSLATABLE MIXIN ============
class TranslatableMixin:
    """Mixin for translation support."""
    
    def __init__(self, *args, **kwargs):
        # Don't call super().__init__ here - let the main class handle it
        # Just initialize our own attributes
        self._current_language = 'en'
    
    def _tr(self, key, **kwargs):
        """Translate a key using the current language.
        Using _tr() to avoid conflict with QObject.tr()
        """
        lang = getattr(self, '_current_language', 'en')
        text = TRANSLATIONS.get(lang, TRANSLATIONS['en']).get(key, key)
        if kwargs:
            return text.format(**kwargs)
        return text
    
    def set_language(self, lang):
        """Set the current language."""
        if lang in TRANSLATIONS:
            self._current_language = lang
            if hasattr(self, 'update_ui_texts'):
                self.update_ui_texts()


# ----------------------------------------------------------------------
# ProfileImageLoader - loads high-res profile images from server
# ----------------------------------------------------------------------
class ProfileImageLoader(QThread):
    loaded = Signal(str, QPixmap)  # username, QPixmap

    def __init__(self, username, dimension="128x128"):
        super().__init__()
        self.username = username
        self.dimension = dimension
        self.profile_server_url = 'https://localhost:8443'

    def run(self):
        try:
            url = f"{self.profile_server_url}/profile/{self.username}/{self.dimension}"
            # Disable SSL warnings
            requests.packages.urllib3.disable_warnings()
            response = requests.get(url, timeout=5, verify=False)

            if response.status_code == 200:
                pixmap = QPixmap()
                pixmap.loadFromData(response.content)
                if not pixmap.isNull():
                    self.loaded.emit(self.username, pixmap)
                    return

            # Fallback: generate avatar with initials
            self.loaded.emit(self.username, None)

        except Exception as e:
            print(f"Error loading profile for {self.username}: {e}")
            self.loaded.emit(self.username, None)


# ----------------------------------------------------------------------
# ConnectionThread - TCP/SSL connection with JSON parsing
# ----------------------------------------------------------------------
class ConnectionThread(QThread):
    connected = Signal(object)
    error = Signal(str)
    data_received = Signal(str, bytes)
    data_processed = Signal(dict)

    def __init__(self, token, room, username, host="localhost", port=5012):
        super().__init__()
        self.token = token
        self.room = room
        self.username = username
        self.host = host
        self.port = port
        self.running = True
        self.ssl_socket = None
        self._last_data_time = time.time()

    def run(self):
        try:
            print(f"🔌 Connecting to {self.host}:{self.port} via TCP/SSL...")

            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE

            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            sock.connect((self.host, self.port))

            self.ssl_socket = context.wrap_socket(sock, server_hostname=self.host)
            print("✅ SSL handshake complete")

            login_data = {
                'token': self.token,
                'room': self.room,
                'role': 'teacher'
            }
            self.ssl_socket.sendall(json.dumps(login_data).encode())
            print("📤 Login data sent")

            try:
                response = self.ssl_socket.recv(1024).decode()
                resp = json.loads(response)
            except json.JSONDecodeError:
                self.error.emit("Invalid response from server")
                return
            except socket.timeout:
                self.error.emit("Connection timeout - server not responding")
                return

            if resp.get('status') != 'success':
                error_msg = resp.get('message', 'Login failed')
                self.error.emit(error_msg)
                return

            print(f"✅ Login successful! Username: {resp.get('username')} in room {resp.get('room')}")

            self.ssl_socket.sendall(b'GET_KEY')
            self.ssl_socket.recv(1024)

            self.connected.emit(self.ssl_socket)
            self.listen_for_messages()

        except socket.timeout:
            self.error.emit("Connection timeout - server not responding")
        except ConnectionRefusedError:
            self.error.emit("Connection refused - server may not be running")
        except json.JSONDecodeError as e:
            self.error.emit(f"Invalid response from server: {e}")
        except Exception as e:
            self.error.emit(f"Connection error: {str(e)}")
            import traceback
            traceback.print_exc()

    def listen_for_messages(self):
        while self.running and self.ssl_socket:
            try:
                self.ssl_socket.settimeout(1.0)

                try:
                    type_len_data = self.ssl_socket.recv(4)
                except socket.timeout:
                    continue

                if not type_len_data or len(type_len_data) != 4:
                    print("Connection closed by server")
                    break

                type_len = int.from_bytes(type_len_data, 'big')

                msg_type_bytes = b''
                while len(msg_type_bytes) < type_len:
                    chunk = self.ssl_socket.recv(min(4096, type_len - len(msg_type_bytes)))
                    if not chunk:
                        break
                    msg_type_bytes += chunk

                if len(msg_type_bytes) != type_len:
                    break

                try:
                    msg_type = msg_type_bytes.decode('utf-8')
                except UnicodeDecodeError:
                    continue

                data_len_data = self.ssl_socket.recv(4)
                if not data_len_data or len(data_len_data) != 4:
                    break

                data_len = int.from_bytes(data_len_data, 'big')

                raw_data = b''
                while len(raw_data) < data_len:
                    chunk = self.ssl_socket.recv(min(4096, data_len - len(raw_data)))
                    if not chunk:
                        break
                    raw_data += chunk

                if len(raw_data) != data_len:
                    break

                # Update last data time
                self._last_data_time = time.time()

                self.process_received_data(msg_type, raw_data)

            except Exception as e:
                print(f"Listen error: {e}")
                break

        self.error.emit("Connection lost")

    def process_received_data(self, msg_type, raw_data):
        print(f"📥 [DEBUG] Received message type: {msg_type}")

        if msg_type == 'ATTENTION_ANALYSIS':
            try:
                analysis = json.loads(raw_data.decode('utf-8'))
                print(f"✅ Parsed ATTENTION_ANALYSIS: {len(analysis.get('students', []))} students")
                self.data_processed.emit(analysis)
                return
            except json.JSONDecodeError as e:
                print(f"❌ JSON parsing error: {e}")
            except Exception as e:
                print(f"❌ Error processing data: {e}")
                traceback.print_exc()
        else:
            print(f"Received message type: {msg_type}")
            self.data_received.emit(msg_type, raw_data)

    def stop(self):
        self.running = False
        if self.ssl_socket:
            try:
                self.ssl_socket.close()
            except:
                pass
        self.quit()
        self.wait()


# ----------------------------------------------------------------------
# ErrorHandler
# ----------------------------------------------------------------------
class ErrorHandler:
    def __init__(self, parent=None):
        self.parent = parent
        self.error_log = []
        self.max_log_size = 100

    def handle_error(self, error_msg, details=None, show_dialog=True, severity="error"):
        error_entry = {
            "timestamp": datetime.now().isoformat(),
            "message": error_msg,
            "details": details,
            "severity": severity
        }
        self.error_log.append(error_entry)
        if len(self.error_log) > self.max_log_size:
            self.error_log.pop(0)
        print(f"[{severity.upper()}] {error_msg}")
        if details:
            print(f"Details: {details}")
        if show_dialog and self.parent:
            self.show_error_dialog(error_msg, details)
        return error_entry

    def show_error_dialog(self, error_msg, details=None):
        msg = QMessageBox(self.parent)
        msg.setIcon(QMessageBox.Critical)
        msg.setWindowTitle("Error")
        msg.setText(error_msg)
        if details:
            msg.setInformativeText(details)
            msg.setDetailedText(str(details))
        msg.setStandardButtons(QMessageBox.Ok)
        msg.exec()

    def show_warning(self, warning_msg, details=None):
        msg = QMessageBox(self.parent)
        msg.setIcon(QMessageBox.Warning)
        msg.setWindowTitle("Warning")
        msg.setText(warning_msg)
        if details:
            msg.setInformativeText(details)
        msg.setStandardButtons(QMessageBox.Ok)
        msg.exec()

    def show_info(self, info_msg, details=None):
        msg = QMessageBox(self.parent)
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle("Information")
        msg.setText(info_msg)
        if details:
            msg.setInformativeText(details)
        msg.setStandardButtons(QMessageBox.Ok)
        msg.exec()

    def get_error_log(self):
        return self.error_log


def safe_execution(default_return=None, error_msg="An error occurred"):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                error_handler = None
                for arg in args:
                    if hasattr(arg, 'error_handler'):
                        error_handler = arg.error_handler
                        break
                if error_handler:
                    error_handler.handle_error(
                        error_msg,
                        f"{func.__name__}: {str(e)}\n{traceback.format_exc()}",
                        show_dialog=True
                    )
                else:
                    print(f"Error in {func.__name__}: {e}\n{traceback.format_exc()}")
                return default_return
        return wrapper
    return decorator


# ----------------------------------------------------------------------
# DetectionHistory
# ----------------------------------------------------------------------
class DetectionHistory:
    def __init__(self, max_history=100):
        self.absent_history = defaultdict(list)
        self.low_history = defaultdict(list)
        self.max_history = max_history

    def add_absent_detection(self, student_name, timestamp=None):
        if timestamp is None:
            timestamp = datetime.now()
        self.absent_history[student_name].append(timestamp)
        if len(self.absent_history[student_name]) > self.max_history:
            self.absent_history[student_name] = self.absent_history[student_name][-self.max_history:]

    def add_low_detection(self, student_name, timestamp=None):
        if timestamp is None:
            timestamp = datetime.now()
        self.low_history[student_name].append(timestamp)
        if len(self.low_history[student_name]) > self.max_history:
            self.low_history[student_name] = self.low_history[student_name][-self.max_history:]

    def get_absent_count(self, student_name):
        return len(self.absent_history.get(student_name, []))

    def get_low_count(self, student_name):
        return len(self.low_history.get(student_name, []))

    def get_absent_last_detection(self, student_name):
        history = self.absent_history.get(student_name, [])
        if history:
            return history[-1]
        return None

    def get_low_last_detection(self, student_name):
        history = self.low_history.get(student_name, [])
        if history:
            return history[-1]
        return None

    def get_absent_stats(self):
        stats = {}
        for name, timestamps in self.absent_history.items():
            stats[name] = {
                "count": len(timestamps),
                "last": timestamps[-1] if timestamps else None,
                "first": timestamps[0] if timestamps else None,
                "timestamps": timestamps
            }
        return stats

    def get_low_stats(self):
        stats = {}
        for name, timestamps in self.low_history.items():
            stats[name] = {
                "count": len(timestamps),
                "last": timestamps[-1] if timestamps else None,
                "first": timestamps[0] if timestamps else None,
                "timestamps": timestamps
            }
        return stats

    def clear(self):
        self.absent_history.clear()
        self.low_history.clear()


# ----------------------------------------------------------------------
# GraphWidget - Small graph for each student (Ocean theme)
# ----------------------------------------------------------------------
class GraphWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.error_handler = None
        self.setFixedSize(120, 55)
        self.data_points = []
        self.background_color = QColor(10, 46, 92)  # Ocean dark blue
        self.border_color = QColor(245, 166, 35)    # Gold
        self.grid_color = QColor(70, 120, 180)      # Lighter blue
        self.line_width = 1.5
        self.status_colors = {
            "red": QColor(255, 51, 51),
            "orange": QColor(255, 153, 51),
            "green": QColor(51, 204, 51)
        }
        self.current_status = "orange"
        self.current_value = 0.0

    def set_error_handler(self, error_handler):
        self.error_handler = error_handler

    @safe_execution(default_return=QColor(255, 153, 51), error_msg="Failed to get color")
    def get_color_for_value(self, value):
        if value < 40:
            return self.status_colors["red"]
        elif value < 60:
            return self.status_colors["orange"]
        else:
            return self.status_colors["green"]

    @safe_execution(error_msg="Failed to set values")
    def set_values(self, values):
        if values and len(values) >= 2:
            self.data_points = values[-30:]
            self.current_value = self.data_points[-1]
            if self.current_value < 40:
                self.current_status = "red"
            elif self.current_value < 60:
                self.current_status = "orange"
            else:
                self.current_status = "green"
        else:
            self.clear_data()
        self.update()

    def clear_data(self):
        self.data_points = []
        self.current_value = 0
        self.current_status = "orange"
        self.update()

    @safe_execution(error_msg="Failed to paint graph")
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(0, 0, self.width(), self.height(), self.background_color)
        painter.setPen(QPen(self.border_color, 1))
        painter.drawRect(0, 0, self.width() - 1, self.height() - 1)
        if len(self.data_points) < 2:
            return
        painter.setPen(QPen(self.grid_color, 0.5))
        for i in range(5):
            y = i * (self.height() / 4)
            painter.drawLine(0, y, self.width(), y)
        min_val = min(self.data_points)
        max_val = max(self.data_points)
        val_range = max_val - min_val if max_val > min_val else 1
        scaled = []
        for v in self.data_points:
            scaled_y = ((v - min_val) / val_range) * (self.height() - 15) + 8
            scaled.append(scaled_y)
        step = self.width() / (len(scaled) - 1)
        for i in range(len(scaled) - 1):
            color = self.get_color_for_value(self.data_points[i])
            painter.setPen(QPen(color, self.line_width))
            x1 = i * step
            y1 = self.height() - scaled[i]
            x2 = (i + 1) * step
            y2 = self.height() - scaled[i + 1]
            painter.drawLine(x1, y1, x2, y2)


# ----------------------------------------------------------------------
# VerticalProgressBar (Ocean theme)
# ----------------------------------------------------------------------
class VerticalProgressBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.error_handler = None
        self.setFixedSize(14, 55)
        self.value = 0.0
        self.status = "orange"
        self.status_colors = {
            "red": (QColor(255, 51, 51), QColor(204, 0, 0)),
            "orange": (QColor(255, 153, 51), QColor(255, 102, 0)),
            "green": (QColor(51, 204, 51), QColor(0, 170, 0))
        }
        self.glow_colors = {
            "red": QColor(255, 51, 51, 204),
            "orange": QColor(255, 153, 51, 204),
            "green": QColor(51, 204, 51, 204)
        }
        self.glow_opacity = 0.5
        self.glow_timer = QTimer()
        self.glow_timer.timeout.connect(self.update_glow)
        self.glow_timer.start(100)

    def set_error_handler(self, error_handler):
        self.error_handler = error_handler

    @safe_execution(error_msg="Failed to update glow")
    def update_glow(self):
        self.glow_opacity += 0.05
        if self.glow_opacity > 1.0:
            self.glow_opacity = 0.5
        self.update()

    @safe_execution(error_msg="Failed to set value")
    def set_value(self, value):
        self.value = max(0, min(100, value))
        if value < 40:
            self.status = "red"
        elif value < 60:
            self.status = "orange"
        else:
            self.status = "green"
        self.update()

    @safe_execution(error_msg="Failed to paint progress bar")
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        bg = QColor(10, 46, 92)
        painter.fillRect(0, 0, self.width(), self.height(), bg)
        painter.setPen(QPen(QColor(245, 166, 35), 1))
        painter.drawRect(0, 0, self.width() - 1, self.height() - 1)
        if self.value <= 0:
            return
        fill_height = (self.value / 100.0) * self.height()
        top, bottom = self.status_colors[self.status]
        gradient = QLinearGradient(0, self.height() - fill_height, 0, self.height())
        gradient.setColorAt(0, top)
        gradient.setColorAt(1, bottom)
        painter.setBrush(gradient)
        painter.setPen(Qt.NoPen)
        fill_rect = QRectF(0, self.height() - fill_height, self.width(), fill_height)
        if fill_height >= 4:
            painter.drawRoundedRect(fill_rect, 3, 3)
        else:
            painter.drawRect(fill_rect)
        glow = self.glow_colors[self.status]
        glow.setAlphaF(self.glow_opacity)
        glow_grad = QLinearGradient(0, self.height() - fill_height, 0, self.height() - fill_height + 6)
        glow_grad.setColorAt(0, glow)
        glow_grad.setColorAt(1, QColor(0, 0, 0, 0))
        painter.setBrush(glow_grad)
        painter.drawRoundedRect(QRectF(0, self.height() - fill_height, self.width(), 6), 3, 3)


# ----------------------------------------------------------------------
# StudentWidget - Display student data with smooth circular profile image
# ----------------------------------------------------------------------
class StudentWidget(QWidget):
    def __init__(self, username, display_name, description, parent=None, pixmap_cache=None):
        super().__init__(parent)
        self.username = username
        self.display_name = display_name
        self.description = description
        self.error_handler = None
        self.pixmap_cache = pixmap_cache
        self.is_absent_minded = False
        self.absent_minded_severity = ""
        self.is_low_attention = False
        self.low_attention_severity = ""
        self.absent_count = 0
        self.low_count = 0
        self.last_detection = None
        self.profile_pixmap = None
        self.init_ui()
        self.load_profile_image()

    def set_error_handler(self, error_handler):
        self.error_handler = error_handler
        if hasattr(self, 'graph'):
            self.graph.set_error_handler(error_handler)
        if hasattr(self, 'progress'):
            self.progress.set_error_handler(error_handler)

    @safe_execution(error_msg="Failed to initialize student UI")
    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 12, 15, 12)
        layout.setSpacing(10)

        # Circular avatar container with smooth corners
        self.avatar_container = QLabel()
        self.avatar_container.setFixedSize(40, 40)
        self.avatar_container.setAlignment(Qt.AlignCenter)
        self.avatar_container.setScaledContents(False)
        # Set default avatar initially
        self.set_default_avatar()
        layout.addWidget(self.avatar_container)

        info = QWidget()
        info_layout = QVBoxLayout(info)
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setSpacing(2)

        name_label = QLabel(self.display_name)
        name_label.setStyleSheet("font-weight:600; color:#f5a623; font-size:14px;")
        info_layout.addWidget(name_label)

        username_label = QLabel(f"@{self.username}")
        username_label.setStyleSheet("color:#7ab8d4; font-size:10px;")
        info_layout.addWidget(username_label)

        desc_label = QLabel(self.description)
        desc_label.setStyleSheet("color:#7ab8d4; font-size:11px;")
        info_layout.addWidget(desc_label)

        # Status row
        status_widget = QWidget()
        status_layout = QHBoxLayout(status_widget)
        status_layout.setContentsMargins(0, 4, 0, 0)
        status_layout.setSpacing(4)

        self.status_dot = QLabel()
        self.status_dot.setFixedSize(6, 6)
        status_layout.addWidget(self.status_dot)

        self.status_text = QLabel("--%")
        self.status_text.setStyleSheet("color:#7ab8d4; font-size:11px; font-weight:500;")
        status_layout.addWidget(self.status_text)

        status_layout.addStretch()

        info_layout.addWidget(status_widget)
        layout.addWidget(info, 1)

        metrics = QWidget()
        metrics_layout = QHBoxLayout(metrics)
        metrics_layout.setContentsMargins(0, 0, 0, 0)
        metrics_layout.setSpacing(8)

        self.graph = GraphWidget()
        metrics_layout.addWidget(self.graph)

        self.progress = VerticalProgressBar()
        metrics_layout.addWidget(self.progress)

        layout.addWidget(metrics)

        # Indicators
        indicators = QWidget()
        indicators_layout = QHBoxLayout(indicators)
        indicators_layout.setContentsMargins(0, 0, 0, 0)
        indicators_layout.setSpacing(4)

        self.absent_indicator = QLabel("")
        self.absent_indicator.setStyleSheet("font-size:18px; font-weight: bold;")
        self.absent_indicator.setVisible(False)
        indicators_layout.addWidget(self.absent_indicator)

        self.low_indicator = QLabel("")
        self.low_indicator.setStyleSheet("font-size:18px; font-weight: bold;")
        self.low_indicator.setVisible(False)
        indicators_layout.addWidget(self.low_indicator)

        indicators_layout.addStretch()
        layout.addWidget(indicators)

        self.setFrameStyle()

    def load_profile_image(self):
        """Load profile image from cache or server."""
        # Check cache first
        if self.pixmap_cache and self.username in self.pixmap_cache:
            pix = self.pixmap_cache[self.username]
            if pix is not None and not pix.isNull():
                self.profile_pixmap = pix
                self.update_avatar()
            else:
                # Already attempted and failed, use default
                self.set_default_avatar()
            return

        # Not in cache, start loading
        self.loader = ProfileImageLoader(self.username, "128x128")
        self.loader.loaded.connect(self.on_profile_loaded)
        self.loader.start()

    def on_profile_loaded(self, username, pixmap):
        if username == self.username:
            # Store in cache (even if None)
            if self.pixmap_cache is not None:
                self.pixmap_cache[username] = pixmap
            if pixmap and not pixmap.isNull():
                self.profile_pixmap = pixmap
                self.update_avatar()
            else:
                self.set_default_avatar()

    def set_default_avatar(self):
        """Fallback avatar with initials - smooth circular"""
        initials = "".join([p[0] for p in self.display_name.split()[:2]]).upper()
        pixmap = QPixmap(40, 40)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)

        # Draw circular background with gradient
        gradient = QRadialGradient(20, 20, 20)
        gradient.setColorAt(0, QColor(245, 166, 35, 120))
        gradient.setColorAt(1, QColor(200, 150, 0, 100))

        painter.setBrush(QBrush(gradient))
        painter.setPen(QPen(QColor(245, 166, 35), 2))
        painter.drawEllipse(1, 1, 38, 38)

        # Draw initials
        painter.setPen(QColor(255, 255, 255))
        font = QFont("Segoe UI", 12, QFont.Bold)
        painter.setFont(font)
        painter.drawText(pixmap.rect(), Qt.AlignCenter, initials)
        painter.end()

        self.avatar_container.setPixmap(pixmap)

    def update_avatar(self):
        """Update avatar with smooth circular clipping using self.profile_pixmap"""
        if self.profile_pixmap and not self.profile_pixmap.isNull():
            # Create a smooth circular avatar using QPainterPath
            size = 40
            pixmap = QPixmap(size, size)
            pixmap.fill(Qt.transparent)

            painter = QPainter(pixmap)
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setRenderHint(QPainter.SmoothPixmapTransform)

            # Create circular clipping path
            path = QPainterPath()
            path.addEllipse(1, 1, size - 2, size - 2)
            painter.setClipPath(path)

            # Draw the scaled profile image
            scaled = self.profile_pixmap.scaled(
                size, size,
                Qt.KeepAspectRatioByExpanding,
                Qt.SmoothTransformation
            )
            x = (size - scaled.width()) // 2
            y = (size - scaled.height()) // 2
            painter.drawPixmap(x, y, scaled)

            # Draw a subtle border
            painter.setClipPath(QPainterPath())  # Reset clip
            painter.setPen(QPen(QColor(245, 166, 35, 180), 2))
            painter.setBrush(Qt.NoBrush)
            painter.drawEllipse(1, 1, size - 2, size - 2)

            painter.end()
            self.avatar_container.setPixmap(pixmap)

    @safe_execution(error_msg="Failed to set frame style")
    def setFrameStyle(self):
        self.setAutoFillBackground(True)
        palette = self.palette()
        palette.setColor(QPalette.Window, QColor(10, 46, 92))
        self.setPalette(palette)

    def set_indicators(self, is_absent=False, absent_severity="", absent_count=0,
                       is_low=False, low_severity="", low_count=0, last_time=None):
        self.is_absent_minded = is_absent
        self.absent_minded_severity = absent_severity
        self.is_low_attention = is_low
        self.low_attention_severity = low_severity
        self.absent_count = absent_count
        self.low_count = low_count
        self.last_detection = last_time

        if is_absent:
            self.absent_indicator.setVisible(True)
            if absent_severity == "critical":
                self.absent_indicator.setText("🧠")
                self.absent_indicator.setStyleSheet("font-size:20px; color: #ff0000; font-weight: bold;")
            elif absent_severity == "high":
                self.absent_indicator.setText("🧠")
                self.absent_indicator.setStyleSheet("font-size:18px; color: #ff3333; font-weight: bold;")
            else:
                self.absent_indicator.setText("🧠")
                self.absent_indicator.setStyleSheet("font-size:18px; color: #ff9933; font-weight: bold;")

            tooltip = f"🧠 Absent-minded\nSeverity: {absent_severity}\nTotal Detections: {absent_count}"
            if last_time:
                tooltip += f"\nLast: {last_time.strftime('%H:%M:%S')}"
            self.absent_indicator.setToolTip(tooltip)
        else:
            self.absent_indicator.setVisible(False)

        if is_low:
            self.low_indicator.setVisible(True)
            if low_severity == "critical":
                self.low_indicator.setText("⬇️")
                self.low_indicator.setStyleSheet("font-size:20px; color: #ff0000; font-weight: bold;")
            elif low_severity == "high":
                self.low_indicator.setText("⬇️")
                self.low_indicator.setStyleSheet("font-size:18px; color: #ff3333; font-weight: bold;")
            else:
                self.low_indicator.setText("⬇️")
                self.low_indicator.setStyleSheet("font-size:18px; color: #ff9933; font-weight: bold;")

            tooltip = f"⬇️ Low Attention\nSeverity: {low_severity}\nTotal Detections: {low_count}"
            if last_time:
                tooltip += f"\nLast: {last_time.strftime('%H:%M:%S')}"
            self.low_indicator.setToolTip(tooltip)
        else:
            self.low_indicator.setVisible(False)

        if is_absent and absent_severity == "critical":
            border_color = "#ff0000"
            bg_color = "rgba(255, 0, 0, 0.08)"
        elif is_absent and absent_severity == "high":
            border_color = "#ff3333"
            bg_color = "rgba(255, 51, 51, 0.05)"
        elif is_low and low_severity == "critical":
            border_color = "#ff0000"
            bg_color = "rgba(255, 0, 0, 0.08)"
        elif is_low and low_severity == "high":
            border_color = "#ff3333"
            bg_color = "rgba(255, 51, 51, 0.05)"
        elif is_absent or is_low:
            border_color = "#ff9933"
            bg_color = "rgba(255, 153, 51, 0.05)"
        else:
            border_color = "#f5a623"
            bg_color = "rgba(10, 46, 92)"

        self.setStyleSheet(f"""
            StudentWidget {{
                border: 2px solid {border_color};
                border-radius: 8px;
                background-color: {bg_color};
            }}
        """)

    @safe_execution(error_msg="Failed to update student data")
    def update_data(self, main_value, history=None,
                    is_absent_minded=False, absent_severity="", absent_count=0,
                    is_low_attention=False, low_severity="", low_count=0, last_time=None):
        self.set_indicators(is_absent_minded, absent_severity, absent_count,
                           is_low_attention, low_severity, low_count, last_time)
        has_valid_data = history and len(history) >= 2

        if has_valid_data:
            self.graph.set_values(history)
            self.progress.set_value(main_value)

            if main_value < 40:
                color = "#ff3333"
            elif main_value < 60:
                color = "#ff9933"
            else:
                color = "#33cc33"

            self.status_text.setText(f"{main_value:.0f}%")
            self.status_text.setStyleSheet(f"color:{color}; font-size:11px; font-weight:500;")

            dot = QPixmap(6, 6)
            dot.fill(Qt.transparent)
            p = QPainter(dot)
            p.setBrush(QColor(color))
            p.setPen(Qt.NoPen)
            p.drawEllipse(0, 0, 6, 6)
            p.end()
            self.status_dot.setPixmap(dot)
        else:
            self.graph.clear_data()
            self.progress.set_value(0)
            self.status_text.setText("--%")
            self.status_text.setStyleSheet("color:#7ab8d4; font-size:11px; font-weight:500;")
            dot = QPixmap(6, 6)
            dot.fill(Qt.transparent)
            p = QPainter(dot)
            p.setBrush(QColor("#7ab8d4"))
            p.setPen(Qt.NoPen)
            p.drawEllipse(0, 0, 6, 6)
            p.end()
            self.status_dot.setPixmap(dot)

        self.update()

    @safe_execution(error_msg="Failed to paint student widget")
    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        if self.is_absent_minded:
            glow_alpha = 80 + int(40 * abs(np.sin(datetime.now().timestamp() * 3)))
            glow_color = QColor(255, 153, 51, glow_alpha)
            glow_pen = QPen(glow_color, 3)
            painter.setPen(glow_pen)
            painter.setBrush(Qt.NoBrush)
            frame_rect = QRectF(0, 0, self.width(), self.height())
            painter.drawRoundedRect(frame_rect, 8, 8)

        if self.is_low_attention:
            glow_alpha = 80 + int(40 * abs(np.sin(datetime.now().timestamp() * 3 + 1)))
            glow_color = QColor(255, 51, 51, glow_alpha)
            glow_pen = QPen(glow_color, 3)
            painter.setPen(glow_pen)
            painter.setBrush(Qt.NoBrush)
            frame_rect = QRectF(0, 0, self.width(), self.height())
            painter.drawRoundedRect(frame_rect, 8, 8)

        painter.setPen(QPen(QColor(245, 166, 35), 1.5))
        painter.setBrush(Qt.NoBrush)
        frame_rect = QRectF(1, 1, self.width() - 2, self.height() - 2)
        painter.drawRoundedRect(frame_rect, 8, 8)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update()

    def enterEvent(self, event):
        palette = self.palette()
        palette.setColor(QPalette.Window, QColor(20, 70, 130))
        self.setPalette(palette)
        super().enterEvent(event)
        self.update()

    def leaveEvent(self, event):
        palette = self.palette()
        palette.setColor(QPalette.Window, QColor(10, 46, 92))
        self.setPalette(palette)
        super().leaveEvent(event)
        self.update()


# ----------------------------------------------------------------------
# HistoryBarChartWidget (Ocean theme)
# ----------------------------------------------------------------------
class HistoryBarChartWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.history = None
        self.history_type = "absent"
        self.student_data = []
        self.setMinimumHeight(300)
        self.setStyleSheet("background-color: transparent;")

    def update_history(self, history, history_type="absent"):
        self.history = history
        self.history_type = history_type
        self.refresh_data()
        self.update()

    def refresh_data(self):
        if not self.history:
            self.student_data = []
            return

        if self.history_type == "absent":
            stats = self.history.get_absent_stats()
        else:
            stats = self.history.get_low_stats()

        sorted_stats = sorted(stats.items(), key=lambda x: x[1]['count'], reverse=True)

        self.student_data = []
        for name, data in sorted_stats:
            initials = "".join([p[0] for p in name.split()[:2]]).upper()
            pixmap = QPixmap(40, 40)
            pixmap.fill(Qt.transparent)
            painter = QPainter(pixmap)
            painter.setRenderHint(QPainter.Antialiasing)
            gradient = QRadialGradient(20, 20, 20)
            gradient.setColorAt(0, QColor(245, 166, 35, 100))
            gradient.setColorAt(1, QColor(200, 150, 0, 100))
            painter.setBrush(gradient)
            painter.setPen(QPen(QColor(245, 166, 35), 2))
            painter.drawEllipse(2, 2, 36, 36)
            painter.setPen(QColor(255, 255, 255))
            font = QFont("Segoe UI", 12, QFont.Bold)
            painter.setFont(font)
            painter.drawText(pixmap.rect(), Qt.AlignCenter, initials)
            painter.end()

            self.student_data.append({
                "name": name,
                "count": data['count'],
                "avatar": pixmap,
                "last": data['last']
            })

    @safe_execution(error_msg="Failed to paint bar chart")
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        if not self.student_data:
            painter.setPen(QPen(QColor(150, 150, 150), 1))
            painter.setFont(QFont("Segoe UI", 12))
            painter.drawText(self.rect(), Qt.AlignCenter, "No detections yet")
            return

        margin = 60
        bottom_margin = 100
        chart_width = self.width() - margin * 2
        chart_height = self.height() - margin - bottom_margin

        if chart_width <= 0 or chart_height <= 0:
            return

        num_bars = len(self.student_data)
        if num_bars == 0:
            return

        max_count = max(data['count'] for data in self.student_data) if self.student_data else 1
        if max_count == 0:
            max_count = 1

        bar_width = min(60, (chart_width / num_bars) * 0.6)
        spacing = (chart_width - bar_width * num_bars) / (num_bars + 1) if num_bars > 1 else 0

        x_start = margin + spacing

        if self.history_type == "absent":
            colors = {
                "high": QColor(255, 153, 51),
                "medium": QColor(255, 200, 100),
                "low": QColor(255, 220, 180),
                "glow": QColor(255, 153, 51, 30)
            }
        else:
            colors = {
                "high": QColor(255, 51, 51),
                "medium": QColor(255, 100, 100),
                "low": QColor(255, 180, 180),
                "glow": QColor(255, 51, 51, 30)
            }

        painter.setPen(QPen(QColor(70, 120, 180), 1, Qt.DashLine))
        for i in range(5):
            y = margin + chart_height - (i / 4) * chart_height
            painter.drawLine(margin, y, self.width() - margin, y)
            value = int((i / 4) * max_count)
            painter.setPen(QPen(QColor(150, 150, 150), 1))
            painter.setFont(QFont("Segoe UI", 8))
            painter.drawText(5, y + 4, str(value))

        for i, data in enumerate(self.student_data):
            x = x_start + i * (bar_width + spacing)
            bar_height = (data['count'] / max_count) * chart_height
            y = margin + chart_height - bar_height

            if data['count'] >= 5:
                color = colors["high"]
                glow_color = colors["glow"]
            elif data['count'] >= 3:
                color = colors["medium"]
                glow_color = colors["glow"]
            else:
                color = colors["low"]
                glow_color = colors["glow"]

            glow_rect = QRectF(x - 4, y - 4, bar_width + 8, bar_height + 8)
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(glow_color, 8))
            painter.drawRoundedRect(glow_rect, 4, 4)

            rect = QRectF(x, y, bar_width, bar_height)
            painter.setBrush(color)
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(rect, 4, 4)

            if data['count'] > 0:
                painter.setPen(QPen(QColor(245, 166, 35), 1))
                painter.setFont(QFont("Segoe UI", 9, QFont.Bold))
                text_rect = QRectF(x, y - 22, bar_width, 20)
                painter.drawText(text_rect, Qt.AlignCenter, str(data['count']))

            avatar_x = x + (bar_width - 40) / 2
            avatar_y = self.height() - 70
            painter.drawPixmap(int(avatar_x), int(avatar_y), 40, 40, data['avatar'])

            painter.setPen(QPen(QColor(245, 166, 35), 1))
            painter.setFont(QFont("Segoe UI", 8, QFont.Bold))
            name_rect = QRectF(x, avatar_y + 45, bar_width, 20)
            name_text = data['name']
            if painter.fontMetrics().horizontalAdvance(name_text) > bar_width:
                name_text = name_text[:8] + "..."
            painter.drawText(name_rect, Qt.AlignCenter, name_text)

            if data['last']:
                painter.setPen(QPen(QColor(150, 150, 150), 1))
                painter.setFont(QFont("Segoe UI", 7))
                time_rect = QRectF(x, avatar_y + 65, bar_width, 15)
                time_text = data['last'].strftime("%H:%M")
                painter.drawText(time_rect, Qt.AlignCenter, time_text)

        painter.setPen(QPen(QColor(70, 120, 180, 50), 1))
        painter.setBrush(Qt.NoBrush)
        painter.drawRect(margin, margin, chart_width, chart_height)


# ----------------------------------------------------------------------
# StudentPopupWindow - Ocean theme, centered, with real profile images
# ----------------------------------------------------------------------
class StudentPopupWindow(QWidget, TranslatableMixin):
    def __init__(self, parent=None):
        super().__init__(parent)
        # self._current_language is now set by TranslatableMixin.__init__
        self.setWindowTitle(self._tr('popup_title'))
        self.setMinimumSize(700, 500)
        self.resize(750, 550)
        self.setWindowFlags(Qt.Window)
        self.setWindowModality(Qt.NonModal)

        # Ocean gradient background
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0a2e5c, stop:1 #0a4a7a);
                font-family: 'Segoe UI', Arial, sans-serif;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
            }
            QScrollArea {
                background-color: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background: #0a2e5c;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #f5a623;
                border-radius: 4px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background: #f0c800;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
            QScrollBar:horizontal {
                background: #0a2e5c;
                height: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:horizontal {
                background: #f5a623;
                border-radius: 4px;
                min-width: 30px;
            }
            QScrollBar::handle:horizontal:hover {
                background: #f0c800;
            }
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
                width: 0px;
            }
            QPushButton {
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QTabWidget::pane {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0a2e5c, stop:1 #0a4a7a);
                border: none;
            }
            QTabBar::tab {
                background-color: #0a2e5c;
                color: #7ab8d4;
                padding: 10px 20px;
                margin: 2px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
            QTabBar::tab:selected {
                background-color: #f5a623;
                color: #0a2e5c;
            }
            QTabBar::tab:hover:!selected {
                background-color: #1a5a8c;
            }
        """)

        # Center on screen
        screen = QApplication.primaryScreen().geometry()
        self.move((screen.width() - self.width()) // 2,
                  (screen.height() - self.height()) // 2)

        self.sort_mode = "highest"
        self.students_data = {}
        self.error_handler = None
        self.absent_minded = {}
        self.low_attention = {}
        self.history = None
        self.pixmap_cache = {}  # Cache for profile images

        self.init_ui()
        self.student_widgets = {}

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        header_widget = QWidget()
        header_widget.setStyleSheet("""
            background-color: rgba(10, 46, 92, 0.7);
            border-radius: 12px;
            padding: 5px;
        """)
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(20, 15, 20, 15)

        title_container = QWidget()
        title_layout = QHBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(15)

        title_icon = QLabel("📊")
        title_icon.setStyleSheet("font-size: 28px;")
        title_layout.addWidget(title_icon)

        self.title_text = QLabel(self._tr('popup_header_title'))
        self.title_text.setStyleSheet("""
            font-size: 22px;
            font-weight: bold;
            color: #f5a623;
        """)
        title_layout.addWidget(self.title_text)

        self.student_count_label = QLabel(self._tr('popup_student_count', count=0))
        self.student_count_label.setStyleSheet("""
            font-size: 14px;
            color: #7ab8d4;
            padding: 4px 12px;
            background-color: rgba(255,255,255,0.05);
            border-radius: 12px;
        """)
        title_layout.addWidget(self.student_count_label)

        self.absent_count_label = QLabel(self._tr('popup_absent_count', count=0))
        self.absent_count_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #ff9933;
            padding: 4px 12px;
            background-color: rgba(255, 153, 51, 0.15);
            border-radius: 12px;
        """)
        title_layout.addWidget(self.absent_count_label)

        self.low_count_label = QLabel(self._tr('popup_low_count', count=0))
        self.low_count_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #ff3333;
            padding: 4px 12px;
            background-color: rgba(255, 51, 51, 0.15);
            border-radius: 12px;
        """)
        title_layout.addWidget(self.low_count_label)

        header_layout.addWidget(title_container)
        header_layout.addStretch()

        # Language toggle button
        self.lang_btn = QPushButton("한국어")
        self.lang_btn.setFixedSize(60, 30)
        self.lang_btn.setCursor(Qt.PointingHandCursor)
        self.lang_btn.setStyleSheet("""
            QPushButton {
                background: rgba(245, 166, 35, 0.2);
                color: #f5a623;
                border: 1px solid rgba(245, 166, 35, 0.3);
                border-radius: 6px;
                font-size: 10px;
                font-weight: 600;
                padding: 0 6px;
            }
            QPushButton:hover {
                background: rgba(245, 166, 35, 0.35);
            }
        """)
        self.lang_btn.clicked.connect(self.toggle_language)
        header_layout.addWidget(self.lang_btn)

        main_layout.addWidget(header_widget)

        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane {
                background-color: transparent;
                border: none;
            }
        """)

        self.students_tab = self.create_students_tab()
        self.tab_widget.addTab(self.students_tab, self._tr('tab_students'))

        # History tab
        history_tab = QWidget()
        history_layout = QVBoxLayout(history_tab)
        history_layout.setContentsMargins(0, 0, 0, 0)
        history_layout.setSpacing(10)

        self.history_header = QLabel(self._tr('history_header'))
        self.history_header.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            color: #f5a623;
            padding: 10px;
            background-color: rgba(10, 46, 92, 0.7);
            border-radius: 8px;
        """)
        history_layout.addWidget(self.history_header)

        history_sub_tabs = QTabWidget()
        history_sub_tabs.setStyleSheet("""
            QTabWidget::pane {
                background-color: transparent;
                border: none;
            }
            QTabBar::tab {
                background-color: #0a2e5c;
                color: #7ab8d4;
                padding: 8px 16px;
                margin: 2px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 12px;
            }
            QTabBar::tab:selected {
                background-color: #f5a623;
                color: #0a2e5c;
            }
        """)

        self.absent_history_tab = QWidget()
        absent_history_layout = QVBoxLayout(self.absent_history_tab)
        absent_history_layout.setContentsMargins(0, 0, 0, 0)
        self.absent_bar_chart = HistoryBarChartWidget()
        absent_history_layout.addWidget(self.absent_bar_chart)
        history_sub_tabs.addTab(self.absent_history_tab, self._tr('history_tab_absent'))

        self.low_history_tab = QWidget()
        low_history_layout = QVBoxLayout(self.low_history_tab)
        low_history_layout.setContentsMargins(0, 0, 0, 0)
        self.low_bar_chart = HistoryBarChartWidget()
        low_history_layout.addWidget(self.low_bar_chart)
        history_sub_tabs.addTab(self.low_history_tab, self._tr('history_tab_low'))

        history_layout.addWidget(history_sub_tabs)

        self.clear_btn = QPushButton(self._tr('history_clear'))
        self.clear_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 51, 51, 0.15);
                color: #ff3333;
                border: 1px solid rgba(255, 51, 51, 0.3);
                border-radius: 6px;
                padding: 8px 20px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: rgba(255, 51, 51, 0.25);
                border: 1px solid rgba(255, 51, 51, 0.6);
            }
        """)
        self.clear_btn.clicked.connect(self.clear_history)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(self.clear_btn)
        history_layout.addLayout(btn_layout)

        self.tab_widget.addTab(history_tab, self._tr('tab_history'))

        main_layout.addWidget(self.tab_widget)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.close_btn = QPushButton(self._tr('btn_close'))
        self.close_btn.setStyleSheet("""
            QPushButton {
                background-color: #f5a623;
                color: #0a2e5c;
                border: none;
                padding: 10px 30px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #f0c800;
            }
            QPushButton:pressed {
                background-color: #cca600;
            }
        """)
        self.close_btn.clicked.connect(self.close)
        btn_layout.addWidget(self.close_btn)
        btn_layout.addStretch()

        main_layout.addLayout(btn_layout)

    def update_ui_texts(self):
        """Update all UI texts when language changes."""
        self.setWindowTitle(self._tr('popup_title'))
        self.title_text.setText(self._tr('popup_header_title'))
        self.student_count_label.setText(self._tr('popup_student_count', count=len(self.students_data)))
        
        absent_count = len(self.absent_minded)
        low_count = len(self.low_attention)
        self.absent_count_label.setText(self._tr('popup_absent_count', count=absent_count))
        self.low_count_label.setText(self._tr('popup_low_count', count=low_count))
        
        self.tab_widget.setTabText(0, self._tr('tab_students'))
        self.tab_widget.setTabText(1, self._tr('tab_history'))
        
        self.history_header.setText(self._tr('history_header'))
        self.clear_btn.setText(self._tr('history_clear'))
        self.close_btn.setText(self._tr('btn_close'))
        
        # Update tab texts for history sub-tabs
        for i in range(self.tab_widget.count()):
            if i == 1:  # History tab
                sub_tab = self.tab_widget.widget(i)
                if sub_tab:
                    sub_tabs = sub_tab.findChild(QTabWidget)
                    if sub_tabs:
                        sub_tabs.setTabText(0, self._tr('history_tab_absent'))
                        sub_tabs.setTabText(1, self._tr('history_tab_low'))
        
        # Update sort buttons
        if hasattr(self, 'highest_btn'):
            if self.sort_mode == "highest":
                self.highest_btn.setText(self._tr('sort_highest'))
            else:
                self.highest_btn.setText(self._tr('sort_highest'))
        if hasattr(self, 'lowest_btn'):
            if self.sort_mode == "lowest":
                self.lowest_btn.setText(self._tr('sort_lowest'))
            else:
                self.lowest_btn.setText(self._tr('sort_lowest'))
        
        # Update lang button text
        self.lang_btn.setText("English" if self._current_language == 'ko' else "한국어")

    def toggle_language(self):
        self._current_language = 'ko' if self._current_language == 'en' else 'en'
        self.update_ui_texts()

    def create_students_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        sort_container = QWidget()
        sort_container.setStyleSheet("background-color: rgba(10, 46, 92, 0.7); border-radius: 8px; padding: 8px;")
        sort_layout = QHBoxLayout(sort_container)
        sort_layout.setContentsMargins(15, 5, 15, 5)

        self.sort_label = QLabel(self._tr('sort_by'))
        self.sort_label.setStyleSheet("color: #7ab8d4; font-size: 13px;")
        sort_layout.addWidget(self.sort_label)

        self.highest_btn = QPushButton(self._tr('sort_highest'))
        self.highest_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(245, 166, 35, 0.2);
                color: #f5a623;
                border: 2px solid #f5a623;
                border-radius: 6px;
                padding: 6px 16px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(245, 166, 35, 0.3);
            }
            QPushButton:pressed {
                background-color: rgba(245, 166, 35, 0.4);
            }
        """)
        self.highest_btn.clicked.connect(lambda: self.set_sort_mode("highest"))
        sort_layout.addWidget(self.highest_btn)

        self.lowest_btn = QPushButton(self._tr('sort_lowest'))
        self.lowest_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(0, 212, 255, 0.12);
                color: #00d4ff;
                border: 1px solid rgba(0, 212, 255, 0.25);
                border-radius: 6px;
                padding: 6px 16px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(0, 212, 255, 0.22);
                border: 1px solid rgba(0, 212, 255, 0.5);
            }
            QPushButton:pressed {
                background-color: rgba(0, 212, 255, 0.32);
            }
        """)
        self.lowest_btn.clicked.connect(lambda: self.set_sort_mode("lowest"))
        sort_layout.addWidget(self.lowest_btn)

        sort_layout.addStretch()
        layout.addWidget(sort_container)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setStyleSheet("""
            QScrollArea {
                background-color: transparent;
                border: none;
            }
            QScrollArea > QWidget > QWidget {
                background-color: transparent;
            }
        """)

        self.scroll_content = QWidget()
        self.scroll_content.setStyleSheet("background-color: transparent;")
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setContentsMargins(0, 0, 0, 0)
        self.scroll_layout.setSpacing(4)
        self.scroll_layout.setAlignment(Qt.AlignTop)

        scroll.setWidget(self.scroll_content)
        layout.addWidget(scroll)

        self.student_widgets = {}

        return widget

    def set_sort_mode(self, mode):
        self.sort_mode = mode

        if mode == "highest":
            self.highest_btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(245, 166, 35, 0.25);
                    color: #f5a623;
                    border: 2px solid #f5a623;
                    border-radius: 6px;
                    padding: 6px 16px;
                    font-size: 12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: rgba(245, 166, 35, 0.35);
                }
                QPushButton:pressed {
                    background-color: rgba(245, 166, 35, 0.45);
                }
            """)
            self.lowest_btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(0, 212, 255, 0.08);
                    color: #00d4ff;
                    border: 1px solid rgba(0, 212, 255, 0.25);
                    border-radius: 6px;
                    padding: 6px 16px;
                    font-size: 12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: rgba(0, 212, 255, 0.18);
                    border: 1px solid rgba(0, 212, 255, 0.5);
                }
                QPushButton:pressed {
                    background-color: rgba(0, 212, 255, 0.28);
                }
            """)
        else:
            self.lowest_btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(0, 212, 255, 0.25);
                    color: #00d4ff;
                    border: 2px solid #00d4ff;
                    border-radius: 6px;
                    padding: 6px 16px;
                    font-size: 12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: rgba(0, 212, 255, 0.35);
                }
                QPushButton:pressed {
                    background-color: rgba(0, 212, 255, 0.45);
                }
            """)
            self.highest_btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(245, 166, 35, 0.08);
                    color: #f5a623;
                    border: 1px solid rgba(245, 166, 35, 0.25);
                    border-radius: 6px;
                    padding: 6px 16px;
                    font-size: 12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: rgba(245, 166, 35, 0.18);
                    border: 1px solid rgba(245, 166, 35, 0.5);
                }
                QPushButton:pressed {
                    background-color: rgba(245, 166, 35, 0.28);
                }
            """)
        self.refresh_display()

    def center_on_screen(self):
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

    def update_students(self, students_data, absent_minded=None, low_attention=None,
                        error_handler=None, history=None):
        self.students_data = students_data
        self.error_handler = error_handler
        self.absent_minded = absent_minded or {}
        self.low_attention = low_attention or {}
        self.history = history

        absent_count = len(self.absent_minded)
        low_count = len(self.low_attention)

        self.student_count_label.setText(self._tr('popup_student_count', count=len(students_data)))
        self.absent_count_label.setText(self._tr('popup_absent_count', count=absent_count))
        self.low_count_label.setText(self._tr('popup_low_count', count=low_count))

        if absent_count > 0:
            self.absent_count_label.setStyleSheet("""
                font-size: 14px;
                font-weight: bold;
                color: #ff9933;
                padding: 4px 12px;
                background-color: rgba(255, 153, 51, 0.15);
                border-radius: 12px;
            """)
        else:
            self.absent_count_label.setStyleSheet("""
                font-size: 14px;
                font-weight: bold;
                color: #33cc33;
                padding: 4px 12px;
                background-color: rgba(51, 204, 51, 0.1);
                border-radius: 12px;
            """)

        if low_count > 0:
            self.low_count_label.setStyleSheet("""
                font-size: 14px;
                font-weight: bold;
                color: #ff3333;
                padding: 4px 12px;
                background-color: rgba(255, 51, 51, 0.15);
                border-radius: 12px;
            """)
        else:
            self.low_count_label.setStyleSheet("""
                font-size: 14px;
                font-weight: bold;
                color: #33cc33;
                padding: 4px 12px;
                background-color: rgba(51, 204, 51, 0.1);
                border-radius: 12px;
            """)

        if self.history:
            self.absent_bar_chart.update_history(history, "absent")
            self.low_bar_chart.update_history(history, "low")

        self.refresh_display()

    def refresh_display(self):
        """Refresh the student widgets, using cached profile images."""
        if not self.students_data:
            for widget in self.student_widgets.values():
                widget.deleteLater()
            self.student_widgets.clear()
            return

        sorted_items = self.sort_students(self.students_data, self.sort_mode)

        for widget in self.student_widgets.values():
            widget.deleteLater()
        self.student_widgets.clear()

        for username, data in sorted_items:
            display_name = data.get('display_name', username)
            desc = self._tr('student_widget_desc')
            # Pass the pixmap cache to each widget
            widget = StudentWidget(username, display_name, desc, pixmap_cache=self.pixmap_cache)
            if self.error_handler:
                widget.set_error_handler(self.error_handler)

            self.student_widgets[username] = widget
            self.scroll_layout.addWidget(widget)

            main_value = data.get('last_value', 50.0)
            history = data.get('values', [])

            is_absent = username in self.absent_minded
            absent_severity = ""
            absent_count = 0
            is_low = username in self.low_attention
            low_severity = ""
            low_count = 0
            last_time = None

            if is_absent:
                absent_severity = self.absent_minded[username].get('severity', 'medium')
                if self.history:
                    absent_count = self.history.get_absent_count(username)
                    last_time = self.history.get_absent_last_detection(username)

            if is_low:
                low_severity = self.low_attention[username].get('severity', 'medium')
                if self.history:
                    low_count = self.history.get_low_count(username)
                    if not last_time:
                        last_time = self.history.get_low_last_detection(username)

            widget.update_data(main_value, history,
                               is_absent, absent_severity, absent_count,
                               is_low, low_severity, low_count, last_time)

    def sort_students(self, students_data, mode):
        items = list(students_data.items())
        def sort_key(item):
            username, data = item
            is_absent = username in self.absent_minded
            is_low = username in self.low_attention

            absent_score = 10 if is_absent else 0
            low_score = 5 if is_low else 0

            severity_score = {
                'critical': 3,
                'high': 2,
                'medium': 1,
                'low': 0
            }
            absent_severity = severity_score.get(self.absent_minded.get(username, {}).get('severity', ''), 0) if is_absent else 0
            low_severity = severity_score.get(self.low_attention.get(username, {}).get('severity', ''), 0) if is_low else 0

            value = data.get('last_value', 0)

            return (-absent_score, -low_score, -absent_severity, -low_severity, -value if mode == "highest" else value)

        items.sort(key=sort_key)
        return items

    def clear_history(self):
        if self.history:
            self.history.clear()
            self.absent_bar_chart.update_history(self.history, "absent")
            self.low_bar_chart.update_history(self.history, "low")

    def showEvent(self, event):
        super().showEvent(event)
        QTimer.singleShot(10, self.center_on_screen)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.center_on_screen()


# ----------------------------------------------------------------------
# MainGraphWidget - Shows "No students connected" when server stops sending
# ----------------------------------------------------------------------
class MainGraphWidget(QWidget):
    FIXED_WIDTH = 229
    FIXED_HEIGHT = 100

    def __init__(self, parent=None):
        super().__init__(parent)
        self.error_handler = None
        self.setFixedSize(self.FIXED_WIDTH, self.FIXED_HEIGHT)
        self.data_points = []
        self.background_color = QColor(0, 0, 0, 0)
        self.grid_color = QColor(200, 190, 180, 60)
        self.line_width = 1.25
        self.current_percentage = 0.0
        self.status_colors = {
            "red": QColor(255, 51, 51),
            "orange": QColor(255, 153, 51),
            "green": QColor(51, 204, 51)
        }
        self.current_status = "orange"
        self.current_value = 0.0
        self.show_menu_icon = True
        self.menu_icon_rect = QRect()
        self.setMouseTracking(True)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.absent_count = 0
        self.low_count = 0
        self.anomaly_badge_rect = QRect()
        self.no_data_message = "Waiting for data..."
        self.has_data = False
        self._no_data_text = "No students connected"

    def set_error_handler(self, error_handler):
        self.error_handler = error_handler

    @safe_execution(default_return=QColor(255, 153, 51), error_msg="Failed to get color")
    def get_color_for_value(self, value):
        if value < 40:
            return self.status_colors["red"]
        elif value < 60:
            return self.status_colors["orange"]
        else:
            return self.status_colors["green"]

    @safe_execution(default_return="orange", error_msg="Failed to get status")
    def get_status(self, value):
        if value < 40:
            return "red"
        elif value < 60:
            return "orange"
        else:
            return "green"

    @safe_execution(error_msg="Failed to set values")
    def set_values(self, values, current_value=None, absent_count=0, low_count=0, has_data=False, no_data_message=""):
        self.absent_count = absent_count
        self.low_count = low_count
        self.has_data = has_data
        self.no_data_message = no_data_message or "Waiting for data..."

        if has_data and values and len(values) >= 2:
            self.data_points = values[-30:]
            self.current_value = self.data_points[-1]
            if current_value is not None:
                self.current_percentage = current_value
            else:
                self.current_percentage = self.current_value
            self.current_status = self.get_status(self.current_percentage)
        else:
            self.data_points = []
            self.current_value = 0
            self.current_percentage = 0
            self.current_status = "orange"
        self.update()

    def clear_data(self):
        self.data_points = []
        self.current_value = 0
        self.current_percentage = 0
        self.current_status = "orange"
        self.has_data = False
        self.update()

    @safe_execution(error_msg="Failed to paint graph")
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Draw "No Data" message if no data
        if not self.has_data or len(self.data_points) < 2:
            painter.setPen(QPen(QColor(200, 200, 200, 180), 1))
            painter.setFont(QFont("Segoe UI", 9, QFont.Bold))

            rect = self.rect()
            rect = rect.adjusted(10, 10, -10, -10)

            # Draw an icon
            icon_rect = QRect(rect.x() + rect.width() // 2 - 12,
                             rect.y() + 2, 24, 24)
            painter.setFont(QFont("Segoe UI", 14))
            painter.drawText(icon_rect, Qt.AlignCenter, "👤")

            # Show "No students connected" message
            if "No students" in self.no_data_message or "Waiting" in self.no_data_message:
                message = self.no_data_message
            else:
                message = self._no_data_text

            painter.setPen(QPen(QColor(200, 200, 200, 180), 1))
            painter.setFont(QFont("Segoe UI", 8))
            painter.drawText(rect.x(), rect.y() + rect.height() - 30,
                           rect.width(), 20, Qt.AlignCenter, message)
            return

        # ===== Normal data display =====
        if len(self.data_points) >= 2:
            painter.setPen(QPen(self.grid_color, 0.5))
            for i in range(5):
                y = i * (self.height() / 4)
                painter.drawLine(0, y, self.width(), y)
            min_val = min(self.data_points)
            max_val = max(self.data_points)
            val_range = max_val - min_val if max_val > min_val else 1
            padding = 8
            scaled = []
            for v in self.data_points:
                scaled_y = ((v - min_val) / val_range) * (self.height() - padding * 2) + padding
                scaled.append(scaled_y)
            step = self.width() / (len(scaled) - 1)
            for i in range(len(scaled) - 1):
                color = self.get_color_for_value(self.data_points[i])
                painter.setPen(QPen(color, self.line_width))
                x1 = i * step
                y1 = self.height() - scaled[i]
                x2 = (i + 1) * step
                y2 = self.height() - scaled[i + 1]
                painter.drawLine(x1, y1, x2, y2)

        # Draw anomaly badge
        total = self.absent_count + self.low_count
        if total > 0:
            parts = []
            if self.absent_count > 0:
                parts.append(f"🧠{self.absent_count}")
            if self.low_count > 0:
                parts.append(f"⬇️{self.low_count}")
            display_text = "  ".join(parts)

            if self.absent_count > 0 and self.low_count > 0:
                bg_color = QColor(255, 153, 51, 220)
            elif self.absent_count > 0:
                bg_color = QColor(255, 153, 51, 220)
            else:
                bg_color = QColor(255, 51, 51, 220)

            painter.setFont(QFont("Segoe UI", 9, QFont.Bold))
            text_metrics = painter.fontMetrics()
            text_width = text_metrics.horizontalAdvance(display_text)
            badge_padding = 10
            badge_height = 22
            badge_width = text_width + badge_padding * 2

            badge_x = self.width() - badge_width - 4
            badge_y = 4
            badge_rect = QRect(badge_x, badge_y, badge_width, badge_height)
            self.anomaly_badge_rect = badge_rect

            painter.save()
            painter.setPen(Qt.NoPen)
            path = QPainterPath()
            radius = 11
            path.addRoundedRect(badge_rect, radius, radius)
            painter.fillPath(path, bg_color)
            glow_color = QColor(255, 255, 255, 30)
            glow_path = QPainterPath()
            glow_rect = badge_rect.adjusted(-2, -2, 2, 2)
            glow_path.addRoundedRect(glow_rect, radius + 2, radius + 2)
            painter.fillPath(glow_path, glow_color)
            painter.restore()

            painter.setFont(QFont("Segoe UI", 9, QFont.Bold))
            text_x = badge_x + badge_padding
            text_y = badge_y + badge_height // 2 + 4

            for part in parts:
                if part.startswith("🧠"):
                    painter.setPen(QPen(QColor(255, 153, 51), 1))
                elif part.startswith("⬇️"):
                    painter.setPen(QPen(QColor(255, 51, 51), 1))
                else:
                    painter.setPen(QPen(QColor(255, 255, 255), 1))
                painter.drawText(text_x, text_y, part)
                text_x += painter.fontMetrics().horizontalAdvance(part) + 6

        # Draw percentage
        if self.current_percentage > 0:
            if self.current_percentage < 40:
                text_color = QColor(255, 51, 51)
            elif self.current_percentage < 60:
                text_color = QColor(255, 153, 51)
            else:
                text_color = QColor(51, 204, 51)
            painter.setFont(QFont("Segoe UI", 14, QFont.Bold))
            padding = 6
            text_rect = self.rect()
            text_rect.setRight(text_rect.right() - padding)
            text_rect.setBottom(text_rect.bottom() - padding)
            shadow_offset = 1
            painter.setPen(QPen(QColor(0, 0, 0, 100), shadow_offset))
            painter.drawText(text_rect, Qt.AlignRight | Qt.AlignBottom, f"{self.current_percentage:.0f}%")
            painter.setPen(QPen(text_color, 1))
            painter.drawText(text_rect, Qt.AlignRight | Qt.AlignBottom, f"{self.current_percentage:.0f}%")

        # Draw "details" text with underline
        if self.show_menu_icon:
            text = self._tr('graph_details')
            font = painter.font()
            font.setPointSize(8)
            font.setUnderline(True)
            painter.setFont(font)
            text_rect = QRect(6, self.height() - 18, 50, 14)
            painter.setPen(QPen(QColor(245, 166, 35), 1))
            painter.drawText(text_rect, Qt.AlignLeft | Qt.AlignBottom, text)
            self.menu_icon_rect = text_rect

    def _tr(self, key, **kwargs):
        parent = self.parent()
        while parent:
            if hasattr(parent, '_tr'):
                return parent._tr(key, **kwargs)
            parent = parent.parent()
        return get_translation('en', key, **kwargs)

    def mouseMoveEvent(self, event):
        pos = event.position().toPoint()
        if (self.absent_count + self.low_count) > 0 and self.anomaly_badge_rect.contains(pos):
            self.setCursor(Qt.PointingHandCursor)
        elif self.show_menu_icon and self.menu_icon_rect.contains(pos):
            self.setCursor(Qt.PointingHandCursor)
        else:
            self.setCursor(Qt.ArrowCursor)
        super().mouseMoveEvent(event)

    def mousePressEvent(self, event):
        pos = event.position().toPoint()
        if (self.absent_count + self.low_count) > 0 and self.anomaly_badge_rect.contains(pos):
            if self.parent():
                parent = self.parent()
                while parent:
                    if hasattr(parent, 'show_student_popup'):
                        parent.show_student_popup()
                        break
                    parent = parent.parent()
            return
        if self.show_menu_icon and self.menu_icon_rect.contains(pos):
            if self.parent():
                parent = self.parent()
                while parent:
                    if hasattr(parent, 'show_student_popup'):
                        parent.show_student_popup()
                        break
                    parent = parent.parent()
            return
        super().mousePressEvent(event)


# ----------------------------------------------------------------------
# TeacherDashboard - Main dashboard with DATA TIMEOUT
# ----------------------------------------------------------------------
class TeacherDashboard(QMainWindow, TranslatableMixin):
    FIXED_WIDTH = 229
    FIXED_HEIGHT = 100

    def __init__(self, parent=None):
        super().__init__(parent)
        # self._current_language is now set by TranslatableMixin.__init__

        self.error_handler = ErrorHandler(self)
        self.student_widgets = {}
        self.avg_history = []
        self.student_popup = None
        self.is_first_attempt = True

        self.student_histories = {}
        self.absent_minded = {}
        self.low_attention = {}
        self.history = DetectionHistory(max_history=100)
        self.students_data = {}
        self.avg_percentage = 0.0
        self.display_names = {}
        self.has_data = False
        self.no_data_message = "Waiting for data..."

        # TCP/SSL Connection thread
        self.connection_thread = None
        self.ssl_socket = None

        # DATA TIMEOUT - clears stale data after 5 seconds of no updates
        self.data_timeout = QTimer()
        self.data_timeout.setSingleShot(True)
        self.data_timeout.timeout.connect(self.on_data_timeout)
        self.data_timeout_interval = 5000  # 5 seconds

        self.setWindowTitle(self._tr('window_title'))
        self.setFixedSize(self.FIXED_WIDTH, self.FIXED_HEIGHT)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)

        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setStyleSheet("""
            QMainWindow { background-color: transparent; }
            QLabel { color: #333333; }
        """)

        self.init_ui()
        self.stacked_widget.setCurrentWidget(self.connecting_widget)
        QTimer.singleShot(500, self.connect_to_server)

    def update_ui_texts(self):
        """Update UI texts when language changes."""
        self.setWindowTitle(self._tr('window_title'))
        # Update connecting label
        if hasattr(self, 'connecting_label'):
            self.connecting_label.setText(self._tr('status_connecting'))
        # Update connection failed label
        if hasattr(self, 'connection_failed_label'):
            current_text = self.connection_failed_label.text()
            if "Upgrade" in current_text:
                self.connection_failed_label.setText(self._tr('status_upgrade_required'))
            else:
                self.connection_failed_label.setText(self._tr('status_connection_failed'))
        # Update retry button
        if hasattr(self, 'connection_failed_retry_btn'):
            self.connection_failed_retry_btn.setText(self._tr('btn_retry'))

    def _tr(self, key, **kwargs):
        """Translate a key using the current language."""
        text = TRANSLATIONS[self._current_language].get(key, key)
        if kwargs:
            return text.format(**kwargs)
        return text

    def toggle_language(self):
        self._current_language = 'ko' if self._current_language == 'en' else 'en'
        # Update main window
        self.update_ui_texts()
        # Update popup if visible
        if self.student_popup and self.student_popup.isVisible():
            self.student_popup._current_language = self._current_language
            self.student_popup.update_ui_texts()
        # Update graph
        if hasattr(self, 'class_graph'):
            self.class_graph.update()

    def connect_to_server(self):
        print("🔌 Connecting to server via TCP/SSL on localhost:5012...")

        token = get_token()
        username = get_username()
        room = get_current_room()

        if not token or not room:
            self.on_connection_error(self._tr('error_auth_failed'))
            return

        self.connection_thread = ConnectionThread(token, room, username, "localhost", 5012)
        self.connection_thread.connected.connect(self.on_connected)
        self.connection_thread.error.connect(self.on_connection_error)
        self.connection_thread.data_processed.connect(self.process_update)
        self.connection_thread.start()

    def on_connected(self, ssl_socket):
        print("✅ Connected to server via TCP/SSL")
        self.ssl_socket = ssl_socket
        self.stacked_widget.setCurrentWidget(self.content_widget)
        self.spinner_timer.stop()
        self.is_first_attempt = False
        # Start data timeout timer
        self.data_timeout.start(self.data_timeout_interval)
        # Reset error state
        self.no_data_message = self._tr('status_waiting_data')
        self.has_data = False
        self.class_graph.set_values([], 0, 0, 0, False, self.no_data_message)

    def on_connection_error(self, error_msg):
        print(f"❌ Connection error: {error_msg}")
        self.spinner_timer.stop()

        # Clear any stale data
        self.has_data = False
        self.students_data = {}
        self.no_data_message = error_msg
        self.class_graph.set_values([], 0, 0, 0, False, error_msg)

        if self.student_popup and self.student_popup.isVisible():
            self.student_popup.update_students(
                self.students_data, {}, {}, self.error_handler, self.history
            )

        is_subscription_error = any(keyword in error_msg.lower()
                                   for keyword in ["subscription", "upgrade", "plan"])

        if is_subscription_error and not self.is_first_attempt:
            self.stacked_widget.setCurrentWidget(self.connection_failed_widget)
            self.connection_failed_label.setText(self._tr('status_upgrade_required'))
            self.connection_failed_label.setStyleSheet("color: #ff9933; font-size: 12px; font-weight: bold; background-color: transparent;")
            self.connection_failed_retry_btn.setText(self._tr('btn_retry'))
            self.error_handler.show_error_dialog(
                self._tr('error_subscription'),
                error_msg + "\n\n" + self._tr('error_subscription_message')
            )
            self.is_first_attempt = False
            return
        elif is_subscription_error and self.is_first_attempt:
            self.stacked_widget.setCurrentWidget(self.connection_failed_widget)
            self.connection_failed_label.setText(self._tr('status_upgrade_required'))
            self.connection_failed_label.setStyleSheet("color: #ff9933; font-size: 12px; font-weight: bold; background-color: transparent;")
            self.connection_failed_retry_btn.setText(self._tr('btn_retry'))
            self.is_first_attempt = False
            return
        else:
            self.stacked_widget.setCurrentWidget(self.connection_failed_widget)
            self.connection_failed_label.setText(self._tr('status_connection_failed'))
            self.connection_failed_label.setStyleSheet("color: #ff3333; font-size: 12px; font-weight: bold; background-color: transparent;")
            self.connection_failed_retry_btn.setText(self._tr('btn_retry'))
            self.error_handler.show_warning("Connection Error", error_msg)
            self.is_first_attempt = False
            QTimer.singleShot(5000, self.connect_to_server)

    def on_data_timeout(self):
        """Called when no data is received for the timeout interval."""
        print("⏳ Data timeout – no data received from server")
        self.has_data = False
        self.no_data_message = self._tr('status_data_timeout')
        self.class_graph.set_values([], 0, 0, 0, False, self.no_data_message)
        self.students_data = {}
        self.avg_history = []

        if self.student_popup and self.student_popup.isVisible():
            self.student_popup.update_students(
                self.students_data, {}, {}, self.error_handler, self.history
            )
        self.data_timeout.start(self.data_timeout_interval)

    def process_update(self, data):
        """Process the parsed analysis data (JSON from server)."""
        try:
            timestamp = data.get("timestamp", datetime.now().isoformat())
            student_names = data.get("students", [])
            attention = data.get("attention_values", [])
            avg = data.get("avg_percentage", 0.0)
            absent = data.get("absent_minded", {})
            low = data.get("low_attention", {})
            room = data.get("room", get_current_room())

            # Check if we have real data
            if len(student_names) == 0:
                print("📊 No students connected")
                self.has_data = False
                self.no_data_message = self._tr('status_no_students')
                self.class_graph.set_values(
                    [], 0, 0, 0, False, self.no_data_message
                )
                self.students_data = {}
                if self.student_popup and self.student_popup.isVisible():
                    self.student_popup.update_students(
                        self.students_data, {}, {}, self.error_handler, self.history
                    )
                self.data_timeout.start(self.data_timeout_interval)
                return

            self.has_data = True
            self.no_data_message = ""

            print(f"📊 Received data: {len(student_names)} students, avg: {avg:.1f}%")

            # Update display names
            for i, name in enumerate(student_names):
                if name not in self.display_names:
                    self.display_names[name] = name

            # Update student histories
            for i, name in enumerate(student_names):
                if i < len(attention):
                    if name not in self.student_histories:
                        self.student_histories[name] = []
                    self.student_histories[name].append(attention[i])
                    if len(self.student_histories[name]) > 30:
                        self.student_histories[name] = self.student_histories[name][-30:]

            # Track absent and low attention in history
            for name in absent:
                try:
                    self.history.add_absent_detection(name, datetime.fromisoformat(timestamp))
                except:
                    self.history.add_absent_detection(name)

            for name in low:
                try:
                    self.history.add_low_detection(name, datetime.fromisoformat(timestamp))
                except:
                    self.history.add_low_detection(name)

            self.absent_minded = absent
            self.low_attention = low
            self.avg_percentage = avg

            # Build students data
            self.students_data = {}
            for name in student_names:
                hist = self.student_histories.get(name, [])
                last_val = hist[-1] if hist else 50.0
                self.students_data[name] = {
                    "display_name": self.display_names.get(name, name),
                    "last_value": last_val,
                    "values": hist
                }

            # Update average history
            self.avg_history.append(avg)
            if len(self.avg_history) > 60:
                self.avg_history.pop(0)

            # Update main graph
            self.class_graph.set_values(
                self.avg_history,
                avg,
                len(self.absent_minded),
                len(self.low_attention),
                True,
                ""
            )

            # Update popup if visible
            if self.student_popup and self.student_popup.isVisible():
                self.student_popup.update_students(
                    self.students_data,
                    self.absent_minded,
                    self.low_attention,
                    self.error_handler,
                    self.history
                )

            # RESET THE TIMEOUT – we got fresh data
            self.data_timeout.start(self.data_timeout_interval)

        except Exception as e:
            print(f"Error processing update: {e}")
            traceback.print_exc()

    @safe_execution(error_msg="Failed to initialize UI")
    def init_ui(self):
        central = QWidget()
        central.setAttribute(Qt.WA_TranslucentBackground)
        central.setStyleSheet("background-color: transparent;")
        self.setCentralWidget(central)

        self.main_layout = QVBoxLayout(central)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setAttribute(Qt.WA_TranslucentBackground)
        self.stacked_widget.setStyleSheet("background-color: transparent;")
        self.main_layout.addWidget(self.stacked_widget)

        # Content widget (main dashboard)
        self.content_widget = QWidget()
        self.content_widget.setAttribute(Qt.WA_TranslucentBackground)
        self.content_widget.setStyleSheet("background-color: transparent;")

        content_layout = QVBoxLayout(self.content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        self.class_graph = MainGraphWidget()
        content_layout.addWidget(self.class_graph)

        self.stacked_widget.addWidget(self.content_widget)

        # Connecting widget
        self.connecting_widget = self.create_connecting_widget()
        self.stacked_widget.addWidget(self.connecting_widget)

        # Connection failed widget
        self.connection_failed_widget, self.connection_failed_label, self.connection_failed_retry_btn = self.create_connection_failed_widget()
        self.stacked_widget.addWidget(self.connection_failed_widget)

    def create_connecting_widget(self):
        widget = QWidget()
        widget.setAttribute(Qt.WA_TranslucentBackground)
        widget.setFixedSize(self.FIXED_WIDTH, self.FIXED_HEIGHT)
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(5, 5, 5, 5)

        self.connecting_label = QLabel(self._tr('status_connecting'))
        self.connecting_label.setStyleSheet("""
            color: #f5a623;
            font-size: 12px;
            font-weight: bold;
            background-color: transparent;
        """)
        self.connecting_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.connecting_label)

        self.spinner_timer = QTimer()
        self.spinner_timer.timeout.connect(self.update_connecting_animation)
        self.spinner_chars = ["⏳", "⟳", "⟳", "⟳"]
        self.spinner_index = 0
        self.spinner_timer.start(300)

        return widget

    def update_connecting_animation(self):
        self.spinner_index = (self.spinner_index + 1) % len(self.spinner_chars)
        self.connecting_label.setText(f"{self.spinner_chars[self.spinner_index]} " + self._tr('status_connecting'))

    def create_connection_failed_widget(self):
        widget = QWidget()
        widget.setAttribute(Qt.WA_TranslucentBackground)
        widget.setFixedSize(self.FIXED_WIDTH, self.FIXED_HEIGHT)
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(5, 5, 5, 5)

        label = QLabel(self._tr('status_connection_failed'))
        label.setStyleSheet("color: #ff3333; font-size: 12px; font-weight: bold; background-color: transparent;")
        label.setAlignment(Qt.AlignCenter)
        layout.addWidget(label)

        retry_btn = QPushButton(self._tr('btn_retry'))
        retry_btn.setStyleSheet("""
            QPushButton {
                background-color: #f5a623;
                color: #0a2e5c;
                border: none;
                padding: 4px 8px;
                border-radius: 3px;
                font-size: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #f0c800;
            }
        """)
        retry_btn.clicked.connect(self.connect_to_server)
        layout.addWidget(retry_btn, alignment=Qt.AlignCenter)

        return widget, label, retry_btn

    @safe_execution(error_msg="Failed to show student popup")
    def show_student_popup(self):
        if self.student_popup is None or not self.student_popup.isVisible():
            self.student_popup = StudentPopupWindow(self)
            # Sync language
            self.student_popup._current_language = self._current_language
            self.student_popup.show()
            self.student_popup.update_students(
                self.students_data,
                self.absent_minded,
                self.low_attention,
                self.error_handler,
                self.history
            )
        else:
            self.student_popup.raise_()
            self.student_popup.activateWindow()
            self.student_popup.center_on_screen()

    def closeEvent(self, event):
        if self.connection_thread:
            self.connection_thread.stop()
            self.connection_thread = None
        if self.ssl_socket:
            try:
                self.ssl_socket.close()
            except:
                pass
        if self.student_popup:
            self.student_popup.close()
        event.accept()


# ----------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    window = TeacherDashboard()
    window.show()
    sys.exit(app.exec())