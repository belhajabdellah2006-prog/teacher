import sys
import requests
import urllib3
import os
import json

# Disable SSL certificate verification warnings when verify=False is used
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QTableWidget, QTableWidgetItem,
    QHeaderView, QFrame, QMessageBox, QGraphicsDropShadowEffect,
    QAbstractItemView, QComboBox, QProgressBar, QStackedWidget
)
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QUrl, QByteArray, QThread, Signal
from PySide6.QtGui import (
    QFont, QPalette, QColor, QLinearGradient, QBrush, QPainter,
    QPainterPath, QPen, QPixmap
)
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply

# Import from token_manager - using YOUR token_manager functions
from token_manager import (
    is_authenticated, get_username, get_current_room, get_auth_headers,
    get_token, get_user_id, token_manager
)

API_BASE_URL = "https://localhost:8443"

# ========== TRANSLATIONS ==========
TRANSLATIONS = {
    'en': {
        # Window title
        'window_title': "Room Management – Teacher Dashboard | Nexus (Room: {room})",
        # Header
        'header_title': "📚 Room Management Dashboard - {room}",
        'header_subtitle': "Teacher: {teacher} | Manage students, control access",
        'refresh_btn': "🔄 Refresh",
        # Toast messages
        'toast_welcome': "👋 Welcome {teacher}!",
        'toast_loading': "Loading students from {room}...",
        'toast_students_loaded': "✅ Loaded {count} students",
        'toast_blocked': "✅ Blocked {name}",
        'toast_unblocked': "✅ Unblocked {name}",
        'toast_added': "✅ Added {name} to room",
        'toast_error': "❌ Error: {error}",
        'toast_http_error': "❌ HTTP Error: {code}",
        'toast_unauthorized': "❌ Unauthorized. Please login again.",
        'toast_forbidden': "❌ Access denied. Teacher privileges required.",
        'toast_connection_error': "❌ Cannot connect to server",
        'toast_blocked_error': "❌ {name} is blocked. Please unblock first.",
        # Table headers
        'table_student': "Student",
        'table_username': "Username",
        'table_join_date': "Join Date",
        'table_last_active': "Last Active",
        'table_status': "Status",
        'table_actions': "Actions",
        # Status badges
        'status_blocked': "⊘ Blocked",
        'status_active': "● Active",
        'status_not_in_room': "○ Not in room",
        # Action buttons
        'btn_unblock': "Unblock",
        'btn_block': "Block",
        'btn_add_to_room': "Add to Room",
        # Dialog messages
        'dialog_confirm_block_title': "Confirm Block",
        'dialog_confirm_block': "Are you sure you want to block {name} from room '{room}'?\n\nThis will remove them from the room and prevent them from rejoining.",
        'dialog_confirm_unblock_title': "Confirm Unblock",
        'dialog_confirm_unblock': "Are you sure you want to unblock {name} from room '{room}'?\n\nThey will be able to rejoin the room.",
        'dialog_confirm_add_title': "Confirm Add",
        'dialog_confirm_add': "Are you sure you want to add {name} to room '{room}'?\n\nThey will be able to access the room.",
        'dialog_yes': "Yes",
        'dialog_no': "No",
        # Error messages
        'error_auth': "Please login first before accessing this page.\n\nRun: python login.py\nThen enter your credentials.\n\nFor testing, you can use:\nEmail: alex.morgan@example.com\nPassword: password123",
        'error_auth_title': "Authentication Error",
        'error_unauthorized': "Your session has expired. Please login again.",
        'error_forbidden': "You don't have teacher privileges for this action.",
        'error_connection': "Cannot connect to {url}\n\nError: {error}",
        'error_connection_title': "Connection Error",
        # Empty state
        'empty_title': "No Students in Your Classroom",
        'empty_subtitle': "Students who join your room will appear here.\nShare your room ID with students to get started.",
    },
    'ko': {
        # Window title
        'window_title': "방 관리 – 교사 대시보드 | 넥서스 (방: {room})",
        # Header
        'header_title': "📚 방 관리 대시보드 - {room}",
        'header_subtitle': "교사: {teacher} | 학생 관리, 접근 제어",
        'refresh_btn': "🔄 새로고침",
        # Toast messages
        'toast_welcome': "👋 {teacher}님 환영합니다!",
        'toast_loading': "{room}에서 학생 로딩 중...",
        'toast_students_loaded': "✅ {count}명의 학생이 로드됨",
        'toast_blocked': "✅ {name} 차단됨",
        'toast_unblocked': "✅ {name} 차단 해제됨",
        'toast_added': "✅ {name}이(가) 방에 추가됨",
        'toast_error': "❌ 오류: {error}",
        'toast_http_error': "❌ HTTP 오류: {code}",
        'toast_unauthorized': "❌ 인증되지 않음. 다시 로그인하세요.",
        'toast_forbidden': "❌ 접근 거부됨. 교사 권한이 필요합니다.",
        'toast_connection_error': "❌ 서버에 연결할 수 없음",
        'toast_blocked_error': "❌ {name}이(가) 차단되었습니다. 먼저 차단을 해제하세요.",
        # Table headers
        'table_student': "학생",
        'table_username': "사용자명",
        'table_join_date': "가입일",
        'table_last_active': "마지막 활동",
        'table_status': "상태",
        'table_actions': "작업",
        # Status badges
        'status_blocked': "⊘ 차단됨",
        'status_active': "● 활성",
        'status_not_in_room': "○ 방에 없음",
        # Action buttons
        'btn_unblock': "차단 해제",
        'btn_block': "차단",
        'btn_add_to_room': "방에 추가",
        # Dialog messages
        'dialog_confirm_block_title': "차단 확인",
        'dialog_confirm_block': "{name}을(를) 방 '{room}'에서 차단하시겠습니까?\n\n이 작업은 학생을 방에서 제거하고 재가입을 방지합니다.",
        'dialog_confirm_unblock_title': "차단 해제 확인",
        'dialog_confirm_unblock': "{name}의 차단을 해제하시겠습니까?\n\n학생이 방에 다시 참여할 수 있습니다.",
        'dialog_confirm_add_title': "추가 확인",
        'dialog_confirm_add': "{name}을(를) 방 '{room}'에 추가하시겠습니까?\n\n학생이 방에 접근할 수 있습니다.",
        'dialog_yes': "예",
        'dialog_no': "아니오",
        # Error messages
        'error_auth': "이 페이지에 접근하려면 먼저 로그인하세요.\n\n실행: python login.py\n그런 다음 자격 증명을 입력하세요.\n\n테스트를 위해 다음을 사용할 수 있습니다:\n이메일: alex.morgan@example.com\n비밀번호: password123",
        'error_auth_title': "인증 오류",
        'error_unauthorized': "세션이 만료되었습니다. 다시 로그인하세요.",
        'error_forbidden': "이 작업에 대한 교사 권한이 없습니다.",
        'error_connection': "{url}에 연결할 수 없음\n\n오류: {error}",
        'error_connection_title': "연결 오류",
        # Empty state
        'empty_title': "교실에 학생이 없습니다",
        'empty_subtitle': "방에 참여한 학생들이 여기에 표시됩니다.\n시작하려면 학생들과 방 ID를 공유하세요.",
    }
}


