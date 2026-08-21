# poll.py
import sys
import json
import socket
import ssl
import threading
from queue import Queue
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFrame, QDialog, QScrollArea,
    QGridLayout, QSizePolicy, QComboBox, QMessageBox
)
from PySide6.QtCore import Qt, Signal, QTimer, QPropertyAnimation, Property, QEasingCurve
from PySide6.QtGui import QFont, QColor, QPainter, QPen, QMouseEvent, QPainterPath
from PySide6.QtCharts import (
    QChart, QChartView, QBarSeries, QBarSet, QBarCategoryAxis,
    QValueAxis, QPieSeries
)

from token_manager import get_token, get_current_room

PORT = 12345

# ========== TRANSLATIONS ==========
TRANSLATIONS = {
    'en': {
        # Window
        'window_title': "Teacher Dashboard · Understanding Survey",
        # Controls
        'question_label': "Enter Survey Question :",
        'question_placeholder': "How well do you understand the lesson?",
        'toggle_label': "Start / Stop Survey",
        'switch_to_circular': "🔄 Switch to Circular Chart",
        'switch_to_bar': "🔄 Switch to Bar Chart",
        'bar_chart_view': "📊 Bar Chart View",
        'circular_chart_view': "🎯 Circular Chart View",
        # Chart
        'chart_title': " Understanding Distribution (Live)",
        'responses_label': "📥 Responses: {count}",
        'details_button': "📋 View Details",
        # Dialogs
        'details_title': "Student Details",
        'details_header_student': "<b>Student Name</b>",
        'details_header_understanding': "<b>Understanding (%)</b>",
        'details_close': "Close",
        # Error messages
        'error_not_connected': "Not connected to server",
        'error_permission_denied': "Permission Denied",
        'error_student_mode': "You are in student mode. Switch to teacher mode to start surveys.",
        'error_missing_question': "Missing Question",
        'error_please_enter_question': "Please enter a survey question.",
        'error_unknown': "Unknown error",
        # Status messages (console)
        'status_connected': "🟢 Connecting, requesting {role} role...",
        'status_disconnected': "🔴 Disconnected from server",
        'status_authenticated_teacher': "🟢 Authenticated as teacher",
        'status_authenticated_student': "🟡 Authenticated as student (observer)",
        'status_auth_failed': "🔴 Auth failed: {role}",
        'status_reconnecting': "⚠️ Disconnected - reconnecting...",
        'status_survey_started': "🚀 Survey started: {question}...",
        'status_survey_stopped': "⏹️ Survey stopped",
        'status_survey_start_success': "Survey started successfully",
        'status_survey_stop_success': "Survey stopped successfully",
        'status_response_received': "📊 New response from {student}: {value}%",
        'status_statistics': "Statistics - Total Surveys: {total}, Avg Responses: {avg}",
    },
    'ko': {
        # Window
        'window_title': "교사 대시보드 · 이해도 조사",
        # Controls
        'question_label': "설문 질문 입력 :",
        'question_placeholder': "수업 내용을 얼마나 이해하셨나요?",
        'toggle_label': "설문 시작 / 중지",
        'switch_to_circular': "🔄 원형 차트로 전환",
        'switch_to_bar': "🔄 막대 차트로 전환",
        'bar_chart_view': "📊 막대 차트 보기",
        'circular_chart_view': "🎯 원형 차트 보기",
        # Chart
        'chart_title': " 이해도 분포 (실시간)",
        'responses_label': "📥 응답: {count}",
        'details_button': "📋 상세 보기",
        # Dialogs
        'details_title': "학생 상세 정보",
        'details_header_student': "<b>학생 이름</b>",
        'details_header_understanding': "<b>이해도 (%)</b>",
        'details_close': "닫기",
        # Error messages
        'error_not_connected': "서버에 연결되지 않음",
        'error_permission_denied': "권한 거부됨",
        'error_student_mode': "학생 모드입니다. 설문을 시작하려면 교사 모드로 전환하세요.",
        'error_missing_question': "질문 누락",
        'error_please_enter_question': "설문 질문을 입력하세요.",
        'error_unknown': "알 수 없는 오류",
        # Status messages (console)
        'status_connected': "🟢 연결 중, {role} 역할 요청 중...",
        'status_disconnected': "🔴 서버 연결 끊김",
        'status_authenticated_teacher': "🟢 교사로 인증됨",
        'status_authenticated_student': "🟡 학생으로 인증됨 (관찰자)",
        'status_auth_failed': "🔴 인증 실패: {role}",
        'status_reconnecting': "⚠️ 연결 끊김 - 재연결 중...",
        'status_survey_started': "🚀 설문 시작: {question}...",
        'status_survey_stopped': "⏹️ 설문 중지됨",
        'status_survey_start_success': "설문이 성공적으로 시작됨",
        'status_survey_stop_success': "설문이 성공적으로 중지됨",
        'status_response_received': "📊 {student}의 새 응답: {value}%",
        'status_statistics': "통계 - 총 설문: {total}, 평균 응답: {avg}",
    }
}


