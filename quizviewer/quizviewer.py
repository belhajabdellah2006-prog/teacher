# quizviewer.py
# 3D Visualization Client for Behavioral Server
# Connects to server.py via WebSocket, receives real-time student positions and confusion scores
# Uses token_manager for authentication
# UPDATED: Clean light theme with white background, no stars/particles
# UPDATED: Clean coin design with avatar images as the main focus
# UPDATED: Removed colorful emissive effects from coins
# NEW: Subscription plan error handling (first attempt: no dialog, retry: show dialog)
# NEW: Upgrade label at top
# NEW: Vertical layout with WebView 80%, bottom panel 20%
# NEW: Instant coin movement (copy instead of lerp)
# NEW: Restart WebView button with full cleanup
# NEW: Reconnect button moved to top-left
# NEW: Korean/English language switcher

import sys
import json
import random
import math
import os
import base64
import asyncio
import threading
import websockets
import ssl
import requests
from datetime import datetime
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineSettings
from PySide6.QtWebChannel import QWebChannel

# Import token manager for authentication
from token_manager import get_token, get_current_room, get_username, is_authenticated
import config

# ========== TRANSLATIONS ==========
TRANSLATIONS = {
    'en': {
        # Window
        'window_title': "3D Student Graph - Real-time Behavioral Monitoring",
        # Top bar
        'reconnect_btn': "🔄 Reconnect",
        'title_bar': "📊 Student Behavioral Monitor",
        'upgrade_required': "⚠️ Upgrade Required",
        'status_connected': "Connected",
        'status_disconnected': "Disconnected",
        'status_connecting': "Connecting...",
        'status_error': "Error: {msg}",
        'status_upgrade_required': "⚠️ Upgrade Required",
        'status_reconnecting': "🔄 Reconnecting...",
        'status_restarting': "🔄 Restarting WebView...",
        'status_restarted': "✅ WebView Restarted",
        'status_reloaded': "✅ Reloaded",
        'status_control_visible': "Control panel visible",
        'status_control_hidden': "Control panel hidden",
        'status_moved': "✅ Moved {name} to Q{question}",
        'status_not_authenticated': "Not authenticated. Please login.",
        # Bottom panel
        'avg_confusion': "📊 Class Average",
        'avg_confusion_label': "Avg Confusion",
        'student_label': "Student:",
        'move_to_label': "Move to:",
        'move_btn': "✈️ Move",
        'select_student': "👤 Select a student",
        'students_label': "📊 Students: {count} | Avg Confusion: {avg}%",
        # Status labels
        'needs_attention': "🔴 Needs attention",
        'monitoring': "🟡 Monitoring",
        'on_track': "🟢 On track",
        'confusion_format': "Confusion: {score}% - {status}",
        # Student info
        'student_info': "👤 {name} (Q{question})",
        # Buttons
        'show_panel': "📋 Show Control Panel",
        'hide_panel': "◀️ Hide Panel",
        'restart_view': "🔄 Restart View",
        'reload_view': "⟳ Reload",
        # Control panel
        'control_title': "🎮 Student Control Panel",
        'select_student_group': "Select Student",
        'move_to_question': "Move to Question",
        'move_student_btn': "✈️ Move Student",
        'statistics': "Statistics",
        'student_info_control': "📍 Current Question: {question}\n📊 Confusion: {score}% ({level})\n🎯 Status: {status}",
        'no_student': "No Student",
        'select_student_first': "Please select a student",
        'same_question': "Same Question",
        'already_on_question': "{name} is already on Question {question}",
        'distribution': "📊 Student Distribution:\n   Question 1: {q1} students\n   Question 2: {q2} students\n   Question 3: {q3} students\n   Total: {total} students\n   Avg Confusion: {avg:.1f}%",
        # Status indicators
        'indicator_connecting': "Connecting...",
        'indicator_connected': "Connected",
        'indicator_disconnected': "Disconnected",
        'indicator_subscription': "Subscription required - click Retry to try again",
        'indicator_not_authenticated': "Not authenticated",
        # Upgrade dialog
        'upgrade_title': "Subscription Required",
        'upgrade_message': "Teacher access requires a paid subscription.",
        'upgrade_info': "Your current plan (Free Plan) does not include teacher access to the behavioral monitoring dashboard.\n\nPlease upgrade your plan to access this feature.\n\nClick 'Retry' after upgrading to reconnect.",
        # Error
        'error_not_authenticated': "❌ ERROR: No valid token found!\nPlease login first through the main application.",
        'error_auth_title': "Authentication Error",
        'error_auth_message': "No valid authentication found.\nPlease login first through the main application.",
        # Combo items
        'q1': "Q1",
        'q2': "Q2",
        'q3': "Q3",
        'question_label': "Question {num}",
        # Tooltips
        'reconnect_tooltip': "Reconnect to server",
    },
    'ko': {
        # Window
        'window_title': "3D 학생 그래프 - 실시간 행동 모니터링",
        # Top bar
        'reconnect_btn': "🔄 재연결",
        'title_bar': "📊 학생 행동 모니터",
        'upgrade_required': "⚠️ 업그레이드 필요",
        'status_connected': "연결됨",
        'status_disconnected': "연결 끊김",
        'status_connecting': "연결 중...",
        'status_error': "오류: {msg}",
        'status_upgrade_required': "⚠️ 업그레이드 필요",
        'status_reconnecting': "🔄 재연결 중...",
        'status_restarting': "🔄 WebView 재시작 중...",
        'status_restarted': "✅ WebView 재시작됨",
        'status_reloaded': "✅ 새로고침됨",
        'status_control_visible': "제어 패널 표시 중",
        'status_control_hidden': "제어 패널 숨김",
        'status_moved': "✅ {name}을(를) Q{question}으로 이동함",
        'status_not_authenticated': "인증되지 않음. 로그인하세요.",
        # Bottom panel
        'avg_confusion': "📊 학급 평균",
        'avg_confusion_label': "평균 혼란도",
        'student_label': "학생:",
        'move_to_label': "이동 대상:",
        'move_btn': "✈️ 이동",
        'select_student': "👤 학생 선택",
        'students_label': "📊 학생: {count}명 | 평균 혼란도: {avg}%",
        # Status labels
        'needs_attention': "🔴 주의 필요",
        'monitoring': "🟡 모니터링 중",
        'on_track': "🟢 정상",
        'confusion_format': "혼란도: {score}% - {status}",
        # Student info
        'student_info': "👤 {name} (Q{question})",
        # Buttons
        'show_panel': "📋 제어 패널 표시",
        'hide_panel': "◀️ 패널 숨기기",
        'restart_view': "🔄 보기 재시작",
        'reload_view': "⟳ 새로고침",
        # Control panel
        'control_title': "🎮 학생 제어 패널",
        'select_student_group': "학생 선택",
        'move_to_question': "질문으로 이동",
        'move_student_btn': "✈️ 학생 이동",
        'statistics': "통계",
        'student_info_control': "📍 현재 질문: {question}\n📊 혼란도: {score}% ({level})\n🎯 상태: {status}",
        'no_student': "학생 없음",
        'select_student_first': "학생을 선택하세요",
        'same_question': "같은 질문",
        'already_on_question': "{name}은(는) 이미 질문 {question}에 있습니다",
        'distribution': "📊 학생 분포:\n   질문 1: {q1}명\n   질문 2: {q2}명\n   질문 3: {q3}명\n   총계: {total}명\n   평균 혼란도: {avg:.1f}%",
        # Status indicators
        'indicator_connecting': "연결 중...",
        'indicator_connected': "연결됨",
        'indicator_disconnected': "연결 끊김",
        'indicator_subscription': "구독 필요 - 재시도를 클릭하여 다시 시도하세요",
        'indicator_not_authenticated': "인증되지 않음",
        # Upgrade dialog
        'upgrade_title': "구독 필요",
        'upgrade_message': "교사 접근 권한은 유료 구독이 필요합니다.",
        'upgrade_info': "현재 요금제(무료 요금제)는 행동 모니터링 대시보드에 대한 교사 접근을 포함하지 않습니다.\n\n이 기능에 접근하려면 요금제를 업그레이드하세요.\n\n업그레이드 후 '재시도'를 클릭하여 다시 연결하세요.",
        # Error
        'error_not_authenticated': "❌ 오류: 유효한 토큰이 없습니다!\n메인 애플리케이션을 통해 먼저 로그인하세요.",
        'error_auth_title': "인증 오류",
        'error_auth_message': "유효한 인증 정보가 없습니다.\n메인 애플리케이션을 통해 먼저 로그인하세요.",
        # Combo items
        'q1': "Q1",
        'q2': "Q2",
        'q3': "Q3",
        'question_label': "질문 {num}",
        # Tooltips
        'reconnect_tooltip': "서버에 재연결",
    }
}


# ============ HELPER: TRANSLATION UTILITY ============
def get_translation(lang, key, **kwargs):
    """Get translated text with formatting."""
    text = TRANSLATIONS.get(lang, TRANSLATIONS['en']).get(key, key)
    if kwargs:
        return text.format(**kwargs)
    return text


# ============================================================================
# Avatar Cache Manager
# ============================================================================

class AvatarCache:
    """Manage downloading and caching of user avatars from the Go server."""
    
    def __init__(self, cache_dir="avatar_cache", server_url=None, max_size_mb=100):
        self.cache_dir = cache_dir
        self.server_url = server_url or getattr(config, 'API_BASE_URL', 'https://localhost:8443')
        self.max_size_mb = max_size_mb
        self._ensure_cache_dir()
        self._cache = {}  # username -> data_url
        self._ensure_cache_size()
    
    def _ensure_cache_dir(self):
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
    
    def _ensure_cache_size(self):
        """Delete oldest files if cache exceeds maximum size."""
        total_size = 0
        files = []
        for f in os.listdir(self.cache_dir):
            path = os.path.join(self.cache_dir, f)
            if os.path.isfile(path):
                size = os.path.getsize(path)
                total_size += size
                files.append((path, size, os.path.getmtime(path)))
        if total_size > self.max_size_mb * 1024 * 1024:
            files.sort(key=lambda x: x[2])
            while total_size > self.max_size_mb * 1024 * 1024 and files:
                path, size, _ = files.pop(0)
                os.remove(path)
                total_size -= size
                print(f"🗑️ Removed old cache file: {os.path.basename(path)}")
    
    def get_avatar_data_url(self, username, size=128):
        """Get avatar data URL for a user. Downloads and caches if missing."""
        if username in self._cache:
            return self._cache[username]
        
        cache_file = os.path.join(self.cache_dir, f"{username}_{size}.png")
        if os.path.exists(cache_file):
            with open(cache_file, "rb") as f:
                data = f.read()
            data_url = f"data:image/png;base64,{base64.b64encode(data).decode('utf-8')}"
            self._cache[username] = data_url
            return data_url
        
        try:
            url = f"{self.server_url}/profile/{username}/{size}x{size}"
            response = requests.get(url, verify=False, timeout=5)
            if response.status_code == 200:
                with open(cache_file, "wb") as f:
                    f.write(response.content)
                data_url = f"data:image/png;base64,{base64.b64encode(response.content).decode('utf-8')}"
                self._cache[username] = data_url
                return data_url
            else:
                print(f"Failed to download avatar for {username}: HTTP {response.status_code}")
        except Exception as e:
            print(f"Error downloading avatar for {username}: {e}")
        
        return None
    
    def clear_cache(self):
        """Clear the in-memory cache (files remain)."""
        self._cache.clear()