# Avatar colors for fallback initials
AVATAR_COLORS = [
    "#4f46e5", "#9333ea", "#ec4899", "#f43f5e", "#ef4444",
    "#f59e0b", "#eab308", "#84cc16", "#10b981", "#14b8a6",
    "#06b6d4", "#3b82f6", "#6366f1", "#8b5cf6", "#d946ef"
]


# ============================================================================
# Safe Image Loader Thread
# ============================================================================
class SafeImageLoader(QThread):
    """Thread for loading profile images safely"""
    image_loaded = Signal(object, object)  # row, pixmap
    error = Signal(object, str)  # row, error_msg
    
    def __init__(self, image_url, row=None):
        super().__init__()
        self.image_url = image_url
        self.row = row
        self._is_running = True
        
    def run(self):
        if not self._is_running:
            return
            
        try:
            response = requests.get(self.image_url, timeout=10, verify=False)
            if response.status_code == 200 and self._is_running:
                pixmap = QPixmap()
                pixmap.loadFromData(response.content)
                if not pixmap.isNull():
                    self.image_loaded.emit(self.row, pixmap)
                else:
                    self.error.emit(self.row, "Failed to decode image")
            elif self._is_running:
                self.error.emit(self.row, f"HTTP {response.status_code}")
        except Exception as e:
            if self._is_running:
                self.error.emit(self.row, str(e))
    
    def stop(self):
        self._is_running = False
        self.quit()
        self.wait(1000)