# =============================================================================
# ToggleSwitch – embedded from switch.py
# =============================================================================
class ToggleSwitch(QWidget):
    """Modern toggle switch widget with play/pause icons"""
    toggled = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(70, 34)
        self._checked = False  # False = play (green), True = pause (red)
        self._offset = 0.0
        self._animation = QPropertyAnimation(self, b"offset")
        self._animation.setDuration(200)
        self._animation.setEasingCurve(QEasingCurve.InOutCubic)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Draw background
        if self._checked:
            bg_color = QColor(255, 50, 50)  # Red for pause
        else:
            bg_color = QColor(50, 200, 50)  # Green for play

        painter.setBrush(bg_color)
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(0, 0, self.width(), self.height(), 17, 17)

        # Draw handle
        handle_size = self.height() - 4
        handle_x = 2 + self._offset
        handle_y = 2

        painter.setBrush(QColor(255, 255, 255))
        painter.drawEllipse(int(handle_x), int(handle_y), int(handle_size), int(handle_size))

        # Draw icon inside handle
        center_x = handle_x + handle_size / 2
        center_y = handle_y + handle_size / 2
        icon_size = handle_size * 0.6

        if self._checked:
            self.draw_pause_icon(painter, center_x, center_y, icon_size)
        else:
            self.draw_play_icon(painter, center_x, center_y, icon_size)

        painter.end()

    def draw_play_icon(self, painter, cx, cy, size):
        scale = size / 24
        painter.save()
        painter.translate(cx - 12 * scale, cy - 12 * scale)
        painter.scale(scale, scale)

        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(0, 200, 0))  # Green

        path = QPainterPath()
        path.moveTo(21.4086, 9.35258)
        path.cubicTo(23.5305, 10.5065, 23.5305, 13.4935, 21.4086, 14.6474)
        path.lineTo(8.59662, 21.6145)
        path.cubicTo(6.53435, 22.736, 4, 21.2763, 4, 18.9671)
        path.lineTo(4, 5.0329)
        path.cubicTo(4, 2.72368, 6.53435, 1.26402, 8.59661, 2.38548)
        path.lineTo(21.4086, 9.35258)
        path.closeSubpath()
        painter.drawPath(path)
        painter.restore()

    def draw_pause_icon(self, painter, cx, cy, size):
        scale = size / 24
        painter.save()
        painter.translate(cx - 12 * scale, cy - 12 * scale)
        painter.scale(scale, scale)

        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(200, 0, 0))  # Red

        path1 = QPainterPath()
        path1.addRoundedRect(2, 2, 6, 20, 3, 3)
        painter.drawPath(path1)

        path2 = QPainterPath()
        path2.addRoundedRect(16, 2, 6, 20, 3, 3)
        painter.drawPath(path2)

        painter.restore()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.setChecked(not self._checked)
            self.toggled.emit(self._checked)

    def setChecked(self, checked):
        self._checked = checked
        self._animation.stop()
        if checked:
            self._animation.setEndValue(self.width() - self.height() + 2)
        else:
            self._animation.setEndValue(0)
        self._animation.start()
        self.update()

    def isChecked(self):
        return self._checked

    @Property(float)
    def offset(self):
        return self._offset

    @offset.setter
    def offset(self, value):
        self._offset = value
        self.update()