# ============================================================================
# JavaScript Bridge - For communication between Python and JS
# ============================================================================

class JSBridge(QObject):
    """Bridge for Python to call JavaScript functions"""
    
    def __init__(self, web_view):
        super().__init__()
        self.web_view = web_view
    
    @Slot(str)
    def update_students(self, data_json):
        """Call JavaScript function to update students without reload"""
        js_code = f"""
            if (typeof window.updateStudents === 'function') {{
                window.updateStudents({data_json});
            }} else {{
                console.warn('updateStudents function not ready yet');
            }}
        """
        self.web_view.page().runJavaScript(js_code)
    
    @Slot(float, int)
    def update_average(self, avg, count):
        """Update average display without reload"""
        js_code = f"""
            if (typeof window.updateAverage === 'function') {{
                window.updateAverage({avg}, {count});
            }}
        """
        self.web_view.page().runJavaScript(js_code)


# ============================================================================
# Circular Progress Bar (for confusion display)
# ============================================================================

class CircularProgressBar(QWidget):
    """Custom circular progress bar with gradient color based on value"""

    def __init__(self, title="", parent=None):
        super().__init__(parent)
        self._parent = parent
        self.title = title
        self.value = 0
        self.max_value = 100
        self.setFixedSize(100, 110)

    def _get_lang(self):
        parent = self._parent
        while parent:
            if hasattr(parent, 'current_language'):
                return parent.current_language
            parent = parent.parent()
        return 'en'

    def tr(self, key, **kwargs):
        lang = self._get_lang()
        return get_translation(lang, key, **kwargs)

    def setValue(self, value):
        self.value = max(0, min(100, value))
        self.update()

    def get_gradient_colors(self, value):
        if value <= 33:
            ratio = value / 33.0
            r = int(59 * ratio)
            g = int(130 + (185 - 130) * ratio)
            b = int(219 + (16 - 219) * ratio)
        elif value <= 66:
            ratio = (value - 33) / 33.0
            r = int(59 + (245 - 59) * ratio)
            g = int(185 + (158 - 185) * ratio)
            b = int(16 + (11 - 16) * ratio)
        else:
            ratio = (value - 66) / 34.0
            r = int(245 + (239 - 245) * ratio)
            g = int(158 + (68 - 158) * ratio)
            b = int(11 + (68 - 11) * ratio)
        return QColor(r, g, b), QColor(max(0, r - 30), max(0, g - 30), max(0, b - 30))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        rect = self.rect()
        size = min(rect.width(), rect.height())
        width = size - 30
        if width <= 0:
            width = 10

        x = (rect.width() - width) // 2
        y = (rect.height() - width) // 2 - 15

        if size < 100:
            title_font_size = 8
            value_font_size = 14
            pen_width = 6
        elif size < 150:
            title_font_size = 9
            value_font_size = 18
            pen_width = 8
        else:
            title_font_size = 10
            value_font_size = 24
            pen_width = 12

        pen = QPen()
        pen.setWidth(pen_width)
        pen.setColor(QColor(50, 50, 70))
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawEllipse(x, y, width, width)

        color1, color2 = self.get_gradient_colors(self.value)
        gradient = QLinearGradient(x, y, x + width, y + width)
        gradient.setColorAt(0, color1)
        gradient.setColorAt(1, color2)
        pen.setBrush(gradient)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)

        angle = int(360 * self.value / self.max_value)
        painter.drawArc(x, y, width, width, 90 * 16, -angle * 16)

        painter.setPen(QColor(255, 255, 255))
        font = QFont("Arial", value_font_size, QFont.Weight.Bold)
        painter.setFont(font)
        text = f"{int(self.value)}%"
        text_rect = painter.boundingRect(rect, Qt.AlignmentFlag.AlignCenter, text)
        text_rect.moveCenter(rect.center())
        text_rect.moveTop(text_rect.top() - 10)
        painter.drawText(text_rect, text)

        painter.setPen(QColor(180, 180, 200))
        title_font = QFont("Arial", title_font_size)
        painter.setFont(title_font)
        title_rect = painter.boundingRect(rect, Qt.AlignmentFlag.AlignCenter, self.title)
        title_rect.moveCenter(rect.center())
        title_rect.moveTop(text_rect.bottom() + 5)
        painter.drawText(title_rect, self.title)

        painter.end()


# ============================================================================
# WebSocket Client for Real-time Data
# ============================================================================

class BehavioralWebSocketClient(QObject):
    state_updated = Signal(dict)
    connection_status = Signal(str, str)  # status, message
    room_average_updated = Signal(float, int)
    subscription_error = Signal(str)  # specific signal for subscription errors
    
    def __init__(self):
        super().__init__()
        self.websocket = None
        self.running = False
        self.thread = None
        self.loop = None
        self.room_id = get_current_room() or 'room1'
        self.username = get_username() or 'teacher_viewer'
        self.token = get_token() or ''
        self.ssl_context = None
        self._closing = False
        self._stop_event = threading.Event()
        self.students_data = {}
        self._last_average = 0
        self._last_count = 0
        self._connection_attempts = 0
        self._max_connection_attempts = 5
        self._is_connected = False
        self._subscription_blocked = False  # Flag to prevent auto-reconnect on subscription errors
        
    def start(self):
        if self.running:
            return
        self.running = True
        self._closing = False
        self._stop_event.clear()
        self._subscription_blocked = False
        self._connection_attempts = 0
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        print(f"👁️ Behavioral WebSocket Client started for room {self.room_id}")
    
    def _run(self):
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self._connect_and_listen())
    
    async def _connect_and_listen(self):
        while not self._stop_event.is_set() and not self._closing:
            # If subscription blocked, stop auto-reconnecting
            if self._subscription_blocked:
                await asyncio.sleep(1)
                continue
                
            try:
                connected = await self._connect()
                if connected and self.websocket:
                    self._is_connected = True
                    await self._listen()
                else:
                    # Wait before retrying
                    await asyncio.sleep(3)
            except Exception as e:
                print(f"❌ WebSocket error: {e}")
                if not self._closing and not self._stop_event.is_set() and not self._subscription_blocked:
                    await asyncio.sleep(3)
    
    async def _connect(self):
        self._connection_attempts += 1
        server_host = config.BEHAVIORAL_SERVER_IP if hasattr(config, 'BEHAVIORAL_SERVER_IP') else getattr(config, 'SERVER_IP', 'localhost')
        server_port = config.BEHAVIORAL_SERVER_PORT if hasattr(config, 'BEHAVIORAL_SERVER_PORT') else 5023
        uri = f"wss://{server_host}:{server_port}"
        
        try:
            self.ssl_context = ssl.create_default_context()
            self.ssl_context.check_hostname = False
            self.ssl_context.verify_mode = ssl.CERT_NONE
            
            print(f"🔌 Connecting to {uri} as teacher...")
            self.websocket = await websockets.connect(
                uri, ssl=self.ssl_context, ping_interval=20, ping_timeout=10
            )
            
            auth_msg = {
                "type": "teacher",
                "token": self.token,
                "room_id": self.room_id,
            }
            await self.websocket.send(json.dumps(auth_msg))
            
            response = await asyncio.wait_for(self.websocket.recv(), timeout=10)
            resp_data = json.loads(response)
            
            # Check if we got a connection error (e.g., subscription rejection)
            if "error" in resp_data or (resp_data.get("status") != "connected" and "message" in resp_data):
                error_msg = resp_data.get("message") or resp_data.get("error") or "Unknown error"
                print(f"❌ Authentication failed: {error_msg}")
                
                # Check if this is a subscription error
                if self._is_subscription_error(error_msg):
                    self._subscription_blocked = True
                    self.subscription_error.emit(error_msg)
                    self.connection_status.emit("subscription_error", error_msg)
                else:
                    self.connection_status.emit("error", error_msg)
                    
                await self.websocket.close()
                self.websocket = None
                return False
            
            if resp_data.get("status") == "connected":
                print(f"✅ Connected to server as teacher! Room: {self.room_id}")
                self._connection_attempts = 0
                self._is_connected = True
                self._subscription_blocked = False
                self.connection_status.emit("connected", f"Connected to room {self.room_id}")
                return True
            else:
                error_msg = resp_data.get("error", "Unknown error")
                print(f"❌ Authentication failed: {error_msg}")
                self.connection_status.emit("error", error_msg)
                await self.websocket.close()
                self.websocket = None
                return False
                
        except websockets.exceptions.ConnectionClosed as e:
            # Check if this was a close with a reason (subscription rejection)
            error_msg = str(e)
            if "1008" in error_msg or "Subscription" in error_msg or "Free Plan" in error_msg:
                if self._is_subscription_error(error_msg):
                    self._subscription_blocked = True
                    self.subscription_error.emit("Subscription upgrade required")
                    self.connection_status.emit("subscription_error", "Subscription upgrade required")
                    return False
            
            # Silent close - just log it
            print(f"Connection closed")
            self.connection_status.emit("disconnected", "")
            if self.websocket:
                await self.websocket.close()
                self.websocket = None
            return False
        except Exception as e:
            error_msg = str(e)
            print(f"Connection failed")
            self.connection_status.emit("error", error_msg)
            if self.websocket:
                await self.websocket.close()
                self.websocket = None
            return False
    
    def _is_subscription_error(self, error_msg):
        """Check if error message is related to subscription"""
        keywords = ["subscription", "upgrade", "plan", "Free Plan", "paid", "premium"]
        return any(keyword in error_msg.lower() for keyword in keywords)
    
    async def _listen(self):
        try:
            async for message in self.websocket:
                if self._stop_event.is_set() or self._closing:
                    break
                try:
                    data = json.loads(message)
                    msg_type = data.get("type")
                    
                    if msg_type == "initial_state":
                        students_list = data.get("students", [])
                        self.students_data = {}
                        for s in students_list:
                            name = s.get("student")
                            if name:
                                self.students_data[name] = s
                        self.state_updated.emit(self.students_data)
                        self._update_average()
                        
                    elif msg_type == "student_summary":
                        student_name = data.get("student")
                        summary = data.get("summary", {})
                        if student_name:
                            self.students_data[student_name] = summary
                            self.state_updated.emit(self.students_data)
                            self._update_average()
                            
                    elif msg_type == "room_average":
                        avg = data.get("average_confusion", 0)
                        count = data.get("students_count", 0)
                        self.room_average_updated.emit(avg, count)
                    
                    elif msg_type == "session_ended":
                        student_name = data.get("student")
                        result = data.get("result", {})
                        question_num = result.get("question", "?")
                        confusion_score = result.get("confusion_score", 0)
                        print(f"📊 Session ended for {student_name}: Question {question_num} -> Confusion {confusion_score}%")
                        
                    elif msg_type == "student_connected" or msg_type == "student_disconnected":
                        print(f"ℹ️ {msg_type}: {data.get('student')}")
                        
                    elif msg_type == "confusion_update":
                        student_name = data.get("student")
                        question = data.get("question", 0)
                        score = data.get("score", 0)
                        level = data.get("level", "unknown")
                        print(f"🔄 REAL-TIME: {student_name} Q{question}: {score}% ({level})")
                        
                    else:
                        print(f"⚠️ Unknown message type: {msg_type}")
                        
                except json.JSONDecodeError:
                    print(f"⚠️ Received non-JSON message: {message[:100]}")
        except websockets.exceptions.ConnectionClosed:
            # Silent disconnect - no message
            self._is_connected = False
            self.connection_status.emit("disconnected", "")
        except Exception as e:
            print(f"Listen error: {e}")
            self._is_connected = False
            self.connection_status.emit("error", str(e))
    
    def _update_average(self):
        if not self.students_data:
            return
        total = 0
        count = len(self.students_data)
        for s in self.students_data.values():
            total += s.get("average_confusion", 0)
        avg = total / count if count > 0 else 0
        self.room_average_updated.emit(avg, count)
    
    async def send_manual_move(self, student_id: int, target_question: int):
        if not self.websocket:
            return
        try:
            message = {
                "type": "manual_move",
                "student_id": student_id,
                "target_question": target_question
            }
            await self.websocket.send(json.dumps(message))
        except Exception as e:
            print(f"❌ Failed to send manual move: {e}")
    
    def retry_connection(self):
        """Manually retry connection (called from UI)"""
        # Clear the blocked flag and reconnect
        self._subscription_blocked = False
        self._closing = False
        self._stop_event.clear()
        self._is_connected = False
        print("🔄 Retry connection requested...")
        # If thread is alive, just start again
        if not self.running or not self.thread or not self.thread.is_alive():
            self.running = True
            self.thread = threading.Thread(target=self._run, daemon=True)
            self.thread.start()
        # Otherwise, the reconnect loop will handle it
    
    def stop(self):
        self._stop_event.set()
        self._closing = True
        self.running = False
        self._is_connected = False
        if self.websocket:
            try:
                asyncio.run_coroutine_threadsafe(self._close_websocket(), self.loop).result(timeout=2)
            except:
                pass
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=3)
        print("👁️ WebSocket client stopped")
    
    async def _close_websocket(self):
        if self.websocket:
            try:
                await self.websocket.close()
            except:
                pass
            self.websocket = None