# ============================================================================
# Toast Notification
# ============================================================================
class ToastNotification(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.ToolTip)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedHeight(44)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setOffset(0, 6)
        shadow.setColor(QColor(30, 27, 75, 160))
        self.setGraphicsEffect(shadow)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 0, 10, 0)

        self.icon_label = QLabel()
        self.icon_label.setFixedSize(24, 24)
        self.icon_label.setAlignment(Qt.AlignCenter)

        self.message_label = QLabel()
        self.message_label.setStyleSheet("color: white; font-size: 13px;")

        layout.addWidget(self.icon_label)
        layout.addWidget(self.message_label)

        self.setStyleSheet("""
            QFrame {
                background: rgba(15, 23, 42, 0.9);
                border-radius: 22px;
                padding: 6px 14px;
            }
        """)

        self.timer = QTimer()
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.hide_animation)

        self.animation = None

    def tr(self, key, **kwargs):
        parent = self.parent()
        if parent and hasattr(parent, 'tr'):
            return parent.tr(key, **kwargs)
        text = TRANSLATIONS['en'].get(key, key)
        if kwargs:
            return text.format(**kwargs)
        return text

    def show_message(self, message, type_="success"):
        self.message_label.setText(message)

        if type_ == "success":
            self.icon_label.setStyleSheet("""
                background-color: #4ade80;
                border-radius: 12px;
                color: white;
                font-size: 14px;
            """)
            self.icon_label.setText("✓")
            self.setStyleSheet("""
                QFrame {
                    background: rgba(15, 23, 42, 0.9);
                    border-left: 4px solid #4ade80;
                    border-radius: 22px;
                }
            """)
        else:
            self.icon_label.setStyleSheet("""
                background-color: #f87171;
                border-radius: 12px;
                color: white;
                font-size: 14px;
            """)
            self.icon_label.setText("!")
            self.setStyleSheet("""
                QFrame {
                    background: rgba(45, 26, 44, 0.9);
                    border-left: 4px solid #f87171;
                    border-radius: 22px;
                }
            """)

        if self.parent():
            parent_geo = self.parent().geometry()
            self.move(parent_geo.width() - self.width() - 30,
                      parent_geo.height() - self.height() - 30)

        self.show()
        self.raise_()

        self.animation = QPropertyAnimation(self, b"windowOpacity")
        self.animation.setDuration(300)
        self.animation.setStartValue(0)
        self.animation.setEndValue(1)
        self.animation.start()

        self.timer.start(3500)

    def hide_animation(self):
        self.animation = QPropertyAnimation(self, b"windowOpacity")
        self.animation.setDuration(300)
        self.animation.setStartValue(1)
        self.animation.setEndValue(0)
        self.animation.finished.connect(self.hide)
        self.animation.start()