# =============================================================================
# DetailsDialog – Modified with scroll bar and no border lines
# =============================================================================
class DetailsDialog(QDialog):
    def __init__(self, responses, parent=None):
        super().__init__(parent)
        self._parent = parent
        self.setWindowTitle(self.tr('details_title'))
        self.setMinimumSize(500, 400)
        self.setStyleSheet("""
            QDialog { background-color: #f8fafc; }
            QLabel#title { font-size: 18px; font-weight: bold; color: #0f172a; padding: 12px; }
            QScrollArea { 
                background-color: transparent; 
                border: none; 
            }
            QScrollBar:vertical {
                border: none;
                background: #f1f5f9;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #cbd5e1;
                border-radius: 5px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background: #94a3b8;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
            QLabel#student_name { 
                font-weight: bold; 
                color: #3b82f6; 
                padding: 8px 12px;
                border: none;
            }
            QLabel#value_label {
                padding: 8px 12px;
                border: none;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("📋 " + self.tr('details_title'))
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Scroll area with improved styling
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        container = QWidget()
        container.setStyleSheet("background-color: transparent;")
        grid = QGridLayout(container)
        grid.setSpacing(8)
        grid.setContentsMargins(5, 5, 5, 5)

        # Header with clean styling - no border
        header_student = QLabel(self.tr('details_header_student'))
        header_student.setStyleSheet("""
            padding: 10px 12px; 
            background-color: #e2e8f0; 
            border-radius: 8px;
            border: none;
            font-weight: bold;
        """)
        
        header_value = QLabel(self.tr('details_header_understanding'))
        header_value.setStyleSheet("""
            padding: 10px 12px; 
            background-color: #e2e8f0; 
            border-radius: 8px;
            border: none;
            font-weight: bold;
        """)

        grid.addWidget(header_student, 0, 0)
        grid.addWidget(header_value, 0, 1)

        row = 1
        for student_name, info in sorted(responses.items()):
            value = info['value'] if isinstance(info, dict) else info

            name_label = QLabel(student_name)
            name_label.setObjectName("student_name")
            name_label.setStyleSheet("""
                padding: 8px 12px;
                border: none;
                font-weight: bold;
                color: #3b82f6;
            """)

            value_label = QLabel(f"{value}%")
            value_label.setObjectName("value_label")
            
            if value < 50:
                value_label.setStyleSheet("""
                    padding: 8px 12px;
                    border: none;
                    color: #ef4444;
                    font-weight: bold;
                """)
            elif value < 75:
                value_label.setStyleSheet("""
                    padding: 8px 12px;
                    border: none;
                    color: #f59e0b;
                    font-weight: bold;
                """)
            else:
                value_label.setStyleSheet("""
                    padding: 8px 12px;
                    border: none;
                    color: #22c55e;
                    font-weight: bold;
                """)

            grid.addWidget(name_label, row, 0)
            grid.addWidget(value_label, row, 1)
            row += 1

        # Add stretch to push items to the top
        grid.setRowStretch(row, 1)

        scroll.setWidget(container)
        layout.addWidget(scroll)

        close_btn = QPushButton(self.tr('details_close'))
        close_btn.clicked.connect(self.accept)
        close_btn.setFixedWidth(120)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setStyleSheet("""
            QPushButton { 
                background-color: #3b82f6; 
                color: white; 
                border: none;
                border-radius: 20px; 
                padding: 10px 20px;
                font-weight: 600;
            }
            QPushButton:hover { 
                background-color: #2563eb; 
            }
        """)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(close_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

    def tr(self, key, **kwargs):
        parent = self._parent
        if parent and hasattr(parent, 'tr'):
            return parent.tr(key, **kwargs)
        text = TRANSLATIONS['en'].get(key, key)
        if kwargs:
            return text.format(**kwargs)
        return text


# =============================================================================
# TeacherWindow – modified to use ToggleSwitch and translations
# =============================================================================
class TeacherWindow(QMainWindow):
    update_graph = Signal()
    status_update = Signal(str)
    auth_result_signal = Signal(bool, str, str)
    response_received = Signal(dict)
    survey_ack_signal = Signal(bool)
    statistics_received = Signal(dict)

    def __init__(self):
        super().__init__()
        self.current_language = 'en'
        self.setWindowTitle(self.tr('window_title'))
        self.setGeometry(100, 100, 900, 207)

        # Network
        self.socket = None
        self.connected = False
        self.authenticated = False
        self.receive_queue = Queue()
        self.receive_thread = None

        # State
        self.username = None
        self.is_teacher_mode = True
        self.chart_type = "bar"
        self.responses = {}
        self.survey_active = False
        self._updating_toggle = False   # avoid recursion

        # Connect signals
        self.status_update.connect(self.update_status_label)
        self.auth_result_signal.connect(self.on_auth_result)
        self.response_received.connect(self.process_response)
        self.survey_ack_signal.connect(self.on_survey_ack)
        self.statistics_received.connect(self.update_statistics)

        self.setup_ui()

        # Get token and room
        self.auth_token = get_token()
        self.room_name = get_current_room()

        if not self.auth_token:
            print("[POLL] 🔴 No token found. Please login first.")
            self.toggle.setEnabled(False)
        else:
            self.connect_to_server()

        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.check_connection)
        self.status_timer.start(5000)

        self.update_graph.connect(self.refresh_chart)
        self.refresh_chart()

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
        # Window title
        self.setWindowTitle(self.tr('window_title'))
        
        # Question label and placeholder
        self.question_label.setText(self.tr('question_label'))
        self.question_input.setPlaceholderText(self.tr('question_placeholder'))
        
        # Toggle label
        self.toggle_label.setText(self.tr('toggle_label'))
        
        # Chart switch button
        if self.chart_type == "bar":
            self.chart_switch_btn.setText(self.tr('switch_to_circular'))
            self.chart_type_label.setText(self.tr('bar_chart_view'))
        else:
            self.chart_switch_btn.setText(self.tr('switch_to_bar'))
            self.chart_type_label.setText(self.tr('circular_chart_view'))
        
        # Chart title
        self.chart_header.setText(self.tr('chart_title'))
        
        # Responses count
        self.response_count.setText(self.tr('responses_label', count=len(self.responses)))
        
        # Details button
        self.details_button.setText(self.tr('details_button'))

    def setup_ui(self):
        self.setStyleSheet("""
            QMainWindow { background-color: #f1f5f9; }
            QLabel { color: #1e293b; font-size: 13px; font-weight: 500; }
            QLineEdit { background-color: rgba(255,255,255,1); border: 2px solid rgba(255,255,255,1); border-radius: 18px; padding: 12px 16px; }
            QLineEdit:focus { border: 2px solid #3b82f6; }
            QPushButton { background-color: #3b82f6; color: white; border: none; border-radius: 20px; padding: 10px 20px; font-size: 13px; font-weight: 600; }
            QPushButton:hover { background-color: #2563eb; }
            QPushButton#detailsBtn { background-color: #8b5cf6; }
            QPushButton#detailsBtn:hover { background-color: #7c3aed; }
            QPushButton#switchBtn { 
                background-color: #10b981; 
                color: white; 
                border: 2px solid #059669;
                border-radius: 20px; 
                padding: 10px 20px; 
                font-size: 13px; 
                font-weight: 600;
                transition: all 0.3s ease;
            }
            QPushButton#switchBtn:hover { 
                background-color: #059669; 
                border-color: #047857;
            }
            QPushButton#switchBtn:pressed {
                background-color: #047857;
                border-color: #065f46;
            }
            QFrame#card { background-color: white; border-radius: 24px; padding: 20px; }
            QComboBox { background-color: white; border: 1px solid #cbd5e1; border-radius: 12px; padding: 8px 12px; min-width: 150px; }
        """)

        central_widget = QWidget()
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(20)

        # Control card
        control_card = QFrame()
        control_card.setObjectName("card")
        control_layout = QVBoxLayout(control_card)
        
        self.question_label = QLabel(self.tr('question_label'))
        control_layout.addWidget(self.question_label)
        
        self.question_input = QLineEdit(self.tr('question_placeholder'))
        # Select all text by default when the window opens
        self.question_input.selectAll()
        control_layout.addWidget(self.question_input)

        # Row: toggle + label (left) and chart switch button (right)
        toggle_layout = QHBoxLayout()
        self.toggle = ToggleSwitch()
        self.toggle.toggled.connect(self.on_toggle_changed)
        self.toggle.setEnabled(False)  # initially disabled until authenticated
        toggle_layout.addWidget(self.toggle)

        self.toggle_label = QLabel(self.tr('toggle_label'))
        self.toggle_label.setStyleSheet("font-size: 13px; color: #475569; margin-left: 8px;")
        toggle_layout.addWidget(self.toggle_label)
        toggle_layout.addStretch()

        # Language toggle button
        self.lang_btn = QPushButton("한국어")
        self.lang_btn.setFixedSize(60, 30)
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
        toggle_layout.addWidget(self.lang_btn)

        self.chart_switch_btn = QPushButton(self.tr('switch_to_circular'))
        self.chart_switch_btn.setObjectName("switchBtn")
        self.chart_switch_btn.clicked.connect(self.switch_chart_type)
        self.chart_switch_btn.setCursor(Qt.PointingHandCursor)
        toggle_layout.addWidget(self.chart_switch_btn)

        control_layout.addLayout(toggle_layout)

        # Remove status label - replaced with print statements
        main_layout.addWidget(control_card)

        # Chart card (unchanged)
        chart_card = QFrame()
        chart_card.setObjectName("card")
        chart_layout = QVBoxLayout(chart_card)

        chart_header_layout = QHBoxLayout()
        self.chart_header = QLabel(self.tr('chart_title'))
        self.chart_header.setStyleSheet("font-size: 16px; font-weight: bold;")
        chart_header_layout.addWidget(self.chart_header)
        chart_header_layout.addStretch()
        self.chart_type_label = QLabel(self.tr('bar_chart_view'))
        self.chart_type_label.setStyleSheet("font-size: 11px; color: #8b5cf6; background-color: #f3e8ff; padding: 6px 14px; border-radius: 18px; border: 1px solid rgba(139,92,246,0.15);")
        chart_header_layout.addWidget(self.chart_type_label)
        chart_layout.addLayout(chart_header_layout)

        self.chart_view = QChartView()
        self.chart_view.setRenderHint(QPainter.Antialiasing)
        self.chart_view.setMinimumHeight(350)
        chart_layout.addWidget(self.chart_view)

        stats_layout = QHBoxLayout()
        self.response_count = QLabel(self.tr('responses_label', count=0))
        self.response_count.setStyleSheet("color: #475569; font-size: 12px; background-color: #f8fafc; padding: 4px 8px; border-radius: 12px;")
        self.details_button = QPushButton(self.tr('details_button'))
        self.details_button.setObjectName("detailsBtn")
        self.details_button.clicked.connect(self.show_details_dialog)
        self.details_button.setCursor(Qt.PointingHandCursor)
        self.details_button.setEnabled(False)
        stats_layout.addWidget(self.response_count)
        stats_layout.addStretch()
        stats_layout.addWidget(self.details_button)
        chart_layout.addLayout(stats_layout)

        main_layout.addWidget(chart_card)
        self.setCentralWidget(central_widget)

    # -------------------------------------------------------------------------
    # Network & Authentication
    # -------------------------------------------------------------------------
    def connect_to_server(self):
        def connect_thread():
            try:
                context = ssl.create_default_context()
                context.check_hostname = False
                context.verify_mode = ssl.CERT_NONE

                raw_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                raw_socket.settimeout(10)
                raw_socket.connect(('localhost', PORT))
                ssl_socket = context.wrap_socket(raw_socket, server_hostname='localhost')

                self.socket = ssl_socket
                self.connected = True

                desired_role = "teacher"
                auth_msg = {
                    "type": "auth",
                    "token": self.auth_token,
                    "room": self.room_name,
                    "client_type": desired_role
                }
                self.send_data(auth_msg)

                self.receive_thread = threading.Thread(target=self.receive_loop, daemon=True)
                self.receive_thread.start()
                print(self.tr('status_connected', role=desired_role))

            except Exception as e:
                self.connected = False
                print(f"[POLL] 🔴 Connection failed: {str(e)[:50]}")

        threading.Thread(target=connect_thread, daemon=True).start()

    def receive_loop(self):
        buffer = ""
        while self.connected and self.socket:
            try:
                self.socket.settimeout(30)
                data = self.socket.recv(4096).decode('utf-8')
                if not data:
                    continue
                buffer += data
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    if line.strip():
                        try:
                            msg = json.loads(line)
                            self.process_message(msg)
                        except json.JSONDecodeError as e:
                            print(f"[POLL] JSON decode error: {e}")
            except socket.timeout:
                continue
            except Exception as e:
                if self.connected:
                    print(f"[POLL] Receive error: {e}")
                break
        self.connected = False
        self.authenticated = False
        print(self.tr('status_disconnected'))

    def process_message(self, msg):
        msg_type = msg.get("type")
        print(f"[POLL] DEBUG: Teacher received: {msg_type}")

        if msg_type == "auth_result":
            success = msg.get("success", False)
            role = msg.get("role", "")
            username = msg.get("username", "")
            self.auth_result_signal.emit(success, role, username)

        elif msg_type == "response":
            self.response_received.emit(msg)

        elif msg_type == "survey_ack":
            self.survey_ack_signal.emit(msg.get("active", False))

        elif msg_type == "statistics":
            self.statistics_received.emit(msg.get("data", {}))

        elif msg_type == "pong":
            pass

        elif msg_type == "error":
            error_msg = msg.get("message", self.tr('error_unknown'))
            print(f"[POLL] 🔴 {error_msg}")
            QMessageBox.warning(self, "Server Error", error_msg)

    def on_auth_result(self, success, role, username):
        if success:
            self.username = username
            self.authenticated = True
            self.setWindowTitle("Understanding Survey")
            if role == "teacher":
                print(self.tr('status_authenticated_teacher'))
                self.is_teacher_mode = True
                self.toggle.setEnabled(True)
            else:
                print(self.tr('status_authenticated_student'))
                self.is_teacher_mode = False
                self.toggle.setEnabled(False)
        else:
            print(self.tr('status_auth_failed', role=role))
            self.disconnect()
            self.toggle.setEnabled(False)

    def send_data(self, data):
        if self.socket and self.connected:
            try:
                json_str = json.dumps(data) + '\n'
                self.socket.send(json_str.encode('utf-8'))
                print(f"[POLL] Sent: {data}")
            except Exception as e:
                print(f"[POLL] Send error: {e}")
                self.connected = False

    def disconnect(self):
        self.connected = False
        self.authenticated = False
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
            self.socket = None

    def check_connection(self):
        if not self.connected and self.auth_token and not self.authenticated:
            print(self.tr('status_reconnecting'))
            self.connect_to_server()

    # -------------------------------------------------------------------------
    # Toggle switch handler
    # -------------------------------------------------------------------------
    def on_toggle_changed(self, checked):
        if self._updating_toggle:
            return

        if checked:
            # User wants to start survey
            if not self.survey_active:
                self.start_survey()
            else:
                # Already active – ignore, but ensure toggle stays checked
                if not self.toggle.isChecked():
                    self._updating_toggle = True
                    self.toggle.setChecked(True)
                    self._updating_toggle = False
        else:
            # User wants to stop survey
            if self.survey_active:
                self.stop_survey()
            else:
                # Already inactive – ensure toggle stays unchecked
                if self.toggle.isChecked():
                    self._updating_toggle = True
                    self.toggle.setChecked(False)
                    self._updating_toggle = False

    # -------------------------------------------------------------------------
    # Survey control
    # -------------------------------------------------------------------------
    def start_survey(self):
        if not self.connected:
            print(self.tr('error_not_connected'))
            self._revert_toggle()
            return

        if not self.is_teacher_mode:
            QMessageBox.warning(self, self.tr('error_permission_denied'),
                               self.tr('error_student_mode'))
            self._revert_toggle()
            return

        question = self.question_input.text().strip()
        if not question:
            QMessageBox.warning(self, self.tr('error_missing_question'), 
                               self.tr('error_please_enter_question'))
            self._revert_toggle()
            return

        # Clear previous responses for new survey
        self.responses = {}
        self.refresh_chart()
        self.response_count.setText(self.tr('responses_label', count=0))
        self.details_button.setEnabled(False)

        survey_data = {
            "type": "survey",
            "question": question,
            "active": True
        }
        self.send_data(survey_data)

        self.survey_active = True
        print(self.tr('status_survey_started', question=question[:50]))
        # Ensure toggle is checked (it already is, but keep consistent)
        if not self.toggle.isChecked():
            self._updating_toggle = True
            self.toggle.setChecked(True)
            self._updating_toggle = False

    def stop_survey(self):
        if not self.connected:
            print(self.tr('error_not_connected'))
            self._revert_toggle()
            return

        if not self.is_teacher_mode:
            QMessageBox.warning(self, self.tr('error_permission_denied'),
                               self.tr('error_student_mode'))
            self._revert_toggle()
            return

        survey_data = {
            "type": "survey",
            "active": False
        }
        self.send_data(survey_data)

        self.survey_active = False
        print(self.tr('status_survey_stopped'))
        # Ensure toggle is unchecked
        if self.toggle.isChecked():
            self._updating_toggle = True
            self.toggle.setChecked(False)
            self._updating_toggle = False

    def _revert_toggle(self):
        """Revert toggle to the safe state (unchecked if survey inactive, checked if active)."""
        self._updating_toggle = True
        if self.survey_active:
            self.toggle.setChecked(True)
        else:
            self.toggle.setChecked(False)
        self._updating_toggle = False

    # -------------------------------------------------------------------------
    # Survey acknowledgments & responses
    # -------------------------------------------------------------------------
    def on_survey_ack(self, active):
        if active:
            print(self.tr('status_survey_start_success'))
        else:
            print(self.tr('status_survey_stop_success'))
            # If server stops survey (e.g., by another teacher), update toggle
            if self.survey_active:
                self.survey_active = False
                self._updating_toggle = True
                self.toggle.setChecked(False)
                self._updating_toggle = False

    def update_statistics(self, stats):
        total_surveys = stats.get('total_surveys', 0)
        avg_responses = stats.get('avg_responses_per_survey', 0)
        print(self.tr('status_statistics', total=total_surveys, avg=avg_responses))

    def process_response(self, response):
        student_name = response.get("student_username", "Unknown")
        value = response.get("value", 0)
        print(f"[POLL] 📊 Processing response - Student: {student_name}, Value: {value}%")

        self.responses[student_name] = {'value': value, 'username': student_name}
        self.response_count.setText(self.tr('responses_label', count=len(self.responses)))
        self.details_button.setEnabled(len(self.responses) > 0)
        print(self.tr('status_response_received', student=student_name, value=value))
        self.update_graph.emit()

    # -------------------------------------------------------------------------
    # Chart handling (unchanged)
    # -------------------------------------------------------------------------
    def switch_chart_type(self):
        if self.chart_type == "bar":
            self.chart_type = "circular"
            self.chart_switch_btn.setText(self.tr('switch_to_bar'))
            self.chart_type_label.setText(self.tr('circular_chart_view'))
        else:
            self.chart_type = "bar"
            self.chart_switch_btn.setText(self.tr('switch_to_circular'))
            self.chart_type_label.setText(self.tr('bar_chart_view'))
        self.refresh_chart()

    def refresh_chart(self):
        if self.chart_type == "bar":
            self.create_bar_chart()
        else:
            self.create_circular_chart()

    def create_bar_chart(self):
        buckets = [0, 0, 0, 0, 0]
        bucket_labels = ["0-24%", "25-49%", "50-74%", "75-99%", "100%"]
        bucket_colors = ["#ef4444", "#f59e0b", "#eab308", "#3b82f6", "#10b981"]

        for response in self.responses.values():
            value = response['value'] if isinstance(response, dict) else response
            idx = min(int(value / 25), 4)
            buckets[idx] += 1

        bar_set = QBarSet("Understanding Level")
        bar_set.append(buckets)
        for i, color in enumerate(bucket_colors):
            bar_set.setColor(QColor(color))

        series = QBarSeries()
        series.append(bar_set)
        series.setLabelsVisible(True)
        series.setLabelsPosition(QBarSeries.LabelsOutsideEnd)

        chart = QChart()
        chart.addSeries(series)
        chart.setAnimationOptions(QChart.SeriesAnimations)
        chart.setTheme(QChart.ChartThemeLight)
        chart.setBackgroundVisible(False)

        axis_x = QBarCategoryAxis()
        axis_x.append(bucket_labels)
        axis_x.setTitleText("Understanding Range")
        chart.addAxis(axis_x, Qt.AlignBottom)
        series.attachAxis(axis_x)

        axis_y = QValueAxis()
        axis_y.setTitleText("Number of Students")
        max_y = max(buckets) if max(buckets) > 0 else 5
        axis_y.setRange(0, max_y + 2)
        chart.addAxis(axis_y, Qt.AlignLeft)
        series.attachAxis(axis_y)

        chart.legend().setVisible(True)
        chart.legend().setAlignment(Qt.AlignBottom)
        self.chart_view.setChart(chart)

    def create_circular_chart(self):
        categories = {
            "0-24%": 0, "25-49%": 0, "50-74%": 0, "75-99%": 0, "100%": 0
        }
        colors = {
            "0-24%": "#ef4444", "25-49%": "#f59e0b",
            "50-74%": "#eab308", "75-99%": "#3b82f6", "100%": "#10b981"
        }

        for response in self.responses.values():
            value = response['value'] if isinstance(response, dict) else response
            if value < 25:
                categories["0-24%"] += 1
            elif value < 50:
                categories["25-49%"] += 1
            elif value < 75:
                categories["50-74%"] += 1
            elif value < 100:
                categories["75-99%"] += 1
            else:
                categories["100%"] += 1

        pie_series = QPieSeries()
        for category, count in categories.items():
            if count > 0:
                slice = pie_series.append(f"{category}\n({count} student{'s' if count != 1 else ''})", count)
                slice.setBrush(QColor(colors[category]))
                slice.setLabelVisible(True)

        if pie_series.count() == 0:
            slice = pie_series.append("No Data", 1)
            slice.setLabelVisible(True)
            slice.setBrush(QColor("#cbd5e1"))

        chart = QChart()
        chart.addSeries(pie_series)
        chart.setAnimationOptions(QChart.SeriesAnimations)
        chart.setTheme(QChart.ChartThemeLight)
        chart.setBackgroundVisible(False)
        chart.legend().setVisible(True)
        chart.legend().setAlignment(Qt.AlignBottom)
        self.chart_view.setChart(chart)

    def show_details_dialog(self):
        if self.responses:
            dialog = DetailsDialog(self.responses, self)
            dialog.exec()

    def update_status_label(self, message):
        # This method is kept but not used - status messages go to console
        pass

    def closeEvent(self, event):
        self.disconnect()
        event.accept()


# =============================================================================
# Main
# =============================================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    window = TeacherWindow()
    window.show()
    sys.exit(app.exec())