# ============================================================================
# Control Panel (for manual student movement) - Full version (overlay)
# ============================================================================

class ControlPanel(QWidget):
    move_student_requested = Signal(int, int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._parent = parent
        self.students = []
        self.setup_ui()
        
    def _get_lang(self):
        parent = self._parent
        while parent:
            if hasattr(parent, 'current_language'):
                return parent.current_language
            parent = parent.parent()
        return 'en'

    def tr(self, key, **kwargs):
        lang = self._get_lang()
        return get_translation(lang, key, **kwargs)
        
    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                background-color: #2a2a3e;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background-color: #3b82f6;
                border-radius: 5px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #60a5fa;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
        """)
        
        self.scroll_content = QWidget()
        self.scroll_content.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(self.scroll_content)
        content_layout.setSpacing(15)
        content_layout.setContentsMargins(15, 15, 15, 15)
        
        title = QLabel(self.tr('control_title'))
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #ffd700; margin-bottom: 10px;")
        content_layout.addWidget(title)
        
        student_group = QGroupBox(self.tr('select_student_group'))
        student_group.setStyleSheet("""
            QGroupBox {
                border: 1px solid #333355;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 8px;
                font-weight: bold;
                color: #ffd700;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        student_layout = QVBoxLayout(student_group)
        
        self.student_combo = QComboBox()
        self.student_combo.setStyleSheet("""
            QComboBox {
                background-color: #2a2a3e;
                border: 1px solid #444466;
                border-radius: 4px;
                padding: 8px;
                color: white;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #ffd700;
                margin-right: 5px;
            }
            QComboBox QAbstractItemView {
                background-color: #2a2a3e;
                color: white;
                selection-background-color: #3b82f6;
            }
        """)
        student_layout.addWidget(self.student_combo)
        
        self.student_info = QLabel("👤 Select a student to see info")
        self.student_info.setStyleSheet("color: #aaa; font-size: 11px; padding: 8px; background-color: rgba(0,0,0,0.3); border-radius: 6px;")
        self.student_info.setWordWrap(True)
        student_layout.addWidget(self.student_info)
        
        content_layout.addWidget(student_group)
        
        question_group = QGroupBox(self.tr('move_to_question'))
        question_group.setStyleSheet("""
            QGroupBox {
                border: 1px solid #333355;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 8px;
                font-weight: bold;
                color: #ffd700;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        question_layout = QVBoxLayout(question_group)
        
        self.question_combo = QComboBox()
        self.question_combo.addItems([self.tr('q1'), self.tr('q2'), self.tr('q3')])
        self.question_combo.setCurrentIndex(1)
        self.question_combo.setStyleSheet("""
            QComboBox {
                background-color: #2a2a3e;
                border: 1px solid #444466;
                border-radius: 4px;
                padding: 8px;
                color: white;
            }
        """)
        question_layout.addWidget(self.question_combo)
        
        content_layout.addWidget(question_group)
        
        self.move_btn = QPushButton(self.tr('move_student_btn'))
        self.move_btn.setMinimumHeight(40)
        self.move_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                color: white;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #059669;
            }
            QPushButton:pressed {
                background-color: #047857;
            }
        """)
        self.move_btn.clicked.connect(self.on_move_clicked)
        content_layout.addWidget(self.move_btn)
        
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: #333355;")
        content_layout.addWidget(separator)
        
        stats_group = QGroupBox(self.tr('statistics'))
        stats_group.setStyleSheet("""
            QGroupBox {
                border: 1px solid #333355;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 8px;
                font-weight: bold;
                color: #ffd700;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        stats_layout = QVBoxLayout(stats_group)
        
        self.stats_label = QLabel("📊 Waiting for data...")
        self.stats_label.setStyleSheet("color: #ccc; font-size: 12px; padding: 5px;")
        self.stats_label.setWordWrap(True)
        stats_layout.addWidget(self.stats_label)
        
        content_layout.addWidget(stats_group)
        content_layout.addStretch()
        
        self.scroll_area.setWidget(self.scroll_content)
        main_layout.addWidget(self.scroll_area)
        
        self.student_combo.currentIndexChanged.connect(self.update_student_info)
    
    def update_ui_texts(self):
        """Update UI texts when language changes."""
        # Update title
        for i in range(self.scroll_content.layout().count()):
            item = self.scroll_content.layout().itemAt(i)
            if item and item.widget():
                widget = item.widget()
                if isinstance(widget, QLabel) and "🎮" in widget.text():
                    widget.setText(self.tr('control_title'))
                elif isinstance(widget, QGroupBox):
                    if "Select Student" in widget.title() or "학생 선택" in widget.title():
                        widget.setTitle(self.tr('select_student_group'))
                    elif "Move to Question" in widget.title() or "질문으로 이동" in widget.title():
                        widget.setTitle(self.tr('move_to_question'))
                    elif "Statistics" in widget.title() or "통계" in widget.title():
                        widget.setTitle(self.tr('statistics'))
        
        # Update buttons
        self.move_btn.setText(self.tr('move_student_btn'))
        
        # Update combo items
        self.question_combo.setItemText(0, self.tr('q1'))
        self.question_combo.setItemText(1, self.tr('q2'))
        self.question_combo.setItemText(2, self.tr('q3'))
        
        # Update student info
        self.update_student_info()
    
    def update_students(self, students_data: dict):
        self.students = []
        for name, data in students_data.items():
            confusion = data.get("average_confusion", 0)
            current_q = data.get("current_question", 1)
            self.students.append({
                "name": name,
                "current_question": current_q,
                "confusion_score": confusion
            })
        
        self.student_combo.clear()
        for i, student in enumerate(self.students):
            confusion = student.get("confusion_score", 0)
            confusion_indicator = "🔴" if confusion >= 70 else "🟡" if confusion >= 40 else "🟢"
            self.student_combo.addItem(f"{student['name']} {confusion_indicator} ({confusion}%)", i)
        
        if self.students:
            counts = {1: 0, 2: 0, 3: 0}
            total_confusion = 0
            for student in self.students:
                q = student.get("current_question", 1)
                if q in counts:
                    counts[q] += 1
                total_confusion += student.get("confusion_score", 0)
            avg_confusion = total_confusion / len(self.students) if self.students else 0
            
            stats_text = self.tr('distribution',
                q1=counts[1], q2=counts[2], q3=counts[3],
                total=len(self.students), avg=avg_confusion)
            self.stats_label.setText(stats_text)
    
    def update_student_info(self):
        student_id = self.student_combo.currentData()
        if student_id is not None and student_id < len(self.students):
            student = self.students[student_id]
            confusion = student.get("confusion_score", 0)
            if confusion >= 70:
                level = "Severe"
                status = self.tr('needs_attention')
            elif confusion >= 40:
                level = "High"
                status = self.tr('monitoring')
            elif confusion >= 15:
                level = "Moderate"
                status = self.tr('on_track')
            else:
                level = "Low"
                status = self.tr('on_track')
            
            self.student_info.setText(self.tr('student_info_control',
                question=student.get('current_question', 1),
                score=confusion,
                level=level,
                status=status))
    
    def on_move_clicked(self):
        student_id = self.student_combo.currentData()
        if student_id is None or student_id >= len(self.students):
            QMessageBox.warning(self, self.tr('no_student'), self.tr('select_student_first'))
            return
        
        target_question = self.question_combo.currentIndex() + 1
        student = self.students[student_id]
        current_question = student.get("current_question", 1)
        
        if current_question == target_question:
            QMessageBox.information(self, self.tr('same_question'), 
                self.tr('already_on_question', name=student['name'], question=target_question))
            return
        
        self.move_student_requested.emit(student_id, target_question)


# ============================================================================
# Main Window with 3D Visualization - Vertical Layout
# ============================================================================

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_language = 'en'
        self.setWindowTitle(self.tr('window_title'))
        self.setMinimumSize(1280, 800)
        
        # Set light gradient background for Qt window
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #f0f2f5, stop:1 #e2e8f0);
            }
            QStatusBar {
                background-color: rgba(255,255,255,0.8);
                color: #4a5568;
            }
        """)
        
        self.avatar_cache = AvatarCache()
        self._subscription_blocked = False
        self._show_upgrade_dialog_on_retry = False
        
        self.ws_client = BehavioralWebSocketClient()
        self.ws_client.state_updated.connect(self.on_state_update)
        self.ws_client.connection_status.connect(self.on_connection_status)
        self.ws_client.room_average_updated.connect(self.on_room_average)
        self.ws_client.subscription_error.connect(self.on_subscription_error)
        
        self.web_view = QWebEngineView()
        self.channel = QWebChannel()
        self.web_view.page().setWebChannel(self.channel)
        
        # Light background for webview
        self.web_view.page().setBackgroundColor(QColor(240, 242, 245))
        
        settings = self.web_view.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
        
        self.js_bridge = JSBridge(self.web_view)
        self.channel.registerObject("jsbridge", self.js_bridge)
        
        script_dir = os.path.dirname(os.path.abspath(__file__))
        user_image_path = os.path.join(script_dir, "user.png")
        self.image_data_url = self.get_image_data_url(user_image_path)
        
        # Store for student positions persistence
        self._student_positions = {}
        self.current_students = {}
        self._groups = [
            {"id": 0, "name": "Question 1", "color": "#3b82f6", "center": {"x": -6.0, "y": 0.0, "z": 0.0}, "radius": 2.5, "number": 1},
            {"id": 1, "name": "Question 2", "color": "#ef4444", "center": {"x": 0.0, "y": 0.0, "z": 0.0}, "radius": 2.5, "number": 2},
            {"id": 2, "name": "Question 3", "color": "#10b981", "center": {"x": 6.0, "y": 0.0, "z": 0.0}, "radius": 2.5, "number": 3}
        ]
        
        # ============================================================
        # MAIN VERTICAL LAYOUT: WebView (80%) + Bottom Panel (20%)
        # ============================================================
        central_widget = QWidget()
        central_widget.setStyleSheet("background: transparent;")
        self.setCentralWidget(central_widget)
        
        # Main vertical layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # ============================================================
        # TOP BAR (thin)
        # ============================================================
        top_bar = QWidget()
        top_bar.setStyleSheet("background: transparent;")
        top_bar.setFixedHeight(40)
        top_bar_layout = QHBoxLayout(top_bar)
        top_bar_layout.setContentsMargins(10, 5, 10, 5)
        
        # LEFT: Reconnect button + status
        left_widget = QWidget()
        left_layout = QHBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(8)
        
        self.retry_btn = QPushButton(self.tr('reconnect_btn'))
        self.retry_btn.setFixedSize(100, 28)
        self.retry_btn.setToolTip(self.tr('reconnect_tooltip'))
        self.retry_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                border: none;
                border-radius: 6px;
                color: white;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2563eb;
            }
            QPushButton:pressed {
                background-color: #1d4ed8;
            }
        """)
        self.retry_btn.clicked.connect(self.on_retry_clicked)
        left_layout.addWidget(self.retry_btn)
        
        self.status_indicator = QLabel("●")
        self.status_indicator.setStyleSheet("color: #f59e0b; font-size: 14px;")
        self.status_indicator.setToolTip(self.tr('indicator_connecting'))
        left_layout.addWidget(self.status_indicator)
        
        top_bar_layout.addWidget(left_widget)
        
        # CENTER: Title
        self.title_label = QLabel(self.tr('title_bar'))
        self.title_label.setStyleSheet("color: #2d3748; font-size: 13px; font-weight: bold;")
        top_bar_layout.addWidget(self.title_label)
        
        # Language toggle button
        self.lang_btn = QPushButton("한국어")
        self.lang_btn.setFixedSize(60, 28)
        self.lang_btn.setCursor(Qt.PointingHandCursor)
        self.lang_btn.setStyleSheet("""
            QPushButton {
                background: rgba(59, 130, 246, 0.15);
                color: #3b82f6;
                border: 1px solid rgba(59, 130, 246, 0.3);
                border-radius: 6px;
                font-size: 10px;
                font-weight: 600;
                padding: 0 6px;
            }
            QPushButton:hover {
                background: rgba(59, 130, 246, 0.25);
            }
        """)
        self.lang_btn.clicked.connect(self.toggle_language)
        top_bar_layout.addWidget(self.lang_btn)
        
        # RIGHT: Upgrade label (hidden by default)
        self.upgrade_label = QLabel(self.tr('upgrade_required'))
        self.upgrade_label.setStyleSheet("""
            color: #ef4444;
            font-size: 11px;
            font-weight: bold;
            background-color: rgba(239, 68, 68, 0.1);
            padding: 3px 12px;
            border-radius: 12px;
            border: 1px solid #ef4444;
        """)
        self.upgrade_label.setVisible(False)
        top_bar_layout.addWidget(self.upgrade_label)
        
        top_bar_layout.addStretch()
        
        main_layout.addWidget(top_bar)
        
        # ============================================================
        # WEBVIEW (80%)
        # ============================================================
        self.web_view.setStyleSheet("background: transparent;")
        main_layout.addWidget(self.web_view, 8)  # 8 parts out of 10 (80%)
        
        # ============================================================
        # BOTTOM PANEL (20%) - Dashboard + Controls
        # ============================================================
        bottom_panel = QWidget()
        bottom_panel.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #f7fafc);
                border-top: 1px solid #e2e8f0;
            }
        """)
        bottom_panel.setFixedHeight(150)  # Fixed height for 20%
        
        bottom_layout = QHBoxLayout(bottom_panel)
        bottom_layout.setContentsMargins(20, 10, 20, 10)
        bottom_layout.setSpacing(20)
        
        # --- LEFT: Confusion Meter ---
        confusion_widget = QWidget()
        confusion_widget.setFixedWidth(200)
        confusion_layout = QVBoxLayout(confusion_widget)
        confusion_layout.setContentsMargins(0, 0, 0, 0)
        confusion_layout.setSpacing(5)
        
        self.confusion_label = QLabel(self.tr('avg_confusion'))
        self.confusion_label.setStyleSheet("color: #2d3748; font-size: 12px; font-weight: bold;")
        confusion_layout.addWidget(self.confusion_label)
        
        self.confusion_bar = CircularProgressBar(self.tr('avg_confusion_label'))
        self.confusion_bar.setFixedSize(100, 100)
        confusion_layout.addWidget(self.confusion_bar, alignment=Qt.AlignmentFlag.AlignCenter)
        
        bottom_layout.addWidget(confusion_widget)
        
        # --- CENTER: Student Controls ---
        controls_widget = QWidget()
        controls_layout = QVBoxLayout(controls_widget)
        controls_layout.setContentsMargins(0, 0, 0, 0)
        controls_layout.setSpacing(8)
        
        # Student selection row
        student_row = QHBoxLayout()
        student_row.setSpacing(10)
        
        student_row.addWidget(QLabel(self.tr('student_label'), styleSheet="color: #4a5568; font-size: 11px; font-weight: bold;"))
        
        self.student_combo = QComboBox()
        self.student_combo.setStyleSheet("""
            QComboBox {
                background-color: white;
                border: 1px solid #e2e8f0;
                border-radius: 4px;
                padding: 4px 8px;
                color: #2d3748;
                font-size: 11px;
                min-width: 120px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 4px solid #4a5568;
                margin-right: 5px;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                color: #2d3748;
                selection-background-color: #bee3f8;
            }
        """)
        self.student_combo.currentIndexChanged.connect(self.on_student_selected)
        student_row.addWidget(self.student_combo)
        
        student_row.addWidget(QLabel(self.tr('move_to_label'), styleSheet="color: #4a5568; font-size: 11px; font-weight: bold;"))
        
        self.question_combo = QComboBox()
        self.question_combo.addItems([self.tr('q1'), self.tr('q2'), self.tr('q3')])
        self.question_combo.setStyleSheet("""
            QComboBox {
                background-color: white;
                border: 1px solid #e2e8f0;
                border-radius: 4px;
                padding: 4px 8px;
                color: #2d3748;
                font-size: 11px;
                min-width: 60px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 4px solid #4a5568;
                margin-right: 5px;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                color: #2d3748;
                selection-background-color: #bee3f8;
            }
        """)
        student_row.addWidget(self.question_combo)
        
        self.move_btn = QPushButton(self.tr('move_btn'))
        self.move_btn.setFixedSize(70, 28)
        self.move_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                border: none;
                border-radius: 4px;
                color: white;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #059669;
            }
            QPushButton:pressed {
                background-color: #047857;
            }
            QPushButton:disabled {
                background-color: #a0aec0;
            }
        """)
        self.move_btn.clicked.connect(self.on_move_clicked)
        self.move_btn.setEnabled(False)
        student_row.addWidget(self.move_btn)
        
        student_row.addStretch()
        controls_layout.addLayout(student_row)
        
        # Student info row
        info_row = QHBoxLayout()
        info_row.setSpacing(15)
        
        self.student_info_label = QLabel(self.tr('select_student'))
        self.student_info_label.setStyleSheet("color: #4a5568; font-size: 11px;")
        info_row.addWidget(self.student_info_label)
        
        self.student_status_label = QLabel("")
        self.student_status_label.setStyleSheet("color: #4a5568; font-size: 11px;")
        info_row.addWidget(self.student_status_label)
        
        info_row.addStretch()
        controls_layout.addLayout(info_row)
        
        # Stats row
        stats_row = QHBoxLayout()
        stats_row.setSpacing(20)
        
        self.stats_label = QLabel(self.tr('students_label', count=0, avg=0))
        self.stats_label.setStyleSheet("color: #718096; font-size: 11px;")
        stats_row.addWidget(self.stats_label)
        
        stats_row.addStretch()
        controls_layout.addLayout(stats_row)
        
        bottom_layout.addWidget(controls_widget, 1)
        
        # --- RIGHT: Quick Action Buttons ---
        action_widget = QWidget()
        action_widget.setFixedWidth(180)
        action_layout = QVBoxLayout(action_widget)
        action_layout.setContentsMargins(0, 0, 0, 0)
        action_layout.setSpacing(5)
        
        # Panel toggle button
        self.toggle_panel_btn = QPushButton(self.tr('show_panel'))
        self.toggle_panel_btn.setFixedHeight(28)
        self.toggle_panel_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                border: none;
                border-radius: 4px;
                color: white;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2563eb;
            }
        """)
        self.toggle_panel_btn.clicked.connect(self.toggle_control_panel)
        action_layout.addWidget(self.toggle_panel_btn)
        
        # Restart WebView button
        self.restart_btn = QPushButton(self.tr('restart_view'))
        self.restart_btn.setFixedHeight(28)
        self.restart_btn.setStyleSheet("""
            QPushButton {
                background-color: #8b5cf6;
                border: none;
                border-radius: 4px;
                color: white;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #7c3aed;
            }
        """)
        self.restart_btn.clicked.connect(self.restart_webview)
        action_layout.addWidget(self.restart_btn)
        
        # Reload button
        self.reload_btn = QPushButton(self.tr('reload_view'))
        self.reload_btn.setFixedHeight(28)
        self.reload_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                border: none;
                border-radius: 4px;
                color: white;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #059669;
            }
        """)
        self.reload_btn.clicked.connect(self.reload_webview)
        action_layout.addWidget(self.reload_btn)
        
        bottom_layout.addWidget(action_widget)
        
        main_layout.addWidget(bottom_panel, 2)  # 2 parts out of 10 (20%)
        
        # ============================================================
        # CONTROL PANEL (overlay, hidden by default)
        # ============================================================
        self.control_panel = ControlPanel(self)
        self.control_panel.setFixedWidth(320)
        self.control_panel.setVisible(False)
        self.control_panel.move_student_requested.connect(self.on_manual_move_requested)
        
        # Add control panel as overlay (floating widget)
        self.control_panel.setParent(central_widget)
        self.control_panel.move(20, 60)  # Position it
        self.control_panel.raise_()
        
        # ============================================================
        # CREATE STATUS BAR
        # ============================================================
        self.create_status_bar()
        
        # ============================================================
        # LOAD HTML
        # ============================================================
        html = self.create_html()
        self.web_view.setHtml(html, QUrl("about:blank"))
        
        # ============================================================
        # START WEBSOCKET
        # ============================================================
        if is_authenticated():
            self.ws_client.start()
        else:
            print("❌ Not authenticated. Please login first.")
            self.status_label.setText(self.tr('status_not_authenticated'))
            self.status_indicator.setStyleSheet("color: #ef4444; font-size: 16px;")
            self.status_indicator.setToolTip(self.tr('indicator_not_authenticated'))
    
    # ========== TRANSLATION ==========
    def tr(self, key, **kwargs):
        text = TRANSLATIONS[self.current_language].get(key, key)
        if kwargs:
            return text.format(**kwargs)
        return text
    
    def toggle_language(self):
        self.current_language = 'ko' if self.current_language == 'en' else 'en'
        self.lang_btn.setText("English" if self.current_language == 'ko' else "한국어")
        self.update_all_texts()
    
    def update_all_texts(self):
        """Update all UI texts when language changes."""
        # Window title
        self.setWindowTitle(self.tr('window_title'))
        
        # Top bar
        self.retry_btn.setText(self.tr('reconnect_btn'))
        self.retry_btn.setToolTip(self.tr('reconnect_tooltip'))
        self.title_label.setText(self.tr('title_bar'))
        self.upgrade_label.setText(self.tr('upgrade_required'))
        
        # Status indicator tooltip
        if self.ws_client._is_connected:
            self.status_indicator.setToolTip(self.tr('indicator_connected'))
        elif self._subscription_blocked:
            self.status_indicator.setToolTip(self.tr('indicator_subscription'))
        else:
            self.status_indicator.setToolTip(self.tr('indicator_connecting'))
        
        # Bottom panel
        self.confusion_label.setText(self.tr('avg_confusion'))
        
        # Update student combo items
        for i in range(self.student_combo.count()):
            # Keep the data but update display text
            student_id = self.student_combo.itemData(i)
            if student_id is not None and student_id < len(self.control_panel.students):
                student = self.control_panel.students[student_id]
                confusion = student.get("confusion_score", 0)
                indicator = "🔴" if confusion >= 70 else "🟡" if confusion >= 40 else "🟢"
                self.student_combo.setItemText(i, f"{indicator} {student['name']}")
        
        # Update question combo
        self.question_combo.setItemText(0, self.tr('q1'))
        self.question_combo.setItemText(1, self.tr('q2'))
        self.question_combo.setItemText(2, self.tr('q3'))
        
        self.move_btn.setText(self.tr('move_btn'))
        self.student_info_label.setText(self.tr('select_student'))
        
        # Update student info if a student is selected
        self.on_student_selected(self.student_combo.currentIndex())
        
        # Update stats
        if self.control_panel.students:
            total_confusion = sum(s.get("confusion_score", 0) for s in self.control_panel.students)
            avg = total_confusion / len(self.control_panel.students) if self.control_panel.students else 0
            self.stats_label.setText(self.tr('students_label', 
                count=len(self.control_panel.students), avg=avg))
        else:
            self.stats_label.setText(self.tr('students_label', count=0, avg=0))
        
        # Action buttons
        if self.control_panel.isVisible():
            self.toggle_panel_btn.setText(self.tr('hide_panel'))
        else:
            self.toggle_panel_btn.setText(self.tr('show_panel'))
        self.restart_btn.setText(self.tr('restart_view'))
        self.reload_btn.setText(self.tr('reload_view'))
        
        # Control panel
        self.control_panel.update_ui_texts()
        
        # Confusion bar title
        self.confusion_bar.title = self.tr('avg_confusion_label')
        self.confusion_bar.update()
    
    def create_status_bar(self):
        status_bar = QStatusBar()
        self.setStatusBar(status_bar)
        
        # Connection status
        self.status_label = QLabel(self.tr('status_connecting'))
        self.status_label.setStyleSheet("color: #4a5568; font-size: 11px; padding: 0 10px;")
        status_bar.addWidget(self.status_label)
        
        # Timestamp
        self.timestamp_label = QLabel("")
        self.timestamp_label.setStyleSheet("color: #a0aec0; font-size: 10px;")
        status_bar.addPermanentWidget(self.timestamp_label)
    
    # ================================================================
    # Event Handlers
    # ================================================================
    
    def on_connection_status(self, status, message):
        if status == "connected":
            self.status_label.setText(self.tr('status_connected'))
            self.status_indicator.setStyleSheet("color: #22c55e; font-size: 14px;")
            self.status_indicator.setToolTip(self.tr('indicator_connected'))
            self._subscription_blocked = False
            self.upgrade_label.setVisible(False)
            self._show_upgrade_dialog_on_retry = False
        elif status == "disconnected":
            self.status_label.setText(self.tr('status_disconnected'))
            self.status_indicator.setStyleSheet("color: #f59e0b; font-size: 14px;")
            self.status_indicator.setToolTip(self.tr('indicator_disconnected'))
        elif status == "subscription_error":
            self.status_label.setText(self.tr('status_upgrade_required'))
            self.status_indicator.setStyleSheet("color: #ef4444; font-size: 14px;")
            self.status_indicator.setToolTip(self.tr('indicator_subscription'))
            self._subscription_blocked = True
            self.upgrade_label.setVisible(True)
        elif status == "error":
            if "subscription" not in message.lower() and "upgrade" not in message.lower():
                self.status_label.setText(self.tr('status_error', msg=message[:30]))
                self.status_indicator.setStyleSheet("color: #ef4444; font-size: 14px;")
                self.status_indicator.setToolTip(message)
    
    def on_subscription_error(self, error_msg):
        """Handle subscription error - show dialog only on retry attempt"""
        self._subscription_blocked = True
        self.status_label.setText(self.tr('status_upgrade_required'))
        self.status_indicator.setStyleSheet("color: #ef4444; font-size: 14px;")
        self.status_indicator.setToolTip(self.tr('indicator_subscription'))
        self.upgrade_label.setVisible(True)
        
        # Show dialog only if this is a retry attempt
        if self._show_upgrade_dialog_on_retry:
            self._show_upgrade_dialog_on_retry = False  # Reset
            # Show upgrade dialog
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Warning)
            msg_box.setWindowTitle(self.tr('upgrade_title'))
            msg_box.setText(self.tr('upgrade_message'))
            msg_box.setInformativeText(self.tr('upgrade_info'))
            msg_box.setStandardButtons(QMessageBox.Ok)
            msg_box.exec()
    
    def on_retry_clicked(self):
        """Handle retry button click"""
        print("🔄 Retry button clicked")
        self.status_label.setText(self.tr('status_reconnecting'))
        self.status_indicator.setStyleSheet("color: #f59e0b; font-size: 14px;")
        self.status_indicator.setToolTip(self.tr('indicator_connecting'))
        self.upgrade_label.setVisible(False)
        
        # Set flag to show dialog on next subscription error
        self._show_upgrade_dialog_on_retry = True
        
        # Stop and restart the client
        self.ws_client.stop()
        self.ws_client = BehavioralWebSocketClient()
        self.ws_client.state_updated.connect(self.on_state_update)
        self.ws_client.connection_status.connect(self.on_connection_status)
        self.ws_client.room_average_updated.connect(self.on_room_average)
        self.ws_client.subscription_error.connect(self.on_subscription_error)
        self.ws_client.start()
    
    def on_room_average(self, avg_confusion, student_count):
        self.confusion_bar.setValue(int(avg_confusion))
        self.stats_label.setText(self.tr('students_label', count=student_count, avg=avg_confusion))
        self.js_bridge.update_average(avg_confusion, student_count)
        if self.timestamp_label:
            self.timestamp_label.setText(datetime.now().strftime("%H:%M:%S"))
    
    def on_state_update(self, students_data: dict):
        self.current_students = students_data
        self.update_visualization(students_data)
    
    def on_manual_move_requested(self, student_index: int, target_question: int):
        if student_index < len(self.control_panel.students):
            student_name = self.control_panel.students[student_index]["name"]
            print(f"🎮 Manual move requested: {student_name} to Question {target_question}")
            QMessageBox.information(self, "Info", "Manual move feature is not yet implemented on the server.")
    
    def on_student_selected(self, index):
        """Handle student selection in bottom panel"""
        if index >= 0 and index < len(self.control_panel.students):
            student = self.control_panel.students[index]
            self.move_btn.setEnabled(True)
            self.student_info_label.setText(self.tr('student_info', 
                name=student['name'], question=student.get('current_question', 1)))
            
            confusion = student.get('confusion_score', 0)
            if confusion >= 70:
                status = self.tr('needs_attention')
            elif confusion >= 40:
                status = self.tr('monitoring')
            else:
                status = self.tr('on_track')
            self.student_status_label.setText(self.tr('confusion_format', score=confusion, status=status))
        else:
            self.move_btn.setEnabled(False)
            self.student_info_label.setText(self.tr('select_student'))
            self.student_status_label.setText("")
    
    def on_move_clicked(self):
        """Handle move button click from bottom panel"""
        student_id = self.student_combo.currentData()
        if student_id is None or student_id >= len(self.control_panel.students):
            return
        
        target_question = self.question_combo.currentIndex() + 1
        student = self.control_panel.students[student_id]
        current_question = student.get("current_question", 1)
        
        if current_question == target_question:
            QMessageBox.information(self, self.tr('same_question'), 
                self.tr('already_on_question', name=student['name'], question=target_question))
            return
        
        # Update the student's question in the data
        for name, data in self.current_students.items():
            if name == student['name']:
                data['current_question'] = target_question
                break
        
        # Also update in control panel's student list
        for s in self.control_panel.students:
            if s['name'] == student['name']:
                s['current_question'] = target_question
                break
        
        # Update visualization
        self.update_visualization(self.current_students)
        self.on_student_selected(self.student_combo.currentIndex())
        self.status_label.setText(self.tr('status_moved', name=student['name'], question=target_question))
    
    def toggle_control_panel(self):
        """Toggle the control panel visibility"""
        is_visible = self.control_panel.isVisible()
        self.control_panel.setVisible(not is_visible)
        if not is_visible:
            self.toggle_panel_btn.setText(self.tr('hide_panel'))
            self.status_label.setText(self.tr('status_control_visible'))
        else:
            self.toggle_panel_btn.setText(self.tr('show_panel'))
            self.status_label.setText(self.tr('status_control_hidden'))
    
    # ================================================================
    # WebView Management
    # ================================================================
    
    def restart_webview(self):
        """Fully restart the WebView and re-initialize with current data"""
        print("🔄 Restarting WebView...")
        self.status_label.setText(self.tr('status_restarting'))
        
        try:
            # Step 1: Clean up old WebView
            if self.web_view:
                # Disconnect any signals
                try:
                    self.web_view.loadFinished.disconnect()
                except:
                    pass
                
                # Stop loading
                self.web_view.stop()
                
                # Clear the page
                self.web_view.setPage(None)
                
                # Delete the old WebView
                self.web_view.deleteLater()
            
            # Step 2: Create new WebView
            self.web_view = QWebEngineView()
            self.web_view.page().setWebChannel(self.channel)
            self.web_view.page().setBackgroundColor(QColor(240, 242, 245))
            
            # Apply settings
            settings = self.web_view.settings()
            settings.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, True)
            settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
            settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
            settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
            
            # Step 3: Recreate bridge with new WebView
            self.js_bridge = JSBridge(self.web_view)
            self.channel.registerObject("jsbridge", self.js_bridge)
            
            # Step 4: Insert back into layout
            # Find the content widget and replace the webview
            central_widget = self.centralWidget()
            if central_widget:
                # Find the main layout
                main_layout = central_widget.layout()
                if main_layout:
                    # Find the index of the webview (assuming it's the second item after top_bar)
                    # We'll remove the old webview widget from layout and insert the new one
                    for i in range(main_layout.count()):
                        item = main_layout.itemAt(i)
                        if item and item.widget() and isinstance(item.widget(), QWebEngineView):
                            main_layout.removeItem(item)
                            break
                    # Insert new webview at position 1 (after top bar)
                    main_layout.insertWidget(1, self.web_view, 8)
            
            # Step 5: Load HTML with current data
            html = self.create_html()
            self.web_view.setHtml(html, QUrl("about:blank"))
            
            # Step 6: Set up load finished handler
            def on_load_finished():
                self.status_label.setText(self.tr('status_restarted'))
                # Re-send current data after page loads
                if self.current_students:
                    print("📤 Re-sending latest data to WebView...")
                    self.update_visualization(self.current_students)
            
            self.web_view.loadFinished.connect(on_load_finished)
            
            print("✅ WebView restarted successfully")
            self.status_label.setText(self.tr('status_restarted'))
            
        except Exception as e:
            print(f"❌ Error restarting WebView: {e}")
            self.status_label.setText(self.tr('status_error', msg=str(e)[:30]))
    
    def reload_webview(self):
        """Reload the current HTML without full restart"""
        print("🔄 Reloading WebView...")
        self.status_label.setText(self.tr('status_reconnecting'))
        
        # Store current data
        current_data = self.current_students.copy() if self.current_students else {}
        
        # Reload HTML
        html = self.create_html()
        self.web_view.setHtml(html, QUrl("about:blank"))
        
        def on_load_finished():
            self.status_label.setText(self.tr('status_reloaded'))
            if current_data:
                print("📤 Re-sending data after reload...")
                # Wait a moment for JS to initialize
                QTimer.singleShot(500, lambda: self.update_visualization(current_data))
        
        self.web_view.loadFinished.connect(on_load_finished)
    
    # ================================================================
    # Visualization Update
    # ================================================================
    
    def update_visualization(self, students_data: dict):
        """Update the 3D visualization without reloading the page."""
        
        # Update control panel (full version)
        self.control_panel.update_students(students_data)
        
        # Update bottom panel combo
        self.student_combo.clear()
        for idx, student in enumerate(self.control_panel.students):
            confusion = student.get("confusion_score", 0)
            indicator = "🔴" if confusion >= 70 else "🟡" if confusion >= 40 else "🟢"
            self.student_combo.addItem(f"{indicator} {student['name']}", idx)
        
        # Update stats
        if self.control_panel.students:
            total_confusion = sum(s.get("confusion_score", 0) for s in self.control_panel.students)
            avg = total_confusion / len(self.control_panel.students)
            self.stats_label.setText(self.tr('students_label', count=len(self.control_panel.students), avg=avg))
        else:
            self.stats_label.setText(self.tr('students_label', count=0, avg=0))
        
        # Build student list for 3D
        students = []
        student_emojis = ["😀", "😎", "🥳", "🤓", "🦄", "🌟", "⭐", "🎓", "📚", "🎨", 
                          "🎵", "⚽", "🏀", "🎮", "🐱", "🐶", "🐼", "🦊", "🐸", "🐧"]
        
        print(f"\n{'='*60}")
        print(f"🔄 UPDATING VISUALIZATION")
        print(f"   Students in data: {len(students_data)}")
        print(f"   Stored positions: {len(self._student_positions)}")
        print(f"{'='*60}")
        
        for i, (name, data) in enumerate(students_data.items()):
            current_q = int(data.get("current_question", 1))  # Ensure int
            confusion = data.get("average_confusion", 0)
            
            group = self._groups[current_q - 1]
            
            # Use student name + question number as key for per-question positions
            position_key = f"{name}_{current_q}"
            
            if position_key in self._student_positions:
                pos = self._student_positions[position_key]
                x, y, z = pos["x"], pos["y"], pos["z"]
                print(f"   ✅ {name}: Using stored position ({x:.2f}, {y:.2f}, {z:.2f}) for Q{current_q}")
            else:
                # Create random position for this student on this specific question
                radius = group["radius"] * (0.9 + random.random() * 0.4)
                theta = random.random() * 2 * math.pi
                phi = math.acos(2 * random.random() - 1)
                x = group["center"]["x"] + radius * math.sin(phi) * math.cos(theta)
                y = group["center"]["y"] + radius * math.sin(phi) * math.sin(theta) * 0.7
                z = group["center"]["z"] + radius * math.cos(phi)
                self._student_positions[position_key] = {"x": x, "y": y, "z": z}
                print(f"   🆕 {name}: Created NEW position ({x:.2f}, {y:.2f}, {z:.2f}) for Q{current_q}")
            
            avatar_data_url = self.avatar_cache.get_avatar_data_url(name, size=128)
            if avatar_data_url is None:
                avatar_data_url = self.image_data_url
            
            students.append({
                "id": i,
                "name": name,
                "emoji": student_emojis[i % len(student_emojis)],
                "groupId": current_q - 1,
                "groupName": group["name"],
                "groupNumber": current_q,
                "position": {"x": x, "y": y, "z": z},
                "displayColor": "#888888",  # Neutral color
                "highestQuestionNumber": current_q,
                "confusionScore": confusion,
                "avatarDataUrl": avatar_data_url
            })
        
        data = {"groups": self._groups, "students": students}
        
        print(f"\n📊 Sending update to JavaScript: {len(students)} students")
        data_json = json.dumps(data)
        self.js_bridge.update_students(data_json)
        
        print(f"✅ Visualization updated: {len(students)} students (no reload!)")
        print(f"{'='*60}\n")
    
    # ================================================================
    # HTML Generation
    # ================================================================
    
    def get_image_data_url(self, image_path):
        if os.path.exists(image_path):
            try:
                with open(image_path, "rb") as f:
                    image_data = f.read()
                    base64_data = base64.b64encode(image_data).decode('utf-8')
                    return f"data:image/png;base64,{base64_data}"
            except Exception:
                return None
        else:
            return None
    
    def create_html(self, data=None):
        """Generate HTML with 3D visualization - Clean Light Theme with instant movement"""
        if data is None:
            data = {
                "groups": self._groups,
                "students": []
            }
        
        initial_json = json.dumps(data)
        image_data_url_js = json.dumps(self.image_data_url) if self.image_data_url else "null"
        
        html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
    <title>3D Student Graph - Real-time Monitoring</title>
    <style>
        body {{
            margin: 0;
            overflow: hidden;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #f0f2f5;
        }}
        
        .group-label {{
            font-family: 'Segoe UI', 'Arial', sans-serif;
            font-size: 18px;
            font-weight: bold;
            color: #2d3748;
            text-shadow: 0 1px 3px rgba(0,0,0,0.1);
            background: rgba(255,255,255,0.85);
            padding: 6px 16px;
            border-radius: 20px;
            border-left: 4px solid;
            white-space: nowrap;
            pointer-events: none;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            backdrop-filter: blur(4px);
        }}
        
        .tooltip {{
            position: absolute;
            background: rgba(255,255,255,0.95);
            color: #1a202c;
            padding: 10px 14px;
            border-radius: 10px;
            font-size: 13px;
            pointer-events: none;
            z-index: 1000;
            font-family: 'Segoe UI', sans-serif;
            border-left: 4px solid;
            box-shadow: 0 4px 16px rgba(0,0,0,0.12);
            backdrop-filter: blur(8px);
        }}
        
        .status-connected {{
            position: fixed;
            bottom: 10px;
            right: 10px;
            background: rgba(255,255,255,0.85);
            color: #38a169;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 11px;
            font-family: monospace;
            z-index: 1000;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }}
        
        .dashboard-info {{
            position: fixed;
            top: 10px;
            left: 50%;
            transform: translateX(-50%);
            background: rgba(255,255,255,0.9);
            color: #2d3748;
            padding: 8px 20px;
            border-radius: 24px;
            font-size: 14px;
            font-weight: 600;
            z-index: 999;
            pointer-events: none;
            box-shadow: 0 2px 12px rgba(0,0,0,0.08);
            backdrop-filter: blur(4px);
        }}
        
        .dashboard-info span {{
            color: #4a5568;
            font-weight: 400;
        }}
    </style>
</head>
<body>
    <div class="status-connected" id="status">🟢 Live</div>
    <div class="dashboard-info" id="dashboardInfo">📊 Avg Confusion: <span id="avgDisplay">0</span>% | Students: <span id="countDisplay">0</span></div>
    <div id="tooltip" class="tooltip" style="display: none;"></div>
    <script type="importmap">
        {{
            "imports": {{
                "three": "https://unpkg.com/three@0.128.0/build/three.module.js",
                "three/addons/": "https://unpkg.com/three@0.128.0/examples/jsm/"
            }}
        }}
    </script>

    <script type="module">
        import * as THREE from 'three';
        import {{ OrbitControls }} from 'three/addons/controls/OrbitControls.js';
        import {{ CSS2DRenderer, CSS2DObject }} from 'three/addons/renderers/CSS2DRenderer.js';

        console.log("🚀 3D Visualization starting with Light Theme...");
        
        let appData = {initial_json};
        let groups = appData.groups || [];
        const DEFAULT_IMAGE_DATA_URL = {image_data_url_js};
        
        let groupObjects = [];
        let scene, camera, renderer, labelRenderer, controls;
        let students = [];
        let coins = [];
        let time = 0;
        let animationId;
        let coinMap = {{}};
        let groupLabels = [];
        
        if (groups.length === 0) {{
            groups = [
                {{id: 0, name: "Question 1", color: "#3b82f6", center: {{x: -6.0, y: 0.0, z: 0.0}}, radius: 2.5, number: 1}},
                {{id: 1, name: "Question 2", color: "#ef4444", center: {{x: 0.0, y: 0.0, z: 0.0}}, radius: 2.5, number: 2}},
                {{id: 2, name: "Question 3", color: "#10b981", center: {{x: 6.0, y: 0.0, z: 0.0}}, radius: 2.5, number: 3}}
            ];
        }}
        
        function initGroupObjects() {{
            groupObjects = groups.map(g => ({{
                id: g.id,
                name: g.name,
                color: g.color,
                center: new THREE.Vector3(g.center.x, g.center.y, g.center.z),
                radius: g.radius || 2.5,
                number: g.number
            }}));
        }}
        
        initGroupObjects();
        
        function initScene() {{
            // ============================================
            // LIGHT THEME: White/light gray background
            // ============================================
            scene = new THREE.Scene();
            scene.background = new THREE.Color(0xf0f2f5);
            
            camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 1000);
            camera.position.set(12, 6, 14);
            renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true }});
            renderer.setSize(window.innerWidth, window.innerHeight);
            renderer.setClearColor(0xf0f2f5, 1);
            renderer.shadowMap.enabled = true;
            renderer.shadowMap.type = THREE.PCFSoftShadowMap;
            document.body.appendChild(renderer.domElement);
            labelRenderer = new CSS2DRenderer();
            labelRenderer.setSize(window.innerWidth, window.innerHeight);
            labelRenderer.domElement.style.position = 'absolute';
            labelRenderer.domElement.style.top = '0px';
            labelRenderer.domElement.style.left = '0px';
            labelRenderer.domElement.style.pointerEvents = 'none';
            document.body.appendChild(labelRenderer.domElement);
            controls = new OrbitControls(camera, renderer.domElement);
            controls.enableDamping = true;
            controls.dampingFactor = 0.1;
            controls.rotateSpeed = 0.8;
            controls.enableZoom = true;
            controls.enablePan = true;
            controls.target.set(0, 0, 0);
            console.log(" Scene initialized with light background");
        }}
        
        function setupLighting() {{
            const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
            scene.add(ambientLight);
            
            const dirLight = new THREE.DirectionalLight(0xffffff, 0.9);
            dirLight.position.set(5, 10, 7);
            dirLight.castShadow = true;
            scene.add(dirLight);
            
            const backLight = new THREE.DirectionalLight(0x88aaff, 0.3);
            backLight.position.set(-3, 2, -5);
            scene.add(backLight);
            
            const fillLight = new THREE.PointLight(0x6688ff, 0.2);
            fillLight.position.set(0, -2, 0);
            scene.add(fillLight);
            
            const bottomLight = new THREE.DirectionalLight(0xffffff, 0.2);
            bottomLight.position.set(0, -5, 3);
            scene.add(bottomLight);
        }}
        
        function setupGrid() {{
            const gridHelper = new THREE.GridHelper(20, 20, 0xcccccc, 0xe0e0e0);
            gridHelper.position.y = -2.2;
            gridHelper.material.transparent = true;
            gridHelper.material.opacity = 0.5;
            scene.add(gridHelper);
            
            const groundGeo = new THREE.PlaneGeometry(30, 30);
            const groundMat = new THREE.ShadowMaterial({{ color: 0xf0f2f5, opacity: 0.5 }});
            const ground = new THREE.Mesh(groundGeo, groundMat);
            ground.rotation.x = -Math.PI / 2;
            ground.position.y = -2.2;
            ground.receiveShadow = true;
            scene.add(ground);
        }}
        
        function createCoinTexture(borderColor, emoji, confusionScore, avatarDataUrl) {{
            return new Promise((resolve) => {{
                const canvas = document.createElement('canvas');
                canvas.width = 512;
                canvas.height = 512;
                const ctx = canvas.getContext('2d');
                
                const grad = ctx.createLinearGradient(0, 0, canvas.width, canvas.height);
                grad.addColorStop(0, '#ffffff');
                grad.addColorStop(1, '#f0f0f0');
                ctx.fillStyle = grad;
                ctx.fillRect(0, 0, canvas.width, canvas.height);
                
                ctx.strokeStyle = '#dddddd';
                ctx.lineWidth = 8;
                ctx.strokeRect(12, 12, canvas.width - 24, canvas.height - 24);
                
                if (avatarDataUrl && avatarDataUrl !== 'null' && avatarDataUrl !== 'undefined') {{
                    const img = new Image();
                    img.crossOrigin = "Anonymous";
                    img.onload = () => {{
                        ctx.save();
                        ctx.beginPath();
                        ctx.arc(canvas.width/2, canvas.height/2, canvas.width/2 - 30, 0, 2 * Math.PI);
                        ctx.clip();
                        const imgSize = canvas.width - 60;
                        ctx.drawImage(img, 30, 30, imgSize, imgSize);
                        ctx.restore();
                        
                        ctx.beginPath();
                        ctx.arc(canvas.width/2, canvas.height/2, canvas.width/2 - 30, 0, 2 * Math.PI);
                        ctx.strokeStyle = 'rgba(0,0,0,0.1)';
                        ctx.lineWidth = 2;
                        ctx.stroke();
                        
                        const texture = new THREE.CanvasTexture(canvas);
                        texture.needsUpdate = true;
                        resolve(texture);
                    }};
                    img.onerror = () => {{
                        ctx.font = canvas.width * 0.35 + 'px "Segoe UI Emoji", "Apple Color Emoji", sans-serif';
                        ctx.fillStyle = '#4a5568';
                        ctx.textAlign = 'center';
                        ctx.textBaseline = 'middle';
                        ctx.fillText(emoji, canvas.width/2, canvas.height/2);
                        const texture = new THREE.CanvasTexture(canvas);
                        texture.needsUpdate = true;
                        resolve(texture);
                    }};
                    img.src = avatarDataUrl;
                }} else if (DEFAULT_IMAGE_DATA_URL && DEFAULT_IMAGE_DATA_URL !== 'null') {{
                    const img = new Image();
                    img.crossOrigin = "Anonymous";
                    img.onload = () => {{
                        ctx.save();
                        ctx.beginPath();
                        ctx.arc(canvas.width/2, canvas.height/2, canvas.width/2 - 30, 0, 2 * Math.PI);
                        ctx.clip();
                        const imgSize = canvas.width - 60;
                        ctx.drawImage(img, 30, 30, imgSize, imgSize);
                        ctx.restore();
                        const texture = new THREE.CanvasTexture(canvas);
                        texture.needsUpdate = true;
                        resolve(texture);
                    }};
                    img.onerror = () => {{
                        ctx.font = canvas.width * 0.35 + 'px "Segoe UI Emoji", "Apple Color Emoji", sans-serif';
                        ctx.fillStyle = '#4a5568';
                        ctx.textAlign = 'center';
                        ctx.textBaseline = 'middle';
                        ctx.fillText(emoji, canvas.width/2, canvas.height/2);
                        const texture = new THREE.CanvasTexture(canvas);
                        texture.needsUpdate = true;
                        resolve(texture);
                    }};
                    img.src = DEFAULT_IMAGE_DATA_URL;
                }} else {{
                    ctx.font = canvas.width * 0.35 + 'px "Segoe UI Emoji", "Apple Color Emoji", sans-serif';
                    ctx.fillStyle = '#4a5568';
                    ctx.textAlign = 'center';
                    ctx.textBaseline = 'middle';
                    ctx.fillText(emoji, canvas.width/2, canvas.height/2);
                    const texture = new THREE.CanvasTexture(canvas);
                    texture.needsUpdate = true;
                    resolve(texture);
                }}
            }});
        }}
        
        function cleanupScene() {{
            for (const [name, coin] of Object.entries(coinMap)) {{
                scene.remove(coin);
                coin.geometry.dispose();
                coin.material.dispose();
                if (coin.material.map) coin.material.map = null;
            }}
            coinMap = {{}};
            coins = [];
            students = [];
            if (animationId) {{
                cancelAnimationFrame(animationId);
                animationId = null;
            }}
        }}
        
        window.addEventListener('beforeunload', function() {{
            cleanupScene();
        }});
        
        async function createAllCoins(initialData) {{
            const studentList = initialData.students || [];
            
            for (const student of studentList) {{
                const group = groupObjects.find(g => g.id === student.groupId);
                if (!group) continue;
                
                const position = new THREE.Vector3(student.position.x, student.position.y, student.position.z);
                const geometry = new THREE.CylinderGeometry(0.5, 0.5, 0.15, 48);
                const texture = await createCoinTexture(student.displayColor, student.emoji, student.confusionScore || 0, student.avatarDataUrl);
                
                const material = new THREE.MeshStandardMaterial({{
                    map: texture,
                    metalness: 0.1,
                    roughness: 0.3,
                    emissive: new THREE.Color(0x000000),
                    emissiveIntensity: 0
                }});
                const coin = new THREE.Mesh(geometry, material);
                coin.position.copy(position);
                coin.castShadow = true;
                coin.receiveShadow = true;
                coin.userData = {{
                    id: student.id,
                    name: student.name,
                    emoji: student.emoji,
                    groupId: student.groupId,
                    groupName: student.groupName,
                    displayColor: '#888888',
                    confusionScore: student.confusionScore || 0
                }};
                scene.add(coin);
                
                coinMap[student.name] = coin;
                
                students.push({{
                    id: student.id,
                    name: student.name,
                    emoji: student.emoji,
                    groupId: student.groupId,
                    group: group,
                    coin: coin,
                    position: position,
                    displayColor: '#888888',
                    confusionScore: student.confusionScore || 0
                }});
                coins.push(coin);
            }}
        }}
        
        function createGroupLabels() {{
            groupObjects.forEach(group => {{
                const div = document.createElement('div');
                div.textContent = group.name;
                div.classList.add('group-label');
                div.style.borderLeftColor = group.color;
                const label = new CSS2DObject(div);
                label.position.set(group.center.x + 3.5, group.center.y + 0.5, group.center.z);
                scene.add(label);
                groupLabels.push(label);
            }});
        }}
        
        function setupOrbitalRings() {{
            groupObjects.forEach(group => {{
                const points = [];
                const segments = 64;
                const radius = 3.0;
                for (let i = 0; i <= segments; i++) {{
                    const angle = (i / segments) * Math.PI * 2;
                    const x = group.center.x + Math.cos(angle) * radius;
                    const z = group.center.z + Math.sin(angle) * radius;
                    const y = group.center.y + Math.sin(angle * 2) * 0.2;
                    points.push(new THREE.Vector3(x, y, z));
                }}
                const ringGeo = new THREE.BufferGeometry().setFromPoints(points);
                const ringMat = new THREE.LineBasicMaterial({{ color: group.color, transparent: true, opacity: 0.3 }});
                const ring = new THREE.LineLoop(ringGeo, ringMat);
                scene.add(ring);
            }});
        }}
        
        function setupGroupOrbs() {{
            groupObjects.forEach(group => {{
                const coreMat = new THREE.MeshStandardMaterial({{
                    color: group.color,
                    emissive: group.color,
                    emissiveIntensity: 0.1,
                    transparent: true,
                    opacity: 0.1
                }});
                const core = new THREE.Mesh(new THREE.SphereGeometry(0.3, 24, 24), coreMat);
                core.position.copy(group.center);
                scene.add(core);
                
                const pointLight = new THREE.PointLight(group.color, 0.15, 8);
                pointLight.position.copy(group.center);
                scene.add(pointLight);
            }});
        }}
        
        function updateBillboard(coin, cameraPosition) {{
            const dir = new THREE.Vector3().subVectors(cameraPosition, coin.position).normalize();
            const quat = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
            coin.quaternion.copy(quat);
        }}
        
        window.updateStudents = function(dataJson) {{
            let data;
            if (typeof dataJson === 'string') {{
                try {{
                    data = JSON.parse(dataJson);
                }} catch (e) {{
                    console.error('Failed to parse JSON:', e);
                    return;
                }}
            }} else {{
                data = dataJson;
            }}
            
            console.log("🔄 Updating students:", data.students ? data.students.length : 0);
            
            const studentList = data.students || [];
            
            for (const student of studentList) {{
                const group = groupObjects.find(g => g.id === student.groupId);
                if (!group) continue;
                
                const newPos = new THREE.Vector3(student.position.x, student.position.y, student.position.z);
                
                let coin = coinMap[student.name];
                
                if (coin) {{
                    // INSTANT MOVEMENT: copy position directly
                    coin.position.copy(newPos);
                    
                    // Update user data
                    coin.userData.confusionScore = student.confusionScore;
                    console.log(`   🪙 ${{student.name}}: Moved to Q${{student.groupNumber}} at (${{newPos.x.toFixed(2)}}, ${{newPos.y.toFixed(2)}}, ${{newPos.z.toFixed(2)}})`);
                }} else {{
                    console.log(`   🆕 ${{student.name}}: Creating new coin at Q${{student.groupNumber}}`);
                    const geometry = new THREE.CylinderGeometry(0.5, 0.5, 0.15, 48);
                    createCoinTexture(student.displayColor, student.emoji, student.confusionScore || 0, student.avatarDataUrl)
                        .then(texture => {{
                            const material = new THREE.MeshStandardMaterial({{
                                map: texture,
                                metalness: 0.1,
                                roughness: 0.3,
                                emissive: new THREE.Color(0x000000),
                                emissiveIntensity: 0
                            }});
                            const coin = new THREE.Mesh(geometry, material);
                            coin.position.copy(newPos);
                            coin.castShadow = true;
                            coin.receiveShadow = true;
                            coin.userData = {{
                                id: student.id,
                                name: student.name,
                                emoji: student.emoji,
                                groupId: student.groupId,
                                groupName: student.groupName,
                                displayColor: '#888888',
                                confusionScore: student.confusionScore || 0
                            }};
                            scene.add(coin);
                            coinMap[student.name] = coin;
                            coins.push(coin);
                            students.push({{
                                id: student.id,
                                name: student.name,
                                emoji: student.emoji,
                                groupId: student.groupId,
                                group: group,
                                coin: coin,
                                position: newPos,
                                displayColor: '#888888',
                                confusionScore: student.confusionScore || 0
                            }});
                        }});
                }}
            }}
            
            // Remove coins for students that are no longer present
            const currentNames = new Set(studentList.map(s => s.name));
            for (const [name, coin] of Object.entries(coinMap)) {{
                if (!currentNames.has(name)) {{
                    scene.remove(coin);
                    delete coinMap[name];
                    const idx = coins.indexOf(coin);
                    if (idx > -1) coins.splice(idx, 1);
                    const sidx = students.findIndex(s => s.name === name);
                    if (sidx > -1) students.splice(sidx, 1);
                    console.log(`   🗑️ ${{name}}: Removed (student left)`);
                }}
            }}
        }};
        
        window.updateAverage = function(avg, count) {{
            const avgDisplay = document.getElementById('avgDisplay');
            const countDisplay = document.getElementById('countDisplay');
            if (avgDisplay) avgDisplay.textContent = Math.round(avg);
            if (countDisplay) countDisplay.textContent = count;
        }};
        
        const tooltip = document.getElementById('tooltip');
        const raycaster = new THREE.Raycaster();
        const mouse = new THREE.Vector2();
        
        window.addEventListener('mousemove', (event) => {{
            if (!renderer || !renderer.domElement) return;
            mouse.x = (event.clientX / renderer.domElement.clientWidth) * 2 - 1;
            mouse.y = -(event.clientY / renderer.domElement.clientHeight) * 2 + 1;
            raycaster.setFromCamera(mouse, camera);
            const intersects = raycaster.intersectObjects(coins);
            if (intersects.length > 0) {{
                const hit = intersects[0].object;
                const userData = hit.userData;
                tooltip.style.display = 'block';
                tooltip.style.left = (event.clientX + 15) + 'px';
                tooltip.style.top = (event.clientY - 40) + 'px';
                tooltip.style.borderLeftColor = '#888888';
                tooltip.innerHTML = `<strong>${{userData.name}}</strong><br>🎯 Confusion: ${{userData.confusionScore || 0}}%<br>📚 Question: ${{userData.groupName}}`;
            }} else {{
                tooltip.style.display = 'none';
            }}
        }});
        
        async function init() {{
            console.log("🎬 Initializing 3D scene with Light Theme...");
            initScene();
            setupLighting();
            setupGrid();
            await createAllCoins(appData);
            createGroupLabels();
            setupOrbitalRings();
            setupGroupOrbs();
            console.log(" 3D scene ready, students:", students.length);
            
            function animate() {{
                animationId = requestAnimationFrame(animate);
                time += 0.008;
                coins.forEach((coin, idx) => {{
                    coin.position.y += Math.sin(time * 1.5 + idx) * 0.0015;
                    updateBillboard(coin, camera.position);
                }});
                controls.update();
                renderer.render(scene, camera);
                labelRenderer.render(scene, camera);
            }}
            animate();
        }}
        
        init();
        window.addEventListener('resize', () => {{
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
            labelRenderer.setSize(window.innerWidth, window.innerHeight);
        }});
    </script>
</body>
</html>'''
        return html
    
    # ================================================================
    # Close Event
    # ================================================================
    
    def closeEvent(self, event):
        print("🧹 Cleaning up resources...")
        self.ws_client.stop()
        self.web_view.stop()
        self.web_view.setPage(None)
        self.web_view.deleteLater()
        self.avatar_cache.clear_cache()
        self._student_positions.clear()
        self.current_students.clear()
        event.accept()


def main():
    app = QApplication(sys.argv)
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    if not is_authenticated():
        print("❌ ERROR: No valid token found!")
        print("Please login first through the main application.")
        QMessageBox.critical(None, "Authentication Error", 
                            "No valid authentication found.\nPlease login first through the main application.",
                            QMessageBox.Ok)
        sys.exit(1)
    
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()