# ============================================================================
# Teacher Dashboard with Real API Integration
# ============================================================================
class TeacherDashboard(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_language = 'en'
        
        # ============================================================
        # DEBUG: Print authentication status
        # ============================================================
        print("\n" + "=" * 60)
        print("🔍 DEBUG: TeacherDashboard.__init__()")
        print("=" * 60)
        print(f"is_authenticated(): {is_authenticated()}")
        print(f"get_username(): {get_username()}")
        print(f"get_current_room(): {get_current_room()}")
        print("=" * 60 + "\n")
        
        # Authentication check
        if not is_authenticated():
            # Show error message
            QMessageBox.critical(
                self, 
                self.tr('error_auth_title'),
                self.tr('error_auth')
            )
            sys.exit(1)
        
        # Get current room from token manager
        self.current_room = get_current_room()
        if not self.current_room:
            self.current_room = "room1"
        
        print(f"Using room: {self.current_room}")
        
        self.students_data = []  # Initialize as empty list
        self.image_loaders = []  # Track image loaders for cleanup
        self.current_avatar_urls = {}  # Track avatar URLs per student
        
        self.setWindowTitle(self.tr('window_title', room=self.current_room))
        self.setMinimumSize(900, 500)
        self.resize(1300, 800)

        # Ocean gradient background
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        gradient = QLinearGradient(0, 0, 0, 1)
        gradient.setCoordinateMode(QLinearGradient.ObjectBoundingMode)
        gradient.setColorAt(0, QColor("#e0f2fe"))
        gradient.setColorAt(1, QColor("#bae6fd"))
        palette = central_widget.palette()
        palette.setBrush(QPalette.Window, QBrush(gradient))
        central_widget.setPalette(palette)
        central_widget.setAutoFillBackground(True)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(8)

        # Header with room selector
        header = self.create_header()
        main_layout.addWidget(header)

        # Students section with stacked widget for table/empty message
        students_section = self.create_students_section()
        main_layout.addWidget(students_section, 1)

        self.toast = ToastNotification(self)

        # Show welcome message
        self.toast.show_message(self.tr('toast_welcome', teacher=get_username() or 'Teacher'), "success")

        # Load students for current room
        self.load_students()
    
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
        self.setWindowTitle(self.tr('window_title', room=self.current_room))
        
        # Header
        if hasattr(self, 'title_label'):
            self.title_label.setText(self.tr('header_title', room=self.current_room))
        if hasattr(self, 'subtitle_label'):
            self.subtitle_label.setText(self.tr('header_subtitle', teacher=get_username() or 'Unknown'))
        if hasattr(self, 'refresh_btn'):
            self.refresh_btn.setText(self.tr('refresh_btn'))
        
        # Table headers
        if hasattr(self, 'students_table'):
            self.students_table.setHorizontalHeaderLabels([
                self.tr('table_student'),
                self.tr('table_username'),
                self.tr('table_join_date'),
                self.tr('table_last_active'),
                self.tr('table_status'),
                self.tr('table_actions')
            ])
        
        # Empty state
        if hasattr(self, 'empty_title_label'):
            self.empty_title_label.setText(self.tr('empty_title'))
        if hasattr(self, 'empty_subtitle_label'):
            self.empty_subtitle_label.setText(self.tr('empty_subtitle'))

    def cleanup_image_loaders(self):
        """Stop and clean up all running image loaders"""
        for loader in self.image_loaders:
            loader.stop()
        self.image_loaders.clear()

    def closeEvent(self, event):
        """Clean up threads when closing"""
        self.cleanup_image_loaders()
        event.accept()

    def create_header(self):
        """Header with title, room selector, and refresh button."""
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background: #ffffff;
                border-radius: 24px;
                border: none;
            }
        """)
        header.setFixedHeight(90)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(25)
        shadow.setOffset(0, 8)
        shadow.setColor(QColor(30, 27, 75, 100))
        header.setGraphicsEffect(shadow)

        layout = QHBoxLayout(header)
        layout.setContentsMargins(20, 15, 20, 15)

        title_layout = QVBoxLayout()
        self.title_label = QLabel(self.tr('header_title', room=self.current_room))
        self.title_label.setStyleSheet("font-size: 24px; font-weight: 800; color: #2c1e5e;")
        self.subtitle_label = QLabel(self.tr('header_subtitle', teacher=get_username() or 'Unknown'))
        self.subtitle_label.setStyleSheet("color: #54577a; font-size: 12px;")
        title_layout.addWidget(self.title_label)
        title_layout.addWidget(self.subtitle_label)

        # Create right layout with refresh button and language toggle
        right_layout = QHBoxLayout()
        right_layout.setSpacing(10)
        
        # Language toggle button
        self.lang_btn = QPushButton("한국어")
        self.lang_btn.setFixedSize(50, 30)
        self.lang_btn.setCursor(Qt.PointingHandCursor)
        self.lang_btn.setStyleSheet("""
            QPushButton {
                background: rgba(79, 70, 229, 0.15);
                color: #4f46e5;
                border: 1px solid rgba(79, 70, 229, 0.3);
                border-radius: 6px;
                font-size: 10px;
                font-weight: 600;
                padding: 0 6px;
            }
            QPushButton:hover {
                background: rgba(79, 70, 229, 0.25);
            }
        """)
        self.lang_btn.clicked.connect(self.toggle_language)
        right_layout.addWidget(self.lang_btn)
        
        # Refresh button
        self.refresh_btn = QPushButton(self.tr('refresh_btn'))
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background: #4f46e5;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 8px 16px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #6366f1;
            }
        """)
        self.refresh_btn.clicked.connect(self.load_students)
        right_layout.addWidget(self.refresh_btn)

        layout.addLayout(title_layout, 1)
        layout.addLayout(right_layout)

        return header

    def create_students_section(self):
        """Create students section with stacked widget for table and empty message."""
        section = QFrame()
        section.setStyleSheet("""
            QFrame {
                background: rgba(255, 255, 255, 0.95);
                border-radius: 28px;
                border: none;
            }
        """)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setOffset(0, 10)
        shadow.setColor(QColor(30, 27, 75, 80))
        section.setGraphicsEffect(shadow)

        layout = QVBoxLayout(section)
        layout.setContentsMargins(12, 12, 12, 12)

        # Create stacked widget to switch between table and empty message
        self.stacked_widget = QStackedWidget()
        
        # Create table widget
        self.students_table = QTableWidget()
        self.students_table.setColumnCount(6)
        self.students_table.setHorizontalHeaderLabels([
            self.tr('table_student'),
            self.tr('table_username'),
            self.tr('table_join_date'),
            self.tr('table_last_active'),
            self.tr('table_status'),
            self.tr('table_actions')
        ])
        self.students_table.setAlternatingRowColors(True)
        self.students_table.verticalHeader().setVisible(False)
        self.students_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.students_table.setSelectionMode(QAbstractItemView.NoSelection)
        self.students_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.students_table.setFrameShape(QFrame.NoFrame)
        self.students_table.setShowGrid(False)
        self.students_table.setStyleSheet("""
            QTableWidget {
                background: transparent;
                border: none;
                font-size: 13px;
                gridline-color: #f0f4ff;
            }
            QHeaderView::section {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4f46e5, stop:1 #9333ea);
                color: white;
                padding: 10px 8px;
                font-weight: 700;
                font-size: 13px;
                border: none;
                border-bottom: 2px solid rgba(255,255,255,0.2);
            }
            QHeaderView::section:first { border-top-left-radius: 12px; }
            QHeaderView::section:last { border-top-right-radius: 12px; }
            QTableWidget::item {
                padding: 8px 8px;
                border-bottom: 1px solid #f0f4ff;
            }
            QTableWidget::item:alternate {
                background: rgba(245, 247, 255, 0.7);
            }
        """)
        self.students_table.verticalHeader().setDefaultSectionSize(50)
        header = self.students_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Interactive)
        header.setSectionResizeMode(1, QHeaderView.Interactive)
        header.setSectionResizeMode(2, QHeaderView.Interactive)
        header.setSectionResizeMode(3, QHeaderView.Interactive)
        header.setSectionResizeMode(4, QHeaderView.Interactive)
        header.setSectionResizeMode(5, QHeaderView.Stretch)
        self.students_table.setColumnWidth(0, 180)
        self.students_table.setColumnWidth(1, 150)
        self.students_table.setColumnWidth(2, 125)
        self.students_table.setColumnWidth(3, 100)
        self.students_table.setColumnWidth(4, 100)
        
        # Create empty message widget
        empty_widget = QWidget()
        empty_layout = QVBoxLayout(empty_widget)
        empty_layout.setAlignment(Qt.AlignCenter)
        
        # Empty state icon
        empty_icon = QLabel("👥")
        empty_icon.setStyleSheet("font-size: 64px;")
        empty_icon.setAlignment(Qt.AlignCenter)
        
        # Empty state title
        self.empty_title_label = QLabel(self.tr('empty_title'))
        self.empty_title_label.setStyleSheet("""
            font-size: 20px;
            font-weight: 700;
            color: #475569;
            margin-top: 20px;
        """)
        self.empty_title_label.setAlignment(Qt.AlignCenter)
        
        # Empty state subtitle
        self.empty_subtitle_label = QLabel(self.tr('empty_subtitle'))
        self.empty_subtitle_label.setStyleSheet("""
            font-size: 14px;
            color: #94a3b8;
            margin-top: 8px;
        """)
        self.empty_subtitle_label.setAlignment(Qt.AlignCenter)
        self.empty_subtitle_label.setWordWrap(True)
        
        empty_layout.addStretch()
        empty_layout.addWidget(empty_icon)
        empty_layout.addWidget(self.empty_title_label)
        empty_layout.addWidget(self.empty_subtitle_label)
        empty_layout.addStretch()
        
        # Add both widgets to stacked widget
        self.stacked_widget.addWidget(self.students_table)  # index 0 - table view
        self.stacked_widget.addWidget(empty_widget)        # index 1 - empty message
        
        layout.addWidget(self.stacked_widget)
        return section

    def get_avatar_color(self, username):
        """Generate consistent color for a username."""
        if not username:
            return AVATAR_COLORS[0]
        hash_value = sum(ord(c) for c in username) % len(AVATAR_COLORS)
        return AVATAR_COLORS[hash_value]

    def get_initials(self, student):
        """Get initials from student name."""
        if not student:
            return "?"
        display_name = student.get("display_name") or f"{student.get('first_name', '')} {student.get('last_name', '')}".strip()
        if display_name:
            parts = display_name.split()
            if len(parts) >= 2:
                return f"{parts[0][0]}{parts[1][0]}".upper()
            elif parts:
                return parts[0][0].upper()
        username = student.get("username", "")
        return username[0].upper() if username else "?"

    def get_student_avatar_url(self, student):
        """Get avatar URL for a student from the server"""
        if not student:
            return None
        username = student.get("username")
        if username:
            return f"{API_BASE_URL}/profile/{username}/64x64"
        return None

    def load_student_avatar(self, row, student):
        """Load student avatar asynchronously"""
        if not student:
            self.set_fallback_avatar(row, student)
            return
            
        username = student.get("username")
        if not username:
            self.set_fallback_avatar(row, student)
            return
        
        avatar_url = self.get_student_avatar_url(student)
        
        # Check if we're already loading this avatar
        cache_key = f"{username}_64x64"
        if cache_key in self.current_avatar_urls:
            return
        
        self.current_avatar_urls[cache_key] = avatar_url
        
        # Create and start image loader
        loader = SafeImageLoader(avatar_url, row)
        loader.image_loaded.connect(self.on_student_avatar_loaded)
        loader.error.connect(self.on_student_avatar_error)
        self.image_loaders.append(loader)
        loader.start()

    def on_student_avatar_loaded(self, row, pixmap):
        """Handle loaded student avatar"""
        if pixmap and not pixmap.isNull() and row < self.students_table.rowCount():
            # Get the student widget at this row
            student_widget = self.students_table.cellWidget(row, 0)
            if student_widget:
                # Find the avatar label inside the widget
                avatar_label = student_widget.findChild(QLabel, "avatarLabel")
                if avatar_label:
                    # Scale and set circular pixmap
                    scaled = pixmap.scaled(32, 32, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
                    circular = QPixmap(32, 32)
                    circular.fill(Qt.transparent)
                    painter = QPainter(circular)
                    painter.setRenderHint(QPainter.Antialiasing)
                    path = QPainterPath()
                    path.addEllipse(0, 0, 32, 32)
                    painter.setClipPath(path)
                    painter.drawPixmap(0, 0, scaled)
                    painter.end()
                    avatar_label.setPixmap(circular)
                    avatar_label.setText("")

    def on_student_avatar_error(self, row, error_msg):
        """Handle student avatar loading error - show fallback"""
        if row < self.students_table.rowCount() and row < len(self.students_data):
            student_widget = self.students_table.cellWidget(row, 0)
            if student_widget:
                avatar_label = student_widget.findChild(QLabel, "avatarLabel")
                if avatar_label:
                    # Get student data to show initials
                    student = self.students_data[row]
                    initials = self.get_initials(student)
                    color = self.get_avatar_color(student.get("username", ""))
                    avatar_label.setText(initials)
                    avatar_label.setStyleSheet(f"""
                        background-color: {color};
                        border-radius: 16px;
                        color: white;
                        font-weight: bold;
                        font-size: 14px;
                    """)

    def set_fallback_avatar(self, row, student):
        """Set fallback avatar with initials"""
        if row < self.students_table.rowCount() and student:
            student_widget = self.students_table.cellWidget(row, 0)
            if student_widget:
                avatar_label = student_widget.findChild(QLabel, "avatarLabel")
                if avatar_label:
                    initials = self.get_initials(student)
                    color = self.get_avatar_color(student.get("username", ""))
                    avatar_label.setText(initials)
                    avatar_label.setStyleSheet(f"""
                        background-color: {color};
                        border-radius: 16px;
                        color: white;
                        font-weight: bold;
                        font-size: 14px;
                    """)

    def load_students(self):
        """Load students from API for current room."""
        print(f"\n🔍 DEBUG: load_students() called for room: {self.current_room}")
        self.toast.show_message(self.tr('toast_loading', room=self.current_room), "success")
        
        # Clean up existing image loaders
        self.cleanup_image_loaders()
        self.current_avatar_urls.clear()
        
        headers = get_auth_headers()
        print(f"   Headers: {headers}")
        
        url = f"{API_BASE_URL}/api/room/{self.current_room}/students"
        print(f"   URL: {url}")
        
        try:
            response = requests.get(url, headers=headers, timeout=10, verify=False)
            print(f"   Response Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"   Response Data: {json.dumps(data, indent=2)[:500]}...")
                
                if data.get("success"):
                    self.students_data = data.get("data", [])
                    # Ensure students_data is a list
                    if self.students_data is None:
                        self.students_data = []
                    
                    print(f"   Loaded {len(self.students_data)} students")
                    for s in self.students_data:
                        print(f"      - {s.get('username')}: blocked={s.get('is_blocked')}, in_room={s.get('is_in_room')}")
                    
                    # Show appropriate view based on data
                    if len(self.students_data) == 0:
                        # Show empty message
                        self.stacked_widget.setCurrentIndex(1)
                    else:
                        # Show table and populate
                        self.stacked_widget.setCurrentIndex(0)
                        self.populate_table()
                    
                    # Show welcome message
                    self.toast.show_message(self.tr('toast_welcome', teacher=get_username() or 'Teacher'), "success")
                else:
                    error_msg = data.get("error", "Unknown error")
                    print(f"   ❌ API Error: {error_msg}")
                    self.toast.show_message(self.tr('toast_error', error=error_msg), "error")
                    self.students_data = []
                    self.stacked_widget.setCurrentIndex(1)
                    self.populate_table()
            elif response.status_code == 401:
                print("   ❌ Unauthorized - Token expired or invalid")
                self.toast.show_message(self.tr('toast_unauthorized'), "error")
                QMessageBox.warning(self, self.tr('error_auth_title'), self.tr('error_unauthorized'))
            elif response.status_code == 403:
                print("   ❌ Forbidden - Teacher privileges required")
                self.toast.show_message(self.tr('toast_forbidden'), "error")
                QMessageBox.warning(self, "Access Denied", self.tr('error_forbidden'))
            else:
                print(f"   ❌ HTTP Error: {response.status_code}")
                self.toast.show_message(self.tr('toast_http_error', code=response.status_code), "error")
                self.students_data = []
                self.stacked_widget.setCurrentIndex(1)
                self.populate_table()
                
        except requests.exceptions.ConnectionError as e:
            print(f"   ❌ Connection Error: {e}")
            self.toast.show_message(self.tr('toast_connection_error'), "error")
            QMessageBox.warning(self, self.tr('error_connection_title'), self.tr('error_connection', url=API_BASE_URL, error=e))
            self.students_data = []
            self.stacked_widget.setCurrentIndex(1)
            self.populate_table()
        except Exception as e:
            print(f"   ❌ Error: {e}")
            self.toast.show_message(self.tr('toast_error', error=str(e)), "error")
            self.students_data = []
            self.stacked_widget.setCurrentIndex(1)
            self.populate_table()

    def populate_table(self):
        """Fill table with student data - shows both active and blocked students."""
        # Ensure students_data is a list
        if self.students_data is None:
            self.students_data = []
        
        # If no data, show empty message and return
        if len(self.students_data) == 0:
            self.stacked_widget.setCurrentIndex(1)
            return
        
        # Show table view
        self.stacked_widget.setCurrentIndex(0)
        
        self.students_table.setRowCount(len(self.students_data))
        
        for row, student in enumerate(self.students_data):
            if not student:
                continue
                
            # Student column with avatar
            student_widget = QWidget()
            student_layout = QHBoxLayout(student_widget)
            student_layout.setContentsMargins(0, 0, 0, 0)
            student_layout.setSpacing(8)

            # Create avatar label
            avatar_label = QLabel()
            avatar_label.setObjectName("avatarLabel")
            avatar_label.setFixedSize(32, 32)
            avatar_label.setAlignment(Qt.AlignCenter)
            
            # Start with initials (will be replaced by image if available)
            initials = self.get_initials(student)
            color = self.get_avatar_color(student.get("username", ""))
            avatar_label.setText(initials)
            avatar_label.setStyleSheet(f"""
                background-color: {color};
                border-radius: 16px;
                color: white;
                font-weight: bold;
                font-size: 14px;
            """)

            # Show name with blocked indicator
            name_text = student.get("display_name") or \
                       f"{student.get('first_name', '')} {student.get('last_name', '')}".strip() or \
                       student.get("username", "Unknown")
            
            is_blocked = student.get("is_blocked", False)
            is_in_room = student.get("is_in_room", False)
            
            if is_blocked:
                name_text = f"🔒 {name_text}"
            
            name_label = QLabel(name_text)
            name_label.setStyleSheet("font-weight: 600; color: #000000; font-size: 12px;")

            student_layout.addWidget(avatar_label)
            student_layout.addWidget(name_label)
            student_layout.addStretch()
            self.students_table.setCellWidget(row, 0, student_widget)
            
            # Load avatar asynchronously
            self.load_student_avatar(row, student)

            # Username
            username_item = QTableWidgetItem(f"@{student.get('username', '')}")
            username_item.setFlags(username_item.flags() & ~Qt.ItemIsEditable)
            username_item.setForeground(QBrush(QColor("#000000")))
            self.students_table.setItem(row, 1, username_item)

            # Join Date
            if is_blocked:
                join_item = QTableWidgetItem("Blocked")
            else:
                join_item = QTableWidgetItem("Active member")
            join_item.setFlags(join_item.flags() & ~Qt.ItemIsEditable)
            join_item.setForeground(QBrush(QColor("#000000")))
            self.students_table.setItem(row, 2, join_item)

            # Last Active (placeholder)
            active_item = QTableWidgetItem("-")
            active_item.setFlags(active_item.flags() & ~Qt.ItemIsEditable)
            active_item.setForeground(QBrush(QColor("#000000")))
            self.students_table.setItem(row, 3, active_item)

            # ===== STATUS BADGE =====
            status_widget = QWidget()
            status_layout = QHBoxLayout(status_widget)
            status_layout.setContentsMargins(0, 0, 0, 0)
            status_label = QLabel()
            
            if is_blocked:
                # BLOCKED - Show red badge
                status_label.setText(self.tr('status_blocked'))
                status_label.setStyleSheet("""
                    background-color: rgba(245, 101, 101, 0.15);
                    color: #c53030;
                    border-radius: 10px;
                    padding: 3px 10px;
                    font-size: 10px;
                    font-weight: 600;
                """)
            elif is_in_room:
                # Active in room
                status_label.setText(self.tr('status_active'))
                status_label.setStyleSheet("""
                    background-color: rgba(72, 187, 120, 0.15);
                    color: #276749;
                    border-radius: 10px;
                    padding: 3px 10px;
                    font-size: 10px;
                    font-weight: 600;
                """)
            else:
                # Not in room (should rarely happen)
                status_label.setText(self.tr('status_not_in_room'))
                status_label.setStyleSheet("""
                    background-color: rgba(156, 163, 175, 0.15);
                    color: #4a5568;
                    border-radius: 10px;
                    padding: 3px 10px;
                    font-size: 10px;
                    font-weight: 600;
                """)
                
            status_layout.addWidget(status_label)
            status_layout.addStretch()
            self.students_table.setCellWidget(row, 4, status_widget)

            # ===== ACTION BUTTONS =====
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(0, 0, 0, 0)
            action_layout.setSpacing(6)

            if is_blocked:
                # Show Unblock button for blocked students
                unblock_btn = QPushButton(self.tr('btn_unblock'))
                unblock_btn.setCursor(Qt.PointingHandCursor)
                unblock_btn.setFixedHeight(28)
                unblock_btn.setStyleSheet("""
                    QPushButton {
                        background: #28a745;
                        color: white;
                        border: none;
                        border-radius: 10px;
                        padding: 4px 14px;
                        font-size: 10px;
                        font-weight: 600;
                    }
                    QPushButton:hover { background: #34ce57; }
                """)
                unblock_btn.clicked.connect(lambda checked=False, s=student: self.unblock_student(s))
                action_layout.addWidget(unblock_btn)
                
            elif is_in_room:
                # Show ONLY Block button for active students (KICK REMOVED)
                block_btn = QPushButton(self.tr('btn_block'))
                block_btn.setCursor(Qt.PointingHandCursor)
                block_btn.setFixedHeight(28)
                block_btn.setStyleSheet("""
                    QPushButton {
                        background: #dc3545;
                        color: white;
                        border: none;
                        border-radius: 10px;
                        padding: 4px 14px;
                        font-size: 10px;
                        font-weight: 600;
                    }
                    QPushButton:hover { background: #e5535d; }
                """)
                block_btn.clicked.connect(lambda checked=False, s=student: self.block_student(s))
                action_layout.addWidget(block_btn)
                
            elif not is_in_room and not is_blocked:
                # Show Add button for students not in room
                add_btn = QPushButton(self.tr('btn_add_to_room'))
                add_btn.setCursor(Qt.PointingHandCursor)
                add_btn.setFixedHeight(28)
                add_btn.setStyleSheet("""
                    QPushButton {
                        background: #4f46e5;
                        color: white;
                        border: none;
                        border-radius: 10px;
                        padding: 4px 14px;
                        font-size: 10px;
                        font-weight: 600;
                    }
                    QPushButton:hover { background: #6366f1; }
                """)
                add_btn.clicked.connect(lambda checked=False, s=student: self.add_student_to_room(s))
                action_layout.addWidget(add_btn)

            action_layout.addStretch()
            self.students_table.setCellWidget(row, 5, action_widget)

    def block_student(self, student):
        """Block a student from the current room via API."""
        if not student:
            return
            
        student_name = student.get('display_name') or student.get('username', 'Unknown')
        
        reply = QMessageBox.question(
            self, self.tr('dialog_confirm_block_title'),
            self.tr('dialog_confirm_block', name=student_name, room=self.current_room),
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            headers = get_auth_headers()
            url = f"{API_BASE_URL}/api/room/{self.current_room}/block"
            
            try:
                response = requests.post(url, headers=headers, 
                                        json={"student_id": student["id"]}, timeout=10, verify=False)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("success"):
                        self.toast.show_message(self.tr('toast_blocked', name=student_name), "success")
                        self.load_students()  # Refresh the list
                    else:
                        self.toast.show_message(self.tr('toast_error', error=data.get('error', 'Unknown error')), "error")
                elif response.status_code == 403:
                    self.toast.show_message(self.tr('toast_forbidden'), "error")
                    QMessageBox.warning(self, "Access Denied", self.tr('error_forbidden'))
                else:
                    self.toast.show_message(self.tr('toast_http_error', code=response.status_code), "error")
            except Exception as e:
                self.toast.show_message(self.tr('toast_error', error=str(e)), "error")

    def unblock_student(self, student):
        """Unblock a student from the current room via API."""
        if not student:
            return
            
        student_name = student.get('display_name') or student.get('username', 'Unknown')
        
        reply = QMessageBox.question(
            self, self.tr('dialog_confirm_unblock_title'),
            self.tr('dialog_confirm_unblock', name=student_name, room=self.current_room),
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            headers = get_auth_headers()
            url = f"{API_BASE_URL}/api/room/{self.current_room}/unblock"
            
            try:
                response = requests.post(url, headers=headers, 
                                        json={"student_id": student["id"]}, timeout=10, verify=False)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("success"):
                        self.toast.show_message(self.tr('toast_unblocked', name=student_name), "success")
                        self.load_students()  # Refresh the list
                    else:
                        self.toast.show_message(self.tr('toast_error', error=data.get('error', 'Unknown error')), "error")
                elif response.status_code == 403:
                    self.toast.show_message(self.tr('toast_forbidden'), "error")
                    QMessageBox.warning(self, "Access Denied", self.tr('error_forbidden'))
                else:
                    self.toast.show_message(self.tr('toast_http_error', code=response.status_code), "error")
            except Exception as e:
                self.toast.show_message(self.tr('toast_error', error=str(e)), "error")

    def add_student_to_room(self, student):
        """Add a student back to the room."""
        if not student:
            return
            
        student_name = student.get('display_name') or student.get('username', 'Unknown')
        
        reply = QMessageBox.question(
            self, self.tr('dialog_confirm_add_title'),
            self.tr('dialog_confirm_add', name=student_name, room=self.current_room),
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            headers = get_auth_headers()
            url = f"{API_BASE_URL}/api/room/{self.current_room}/add-student"
            
            try:
                response = requests.post(url, headers=headers, 
                                        json={"student_id": student["id"]}, timeout=10, verify=False)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("success"):
                        self.toast.show_message(self.tr('toast_added', name=student_name), "success")
                        self.load_students()  # Refresh the list
                    else:
                        self.toast.show_message(self.tr('toast_error', error=data.get('error', 'Unknown error')), "error")
                elif response.status_code == 403:
                    if "blocked" in response.text.lower():
                        self.toast.show_message(self.tr('toast_blocked_error', name=student_name), "error")
                    else:
                        self.toast.show_message(self.tr('toast_forbidden'), "error")
                else:
                    self.toast.show_message(self.tr('toast_http_error', code=response.status_code), "error")
            except Exception as e:
                self.toast.show_message(self.tr('toast_error', error=str(e)), "error")


def main():
    import requests  # Ensure requests is imported
    
    app = QApplication(sys.argv)
    font = QFont("Segoe UI", 10)
    font.setHintingPreference(QFont.PreferNoHinting)
    app.setFont(font)

    window = TeacherDashboard()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()