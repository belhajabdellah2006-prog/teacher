# ui.py - Complete file with Korean/English language switcher for all UI including Feedback
import sys
import json
import urllib.request
import urllib.error
import ssl
import re
from typing import Optional, Dict, Any
from PySide6.QtCore import (
    Qt, QPoint, Signal, QPropertyAnimation, Property, QEasingCurve, QTimer, QRect
)
from PySide6.QtGui import (
    QPainter, QPainterPath, QColor, QLinearGradient, QBrush, QRadialGradient,
    QPen, QFont, QResizeEvent, QMouseEvent
)
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QFrame, QPushButton, QSizePolicy, QGraphicsDropShadowEffect,
    QButtonGroup, QTextEdit, QScrollArea, QDialog, QMessageBox,
    QGraphicsOpacityEffect, QStackedWidget, QFileDialog, QProgressBar
)

# Import token manager for authentication
from token_manager import (
    get_token, get_current_room, get_username, is_authenticated,
    get_available_rooms
)

# Import the embedded graph widget from graph.py

# Import PDF Viewer
from pdfviewer.pdfviewer import PDFViewer

# Import Browser
from Browser.browser import BrowserWindow

# ---------- SSL Configuration ----------
ssl._create_default_https_context = ssl._create_unverified_context

# ---------- Configuration ----------
SERVER_BASE = "https://127.0.0.1:8443"

# ========== TRANSLATIONS ==========
TRANSLATIONS = {
    'en': {
        # Dashboard
        'window_title': "Paltigo",
        'logo_text': "Teacher Studio",
        'overview_text': "Overview",
        'tab_company': "Whiteboard",
        'tab_personal': "PDF Viewer",
        'tab_browser': "Browser",
        # Feedback
        'feedback_title': "Share your voice",
        'feedback_subtitle': "We will take your suggestions into consideration. Thank you.",
        'feedback_category': "🏷 Category",
        'feedback_message': "✏️ Your message",
        'feedback_placeholder': "What's on your mind? Ideas, criticism, praise — all welcome.",
        'feedback_char_counter': "{current} / 500 characters",
        'feedback_send': "Send feedback",
        'feedback_not_authenticated': "Not authenticated",
        'feedback_login_first': "Please login first",
        'feedback_secure_footer': "💬 Secure & encrypted — your voice shapes tomorrow",
        'feedback_choose_category': "🏷️ Choose category",
        'feedback_write_message': "✏️ Write a message",
        'feedback_max_chars': "📏 Max 500 chars",
        'feedback_thanks': "🎉 Thanks! Your {category} feedback has been recorded securely.",
        # Recent Feedback
        'recent_feedback_title': "📋 Recent Feedback",
        # Category chips
        'category_feature': "💎 Feature",
        'category_bug': "🐛 Bug",
        'category_ux': "🎨 UX",
        'category_general': "💬 General",
        # Details popup
        'details_title': "Feedback Details",
        'details_posted_by': "👤 Posted by: {username}",
        'details_likes': "❤️ {count} likes",
        # Toast messages
        'toast_login_first': "Please login first",
        'toast_select_category': "Select a feedback category",
        'toast_write_feedback': "Please write your feedback",
        'toast_message_too_long': "Message too long ({length}/500)",
        'toast_thanks': "🎉 Thanks! Your {category} feedback has been recorded securely.",
        # Chat panel
        'chat_title': "Messages",
        'chat_footer': "Stay connected with your conversations",
        'chat_not_available': "Chat module not available\n\nPlease make sure chat.py exists in the chat folder.",
        'chat_tooltip': "Chat",
        'language_toggle': "한국어",
        # Dock buttons
        'dock_analytics': "Analytics",
        'dock_statistics': "Statistics",
        'dock_schedule': "Schedule",
        'dock_night_mode': "Night Mode",
        'dock_favorites': "Favorites",
        'dock_messages': "Messages",
        'dock_whiteboard': "Whiteboard",
        'dock_quiz': "Quiz",
        'dock_student_manager': "StudentManager",
        'dock_poll': "Poll",
        'dock_ai_dashboard': "AI Dashboard",
        'dock_feedback': "Feedback",
        'dock_account': "Account",
        'dock_quiz_viewer': "QuizViewer",
        # Placeholder messages
        'placeholder_selected': "You selected the {section} section. This area would display relevant content.",
        # Logout
        'logout_tooltip': "Logout",
        # Search/Notifications
        'search_tooltip': "Search",
        'notifications_tooltip': "Notifications",
        # Tab tooltips
        'tab_company_tooltip': "Whiteboard - Collaborate with your team",
        'tab_personal_tooltip': "PDF Viewer - Read your documents",
        'tab_browser_tooltip': "Web Browser - Surf the web",
    },
    'ko': {
        # Dashboard
        'window_title': "Paltigo",
        'logo_text': "Teacher Studio",
        'overview_text': "개요",
        'tab_company': "화이트보드",
        'tab_personal': "PDF 뷰어",
        'tab_browser': "브라우저",
        # Feedback
        'feedback_title': "의견을 공유하세요",
        'feedback_subtitle': "귀하의 제안을 검토하겠습니다. 감사합니다.",
        'feedback_category': "🏷 카테고리",
        'feedback_message': "✏️ 메시지",
        'feedback_placeholder': "무슨 생각을 하고 계신가요? 아이디어, 비판, 칭찬 — 모두 환영합니다.",
        'feedback_char_counter': "{current} / 500자",
        'feedback_send': "피드백 보내기",
        'feedback_not_authenticated': "인증되지 않음",
        'feedback_login_first': "먼저 로그인하세요",
        'feedback_secure_footer': "💬 안전하고 암호화됨 — 당신의 목소리가 미래를 만듭니다",
        'feedback_choose_category': "🏷️ 카테고리 선택",
        'feedback_write_message': "✏️ 메시지 작성",
        'feedback_max_chars': "📏 최대 500자",
        'feedback_thanks': "🎉 감사합니다! {category} 피드백이 안전하게 기록되었습니다.",
        # Recent Feedback
        'recent_feedback_title': "📋 최근 피드백",
        # Category chips
        'category_feature': "💎 기능",
        'category_bug': "🐛 버그",
        'category_ux': "🎨 사용자 경험",
        'category_general': "💬 일반",
        # Details popup
        'details_title': "피드백 상세",
        'details_posted_by': "👤 작성자: {username}",
        'details_likes': "❤️ {count} 좋아요",
        # Toast messages
        'toast_login_first': "먼저 로그인하세요",
        'toast_select_category': "피드백 카테고리를 선택하세요",
        'toast_write_feedback': "피드백을 작성해주세요",
        'toast_message_too_long': "메시지가 너무 깁니다 ({length}/500)",
        'toast_thanks': "🎉 감사합니다! {category} 피드백이 안전하게 기록되었습니다.",
        # Chat panel
        'chat_title': "메시지",
        'chat_footer': "대화와 연결을 유지하세요",
        'chat_not_available': "채팅 모듈을 사용할 수 없습니다\n\nchat 폴더에 chat.py 파일이 있는지 확인하세요.",
        'chat_tooltip': "채팅",
        'language_toggle': "English",
        # Dock buttons
        'dock_analytics': "분석",
        'dock_statistics': "통계",
        'dock_schedule': "일정",
        'dock_night_mode': "야간 모드",
        'dock_favorites': "즐겨찾기",
        'dock_messages': "메시지",
        'dock_whiteboard': "화이트보드",
        'dock_quiz': "퀴즈",
        'dock_student_manager': "학생 관리",
        'dock_poll': "투표",
        'dock_ai_dashboard': "AI 대시보드",
        'dock_feedback': "피드백",
        'dock_account': "계정",
        'dock_quiz_viewer': "퀴즈 뷰어",
        # Placeholder messages
        'placeholder_selected': "{section} 섹션을 선택하셨습니다. 이 영역에 관련 콘텐츠가 표시됩니다.",
        # Logout
        'logout_tooltip': "로그아웃",
        # Search/Notifications
        'search_tooltip': "검색",
        'notifications_tooltip': "알림",
        # Tab tooltips
        'tab_company_tooltip': "화이트보드 - 팀과 협업하세요",
        'tab_personal_tooltip': "PDF 뷰어 - 문서를 읽으세요",
        'tab_browser_tooltip': "웹 브라우저 - 인터넷을 탐색하세요",
    }
}


# ============ HELPER: TRANSLATION UTILITY ============
def get_translation(lang, key, **kwargs):
    """Get translated text with formatting."""
    text = TRANSLATIONS.get(lang, TRANSLATIONS['en']).get(key, key)
    if kwargs:
        return text.format(**kwargs)
    return text


# ============ HELPER: SVG PATH PARSER ============
def parse_svg_path(path_str: str) -> QPainterPath:
    """
    Convert an SVG path string into a QPainterPath.
    Handles absolute commands: M, L, H, V, C, and Z.
    """
    # Tokenize: commands and numbers
    tokens = re.findall(r'[MmLlHhVvCcSsQqTtAaZz]|[-+]?\d*\.?\d+', path_str)
    path = QPainterPath()
    current_x = current_y = 0.0
    i = 0
    while i < len(tokens):
        token = tokens[i]
        if token in ('M', 'm', 'L', 'l', 'H', 'h', 'V', 'v', 'C', 'c', 'Z', 'z'):
            cmd = token
            i += 1
            if cmd in ('M', 'm'):
                x = float(tokens[i]); y = float(tokens[i+1]); i += 2
                if cmd == 'M':
                    path.moveTo(x, y)
                    current_x, current_y = x, y
                else:  # relative
                    path.moveTo(current_x + x, current_y + y)
                    current_x += x; current_y += y
            elif cmd in ('L', 'l'):
                x = float(tokens[i]); y = float(tokens[i+1]); i += 2
                if cmd == 'L':
                    path.lineTo(x, y)
                    current_x, current_y = x, y
                else:
                    path.lineTo(current_x + x, current_y + y)
                    current_x += x; current_y += y
            elif cmd in ('H', 'h'):
                x = float(tokens[i]); i += 1
                if cmd == 'H':
                    path.lineTo(x, current_y)
                    current_x = x
                else:
                    path.lineTo(current_x + x, current_y)
                    current_x += x
            elif cmd in ('V', 'v'):
                y = float(tokens[i]); i += 1
                if cmd == 'V':
                    path.lineTo(current_x, y)
                    current_y = y
                else:
                    path.lineTo(current_x, current_y + y)
                    current_y += y
            elif cmd in ('C', 'c'):
                x1 = float(tokens[i]); y1 = float(tokens[i+1]); i += 2
                x2 = float(tokens[i+2]); y2 = float(tokens[i+3]); i += 2
                x = float(tokens[i]); y = float(tokens[i+1]); i += 2
                if cmd == 'C':
                    path.cubicTo(x1, y1, x2, y2, x, y)
                    current_x, current_y = x, y
                else:
                    path.cubicTo(current_x + x1, current_y + y1,
                                 current_x + x2, current_y + y2,
                                 current_x + x, current_y + y)
                    current_x += x; current_y += y
            elif cmd in ('Z', 'z'):
                path.closeSubpath()
        else:
            # skip unexpected tokens
            i += 1
    return path


# ============= FEEDBACK CODE START =============

# ---------- 1. Background (No color) ----------
class OrbBackground(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background: #f0f0f0;")


# ---------- 2. Category Chips ----------
class CategoryChips(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._parent = parent
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)
        layout.setSpacing(10)
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._rebuild_chips()
    
    def _get_lang(self):
        """Get current language from parent chain."""
        # Try to get from parent
        parent = self._parent
        while parent:
            if hasattr(parent, 'current_language'):
                return parent.current_language
            parent = parent.parent()
        return 'en'
    
    def _rebuild_chips(self):
        """Rebuild category chips with current language."""
        # Clear existing buttons
        for btn in self._group.buttons():
            self._group.removeButton(btn)
            btn.deleteLater()
        # Clear layout
        while self.layout().count():
            item = self.layout().takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        lang = self._get_lang()
        
        options = [
            ("feature request", get_translation(lang, 'category_feature')),
            ("bug report", get_translation(lang, 'category_bug')),
            ("user experience", get_translation(lang, 'category_ux')),
            ("general", get_translation(lang, 'category_general')),
        ]
        for value, text in options:
            btn = QPushButton(text)
            btn.setCheckable(True)
            btn.setFixedHeight(48)
            btn.setStyleSheet("""
                QPushButton {
                    background: #ffffff;
                    border:1.5px solid #d0d0d0;
                    border-radius:24px; padding:12px 22px;
                    font-weight:600; font-size:13px; color:#333333;
                }
                QPushButton:hover { background: #f5f5f5; border-color:#999999; }
                QPushButton:checked {
                    background: #333333;
                    border-color:transparent; color:white;
                }
            """)
            self._group.addButton(btn)
            self.layout().addWidget(btn)
            btn.setProperty("category_value", value)
        self.layout().addStretch()
    
    def set_parent(self, parent):
        self._parent = parent
        self._rebuild_chips()

    def selected_category(self):
        btn = self._group.checkedButton()
        return btn.property("category_value") if btn else None

    def clear(self):
        btn = self._group.checkedButton()
        if btn:
            self._group.setExclusive(False)
            btn.setChecked(False)
            self._group.setExclusive(True)


# ---------- 3. Shake Button ----------
class ShakeButton(QPushButton):
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self._parent = parent
        self._original_pos = None
        self._error_timer = QTimer(self)
        self._error_timer.timeout.connect(self._restore_button)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(50)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setOffset(0,6)
        shadow.setColor(QColor(0,0,0,80))
        self.setGraphicsEffect(shadow)
        self._normal_style = """
            QPushButton {
                background: #333333;
                border:none; border-radius:25px; padding:12px;
                font-weight:700; font-size:15px; color:white;
            }
            QPushButton:hover { background: #555555; }
        """
        self.setStyleSheet(self._normal_style)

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

    def set_error_mode(self, text, duration=2600):
        self.setText(text)
        self.setStyleSheet("""
            QPushButton {
                background: #cc0000;
                border:none; border-radius:25px; padding:12px;
                font-weight:700; font-size:15px; color:white;
            }
        """)
        self._shake()
        self._error_timer.start(duration)

    def _shake(self):
        if not hasattr(self, '_shake_phase'):
            self._shake_phase = 0
            self._original_pos = self.pos()
            self._shake_timer = QTimer(self)
            self._shake_timer.timeout.connect(self._shake_step)
            self._shake_timer.start(40)
        else:
            self._shake_phase = 0

    def _shake_step(self):
        offsets = [0,4,-4,3,-3,2,-2,1,-1,0]
        if self._shake_phase < len(offsets):
            dx = offsets[self._shake_phase]
            if self._original_pos:
                self.move(self._original_pos.x()+dx, self._original_pos.y())
            self._shake_phase += 1
        else:
            self._shake_timer.stop()
            if self._original_pos:
                self.move(self._original_pos)

    def _restore_button(self):
        self._error_timer.stop()
        self.setText(self.tr('feedback_send'))
        self.setStyleSheet(self._normal_style)
        if self._original_pos:
            self.move(self._original_pos)


# ---------- 4. Toast ----------
class Toast(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._parent = parent
        self.setFixedHeight(44)
        self.setStyleSheet("""
            background:rgba(50,50,50,0.9);
            border-radius:22px;
            padding:6px 14px;
            font-weight:500;
            font-size:13px;
            color:#f1f5f9;
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14,0,10,0)
        self.msg_label = QLabel()
        self.msg_label.setStyleSheet("color:white;")
        layout.addWidget(self.msg_label)
        layout.addStretch()
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(22,22)
        close_btn.setStyleSheet("border:none; color:#cbd5e1; font-size:14px; background:transparent;")
        close_btn.clicked.connect(self.hide_toast)
        layout.addWidget(close_btn)
        self._opacity_effect = QGraphicsOpacityEffect(self)
        self._opacity_effect.setOpacity(0.0)
        self.setGraphicsEffect(self._opacity_effect)
        self.hide()
        self._fade_anim = QPropertyAnimation(self._opacity_effect, b"opacity")
        self._fade_anim.setDuration(300)
        self._fade_anim.setEasingCurve(QEasingCurve.InOutCubic)
        self._auto_hide_timer = QTimer(self)
        self._auto_hide_timer.setSingleShot(True)
        self._auto_hide_timer.timeout.connect(self.fade_out)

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

    def show_message(self, text, is_error=False):
        self.msg_label.setText(text)
        if is_error:
            self.setStyleSheet("""
                background:rgba(80,30,30,0.9);
                border-left:4px solid #ff4444;
                border-radius:22px;
                padding:6px 14px;
                font-weight:500;
                font-size:13px;
                color:#f1f5f9;
            """)
        else:
            self.setStyleSheet("""
                background:rgba(50,50,50,0.9);
                border-left:4px solid #44cc88;
                border-radius:22px;
                padding:6px 14px;
                font-weight:500;
                font-size:13px;
                color:#f1f5f9;
            """)
        self.show()
        self._fade_anim.setStartValue(0.0)
        self._fade_anim.setEndValue(1.0)
        self._fade_anim.start()
        self._auto_hide_timer.start(4500)

    def fade_out(self):
        self._fade_anim.setStartValue(1.0)
        self._fade_anim.setEndValue(0.0)
        self._fade_anim.start()

    def hide_toast(self):
        self._opacity_effect.setOpacity(0.0)
        self.hide()


# ---------- 5. Popup ----------
class FeedbackDetailPopup(QDialog):
    def __init__(self, username, category, message, time, love_count, parent=None):
        super().__init__(parent)
        self._parent = parent
        self.setWindowTitle(self.tr('details_title'))
        self.setFixedSize(450, 350)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        container = QFrame(self)
        container.setObjectName("pop")
        container.setGeometry(0, 0, 450, 350)
        container.setStyleSheet("""
            #pop {
                background: #ffffff;
                border-radius: 28px;
                border: 2px solid #e0e0e0;
            }
        """)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setOffset(0, 10)
        shadow.setColor(QColor(0, 0, 0, 80))
        container.setGraphicsEffect(shadow)
        l = QVBoxLayout(container)
        l.setContentsMargins(28, 24, 28, 24)
        l.setSpacing(16)
        h = QHBoxLayout()
        icons = {"feature request": "💎", "bug report": "🐛", "user experience": "🎨", "general": "💬"}
        icon = icons.get(category, "💬")
        il = QLabel(icon)
        il.setFixedSize(44, 44)
        il.setAlignment(Qt.AlignCenter)
        il.setStyleSheet("background:rgba(0,0,0,0.05); border-radius:14px; font-size:24px;")
        h.addWidget(il)
        cl = QLabel(category.replace("_", " ").title())
        cl.setStyleSheet("font-size:18px; font-weight:700; color:#444444;")
        h.addWidget(cl)
        h.addStretch()
        cb = QPushButton("✕")
        cb.setFixedSize(32, 32)
        cb.setStyleSheet("""
            background: rgba(0, 0, 0, 0.05);
            border: none;
            border-radius: 16px;
            font-size: 16px;
            color: #666;
            font-weight: 700;
        """)
        cb.clicked.connect(self.close)
        h.addWidget(cb)
        l.addLayout(h)
        
        user_label = QLabel(self.tr('details_posted_by', username=username))
        user_label.setStyleSheet("font-size: 12px; color: #666666; padding: 4px 0;")
        l.addWidget(user_label)
        
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background: rgba(0, 0, 0, 0.08);")
        l.addWidget(sep)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea { border: none; background: transparent; }
            QScrollBar:vertical {
                width: 8px;
                background: rgba(200, 200, 220, 0.15);
                border-radius: 4px;
                margin: 2px;
            }
            QScrollBar::handle:vertical {
                background: #999999;
                border-radius: 4px;
                min-height: 35px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0;
                background: none;
                border: none;
            }
        """)
        mw = QWidget()
        ml = QVBoxLayout(mw)
        ml.setContentsMargins(0, 0, 0, 0)
        msg_label = QLabel(message)
        msg_label.setWordWrap(True)
        msg_label.setStyleSheet("font-size:14px; color:#333333; font-weight:500; line-height:1.6; padding:8px;")
        ml.addWidget(msg_label)
        ml.addStretch()
        scroll.setWidget(mw)
        l.addWidget(scroll)
        f = QHBoxLayout()
        tl = QLabel(f"🕒 {time}")
        tl.setStyleSheet("font-size:11px; color:#999999; font-weight:500;")
        f.addWidget(tl)
        f.addStretch()
        ll = QLabel(self.tr('details_likes', count=love_count))
        ll.setStyleSheet("""
            font-size:12px;
            color:#cc4444;
            font-weight:600;
            background: rgba(255, 200, 200, 0.3);
            border-radius:12px;
            padding:4px 12px;
        """)
        f.addWidget(ll)
        l.addLayout(f)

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


# ---------- 6. Feedback Item ----------
class FeedbackItem(QFrame):
    loveToggled = Signal(str)

    def __init__(self, fb_id, username, category, message, time, likes, liked=False, parent=None):
        super().__init__(parent)
        self._parent = parent
        self.fb_id = fb_id
        self.username = username
        self.category = category
        self.full_message = message
        self.time_label = time
        self.love_count = likes
        self.user_liked = liked

        self.setStyleSheet("""
            QFrame {
                background: #ffffff;
                border-radius: 16px;
                border: 1px solid #e0e0e0;
            }
            QFrame:hover {
                background: #f8f8f8;
            }
        """)
        self.setCursor(Qt.PointingHandCursor)
        ml = QVBoxLayout(self)
        ml.setContentsMargins(14, 12, 14, 12)
        ml.setSpacing(8)
        
        top = QHBoxLayout()
        icons = {"feature request": "💎", "bug report": "🐛", "user experience": "🎨", "general": "💬"}
        il = QLabel(icons.get(category, "💬"))
        il.setFixedSize(32, 32)
        il.setAlignment(Qt.AlignCenter)
        il.setStyleSheet("background: rgba(0,0,0,0.05); border-radius: 10px; font-size: 16px; border: none;")
        top.addWidget(il)
        
        info_label = QLabel(f"👤 {username}  •  {category.replace('_', ' ').title()}")
        info_label.setStyleSheet("font-size: 11px; font-weight: 700; color: #555555; background: transparent; border: none;")
        top.addWidget(info_label, alignment=Qt.AlignVCenter)
        
        top.addStretch()
        
        self.time_display = QLabel(time)
        self.time_display.setStyleSheet("font-size: 9px; color: #999999; background: transparent; border: none;")
        top.addWidget(self.time_display)
        
        self.love_btn = QPushButton(f"❤️ {likes}")
        self.love_btn.setFixedHeight(26)
        self.love_btn.setCursor(Qt.PointingHandCursor)
        self._update_love_style()
        self.love_btn.clicked.connect(self._on_love)
        top.addWidget(self.love_btn)
        ml.addLayout(top)
        
        self.msg_label = QLabel()
        self.msg_label.setWordWrap(True)
        self.msg_label.setStyleSheet("font-size: 12px; color: #333333; font-weight: 500; background: transparent; padding: 4px 0; border: none;")
        self.msg_label.setText(self.full_message[:80] + "..." if len(self.full_message) > 80 else self.full_message)
        ml.addWidget(self.msg_label)

    def _update_love_style(self):
        if self.user_liked:
            self.love_btn.setStyleSheet("""
                QPushButton {
                    background: rgba(255, 100, 100, 0.5);
                    border: none;
                    border-radius: 13px;
                    padding: 2px 10px;
                    font-size: 11px;
                    font-weight: 600;
                    color: #cc4444;
                }
                QPushButton:hover {
                    background: rgba(255, 100, 100, 0.7);
                }
            """)
        else:
            self.love_btn.setStyleSheet("""
                QPushButton {
                    background: rgba(255, 200, 200, 0.4);
                    border: none;
                    border-radius: 13px;
                    padding: 2px 10px;
                    font-size: 11px;
                    font-weight: 600;
                    color: #cc4444;
                }
                QPushButton:hover {
                    background: rgba(255, 200, 200, 0.6);
                }
            """)

    def _on_love(self):
        self.loveToggled.emit(self.fb_id)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and not self.love_btn.underMouse():
            self.show_detail()
        super().mousePressEvent(event)

    def show_detail(self):
        popup = FeedbackDetailPopup(
            self.username,
            self.category,
            self.full_message,
            self.time_label,
            self.love_count,
            self.window()
        )
        popup.move(
            self.window().x() + (self.window().width() - popup.width()) // 2,
            self.window().y() + (self.window().height() - popup.height()) // 2
        )
        popup.exec()


# ---------- 7. Sidebar (Recent Feedback with Infinite Scroll) ----------
class RecentFeedbackPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._parent = parent
        self.setObjectName("sidebar")
        self.setMinimumWidth(280)
        self.setMaximumWidth(420)
        self.setAttribute(Qt.WA_StyledBackground, False)
        self.feedbacks = []
        self.offset = 0
        self.limit = 10  # Load 10 items at a time for infinite scroll
        self.loading = False
        self.all_loaded = False

        l = QVBoxLayout(self)
        l.setContentsMargins(16, 24, 16, 24)
        l.setSpacing(12)
        h = QHBoxLayout()
        self.title_label = QLabel(self.tr('recent_feedback_title'))
        self.title_label.setStyleSheet("font-size: 16px; font-weight: 700; color: #333333; background: transparent;")
        h.addWidget(self.title_label)
        h.addStretch()
        self.count_badge = QLabel("0")
        self.count_badge.setFixedSize(32, 32)
        self.count_badge.setAlignment(Qt.AlignCenter)
        self.count_badge.setStyleSheet("""
            QLabel {
                background: #444444;
                border-radius: 16px;
                font-size: 12px;
                font-weight: 700;
                color: white;
                border: none;
            }
        """)
        h.addWidget(self.count_badge)
        l.addLayout(h)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                width: 8px;
                background: rgba(200, 200, 220, 0.15);
                border-radius: 4px;
                margin: 2px;
            }
            QScrollBar::handle:vertical {
                background: #999999;
                border-radius: 4px;
                min-height: 35px;
            }
            QScrollBar::handle:vertical:hover {
                background: #777777;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0;
                background: none;
                border: none;
            }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
                background: transparent;
            }
        """)
        self.items_widget = QWidget()
        self.items_layout = QVBoxLayout(self.items_widget)
        self.items_layout.setContentsMargins(0, 0, 0, 0)
        self.items_layout.setSpacing(10)
        self.items_layout.addStretch()
        self.scroll.setWidget(self.items_widget)
        l.addWidget(self.scroll)

        # Connect scroll event for infinite loading
        self.scroll.verticalScrollBar().valueChanged.connect(self._on_scroll)
        
        # Initial fetch
        self._fetch_feedbacks()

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

    def update_ui_texts(self):
        """Update UI texts when language changes."""
        self.title_label.setText(self.tr('recent_feedback_title'))

    def _fetch_feedbacks(self):
        """Fetch feedbacks from server with pagination."""
        if self.loading or self.all_loaded:
            return
        
        token = get_token()
        room = get_current_room()
        
        if not token or not room:
            return
        
        self.loading = True
        try:
            # Include pagination parameters
            url = f"{SERVER_BASE}/feedbacks?room={room}&offset={self.offset}&limit={self.limit}"
            
            req = urllib.request.Request(url)
            req.add_header('Authorization', f'Bearer {token}')
            req.add_header('X-Room', room)
            
            with urllib.request.urlopen(req, context=ssl._create_unverified_context()) as resp:
                data = json.loads(resp.read())
            
            # If no data returned, all feedbacks are loaded
            if not data:
                self.all_loaded = True
                self.loading = False
                return
            
            # Add new feedback items
            for fb in data:
                item = FeedbackItem(
                    fb["id"],
                    fb.get("username", "Anonymous"),
                    fb["category"],
                    fb["message"],
                    fb["time"],
                    fb["likes"],
                    liked=fb.get("liked_by_user", False),
                    parent=self._parent
                )
                self.feedbacks.append(item)
                # Insert before the stretch
                self.items_layout.insertWidget(self.items_layout.count() - 1, item)
                item.loveToggled.connect(self.toggle_like)
            
            # Update offset for next page
            self.offset += len(data)
            self._update_badge()
            
            # If fewer items returned than limit, all are loaded
            if len(data) < self.limit:
                self.all_loaded = True
            
        except Exception as e:
            print(f"Fetch error: {e}")
            # If there's an error, don't keep retrying
            self.all_loaded = True
        finally:
            self.loading = False

    def _on_scroll(self, value):
        """Handle scroll events for infinite loading."""
        sb = self.scroll.verticalScrollBar()
        # Load more when user scrolls near the bottom (within 50px)
        if sb.maximum() - value <= 50 and not self.loading and not self.all_loaded:
            self._fetch_feedbacks()

    def add_feedback(self, category, message):
        """Add a new feedback and refresh the list."""
        token = get_token()
        room = get_current_room()
        
        if not token or not room:
            return
        
        try:
            data = json.dumps({
                "room": room,
                "category": category,
                "message": message
            }).encode()
            
            req = urllib.request.Request(f"{SERVER_BASE}/feedback", data=data, method='POST')
            req.add_header('Authorization', f'Bearer {token}')
            req.add_header('Content-Type', 'application/json')
            req.add_header('X-Room', room)
            
            with urllib.request.urlopen(req, context=ssl._create_unverified_context()) as resp:
                resp_data = json.loads(resp.read())
            
            # Reset and reload from beginning
            self._clear_feedbacks()
            self.offset = 0
            self.all_loaded = False
            self._fetch_feedbacks()
            
        except Exception as e:
            print(f"Submit error: {e}")

    def toggle_like(self, feedback_id):
        """Toggle like status for a feedback."""
        token = get_token()
        room = get_current_room()
        
        if not token or not room:
            return
        
        try:
            data = json.dumps({
                "room": room,
                "feedback_id": feedback_id
            }).encode()
            
            req = urllib.request.Request(f"{SERVER_BASE}/like", data=data, method='POST')
            req.add_header('Authorization', f'Bearer {token}')
            req.add_header('Content-Type', 'application/json')
            req.add_header('X-Room', room)
            
            with urllib.request.urlopen(req, context=ssl._create_unverified_context()) as resp:
                resp_data = json.loads(resp.read())
            
            # Update the specific feedback item
            for item in self.feedbacks:
                if item.fb_id == feedback_id:
                    item.love_count = resp_data["likes"]
                    item.user_liked = resp_data["action"] == "liked"
                    item.love_btn.setText(f"❤️ {item.love_count}")
                    item._update_love_style()
                    break
                    
        except Exception as e:
            print(f"Like error: {e}")

    def _clear_feedbacks(self):
        """Clear all feedback items."""
        for item in self.feedbacks:
            self.items_layout.removeWidget(item)
            item.deleteLater()
        self.feedbacks.clear()
        self._update_badge()

    def _update_badge(self):
        """Update the badge count."""
        self.count_badge.setText(str(len(self.feedbacks)))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        path.addRoundedRect(self.rect().adjusted(0, 0, -1, -1), 32, 32)
        painter.fillPath(path, QColor(255, 255, 255, 200))
        painter.setPen(QPen(QColor(200, 200, 200, 130), 1.2))
        painter.drawPath(path)
        painter.end()
        super().paintEvent(event)


# ---------- 8. Feedback Form ----------
class FeedbackForm(QFrame):
    feedback_submitted = Signal(str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._parent = parent
        self.setObjectName("glass")
        self.setAttribute(Qt.WA_StyledBackground, False)
        self.setMinimumWidth(400)
        self.setMaximumWidth(700)
        
        l = QVBoxLayout(self)
        l.setContentsMargins(32, 28, 32, 32)
        l.setSpacing(16)

        self.title_label = QLabel(self.tr('feedback_title'))
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setStyleSheet("font-size: 30px; font-weight: 800; color: #333333;")
        l.addWidget(self.title_label)

        self.sub_label = QLabel(self.tr('feedback_subtitle'))
        self.sub_label.setAlignment(Qt.AlignCenter)
        self.sub_label.setWordWrap(True)
        self.sub_label.setStyleSheet("color: #555555; font-weight: 500; font-size: 12px; padding: 0 10px;")
        l.addWidget(self.sub_label)

        self.category_label = QLabel(self.tr('feedback_category'))
        self.category_label.setStyleSheet("font-weight: 600; font-size: 12px; color: #444444;")
        l.addWidget(self.category_label)
        
        self.chips = CategoryChips(self)
        l.addWidget(self.chips)

        self.message_label = QLabel(self.tr('feedback_message'))
        self.message_label.setStyleSheet("font-weight: 600; font-size: 12px; color: #444444;")
        l.addWidget(self.message_label)
        
        self.text_edit = QTextEdit()
        self.text_edit.setPlaceholderText(self.tr('feedback_placeholder'))
        self.text_edit.setStyleSheet("""
            QTextEdit {
                background: #ffffff;
                border: 1.5px solid #d0d0d0;
                border-radius: 24px;
                padding: 12px 16px;
                font-size: 14px;
                color: #333333;
                font-weight: 500;
            }
            QTextEdit:focus {
                border-color: #999999;
                background: #ffffff;
            }
        """)
        self.text_edit.setMaximumHeight(90)
        l.addWidget(self.text_edit)

        self.char_counter = QLabel(self.tr('feedback_char_counter', current=0))
        self.char_counter.setAlignment(Qt.AlignRight)
        self.char_counter.setStyleSheet("font-size: 10px; color: #777777;")
        l.addWidget(self.char_counter)
        self.text_edit.textChanged.connect(
            lambda: self.char_counter.setText(self.tr('feedback_char_counter', current=len(self.text_edit.toPlainText())))
        )

        self.submit_btn = ShakeButton(self.tr('feedback_send'), self)
        self.submit_btn.clicked.connect(self._on_submit)
        l.addWidget(self.submit_btn)

        self.toast = Toast(self)
        l.addWidget(self.toast)

        self.footer_label = QLabel(self.tr('feedback_secure_footer'))
        self.footer_label.setAlignment(Qt.AlignCenter)
        self.footer_label.setStyleSheet("font-size: 9px; color: #999999; margin-top: 4px;")
        l.addWidget(self.footer_label)

        if not is_authenticated():
            self.submit_btn.setEnabled(False)
            self.submit_btn.setText(self.tr('feedback_not_authenticated'))
            self.toast.show_message(self.tr('feedback_login_first'), True)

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

    def update_ui_texts(self):
        """Update all UI texts when language changes."""
        self.title_label.setText(self.tr('feedback_title'))
        self.sub_label.setText(self.tr('feedback_subtitle'))
        self.category_label.setText(self.tr('feedback_category'))
        self.message_label.setText(self.tr('feedback_message'))
        self.text_edit.setPlaceholderText(self.tr('feedback_placeholder'))
        self.char_counter.setText(self.tr('feedback_char_counter', current=len(self.text_edit.toPlainText())))
        self.submit_btn.setText(self.tr('feedback_send'))
        self.footer_label.setText(self.tr('feedback_secure_footer'))
        # Update category chips
        self.chips._rebuild_chips()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        path.addRoundedRect(self.rect().adjusted(0, 0, -1, -1), 56, 56)
        p.fillPath(path, QColor(255, 255, 255, 220))
        p.setPen(QPen(QColor(200, 200, 200, 153), 1.5))
        p.drawPath(path)
        p.end()
        super().paintEvent(event)

    def _on_submit(self):
        if not is_authenticated():
            self.toast.show_message(self.tr('toast_login_first'), True)
            return
        
        cat = self.chips.selected_category()
        if not cat:
            self.submit_btn.set_error_mode(self.tr('feedback_choose_category'))
            self.toast.show_message(self.tr('toast_select_category'), True)
            return
        
        msg = self.text_edit.toPlainText().strip()
        if not msg:
            self.submit_btn.set_error_mode(self.tr('feedback_write_message'))
            self.toast.show_message(self.tr('toast_write_feedback'), True)
            return
        
        if len(msg) > 500:
            self.submit_btn.set_error_mode(self.tr('feedback_max_chars'))
            self.toast.show_message(self.tr('toast_message_too_long', length=len(msg)), True)
            return
        
        self.toast.show_message(self.tr('toast_thanks', category=cat), False)
        self.feedback_submitted.emit(cat, msg)
        self.chips.clear()
        self.text_edit.clear()
        self.submit_btn._restore_button()


# ---------- 9. Feedback Container (Always Centered) ----------
class FeedbackContainer(QWidget):
    """Container that always centers the feedback form and sidebar."""
    
    feedback_submitted = Signal(str, str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._parent = parent
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")
        
        # Main layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(25)
        
        # Left side: Form
        form_container = QWidget()
        form_container.setAttribute(Qt.WA_StyledBackground, True)
        form_container.setStyleSheet("background: transparent;")
        form_layout = QVBoxLayout(form_container)
        form_layout.setAlignment(Qt.AlignCenter)
        form_layout.setContentsMargins(0, 0, 0, 0)
        
        self.feedback_form = FeedbackForm(self)
        form_layout.addWidget(self.feedback_form, alignment=Qt.AlignCenter)
        
        # Right side: Recent feedback with infinite scroll
        self.recent_panel = RecentFeedbackPanel(self)
        
        # Add to main layout with stretch
        main_layout.addWidget(form_container, stretch=2)
        main_layout.addWidget(self.recent_panel, stretch=1)
        
        # Connect signals
        self.feedback_form.feedback_submitted.connect(self.recent_panel.add_feedback)
        self.feedback_form.feedback_submitted.connect(self.feedback_submitted.emit)
    
    def _get_lang(self):
        parent = self._parent
        while parent:
            if hasattr(parent, 'current_language'):
                return parent.current_language
            parent = parent.parent()
        return 'en'
    
    def update_ui_texts(self):
        """Update UI texts when language changes."""
        if hasattr(self, 'feedback_form'):
            self.feedback_form.update_ui_texts()
        if hasattr(self, 'recent_panel'):
            self.recent_panel.update_ui_texts()
    
    def resizeEvent(self, event):
        super().resizeEvent(event)
        width = self.width()
        if width < 900:
            self.layout().setSpacing(15)
            self.layout().setContentsMargins(10, 10, 10, 10)
        else:
            self.layout().setSpacing(25)
            self.layout().setContentsMargins(25, 25, 25, 25)

# ============= FEEDBACK CODE END =============


# ============= CHAT PANEL CODE =============

class ChatButton(QPushButton):
    """Chat button with badge for unread messages, now using SVG icon."""
    
    def __init__(self, chat_path: QPainterPath, parent=None):
        super().__init__(parent)
        self._parent = parent
        self.chat_path = chat_path
        self.setFixedSize(56, 56)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.08);
                border: none;
                border-radius: 28px;
                font-size: 22px;
                color: white;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.15);
            }
        """)
        self.setToolTip(self.tr('chat_tooltip'))
        
        # Badge for unread count
        self.badge = QLabel(self)
        self.badge.setFixedSize(22, 22)
        self.badge.setAlignment(Qt.AlignCenter)
        self.badge.setStyleSheet("""
            background-color: #f72585;
            border-radius: 11px;
            color: white;
            font-size: 11px;
            font-weight: 700;
        """)
        self.badge.move(40, 2)
        self.badge.hide()
        
        # Add shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(12)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)
    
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
    
    def update_tooltip(self):
        self.setToolTip(self.tr('chat_tooltip'))
    
    def paintEvent(self, event):
        super().paintEvent(event)  # draw background and shadow
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(QColor(255, 255, 255), 2))
        painter.setBrush(Qt.NoBrush)
        
        # Scale and center the path within the button
        rect = self.chat_path.boundingRect()
        if rect.width() > 0 and rect.height() > 0:
            # We want the icon to be about 24px wide, centered in 56x56 button
            size = 24
            scale = min(size / rect.width(), size / rect.height())
            painter.translate(self.width() / 2, self.height() / 2)
            painter.scale(scale, scale)
            painter.translate(-rect.center().x(), -rect.center().y())
            painter.drawPath(self.chat_path)


class ChatPanel(QWidget):
    """Floating side panel for chat/messages with glass effect."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._parent = parent
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        # Set fixed width and reduced height for a smaller chat panel
        self.setFixedWidth(760)
        self.setFixedHeight(700)

        # Main container with glass effect
        self.container = QFrame(self)
        self.container.setObjectName("chatPanel")
        self.container.setGeometry(0, 0, self.width(), self.height())
        self.container.setStyleSheet("""
            QFrame#chatPanel {
                background: rgba(10, 90, 180, 0.92);
                border-top-left-radius: 28px;
                border-bottom-left-radius: 28px;
                border-left: 1px solid rgba(255, 255, 255, 0.12);
                border-top: 1px solid rgba(255, 255, 255, 0.08);
                border-bottom: 1px solid rgba(255, 255, 255, 0.08);
            }
        """)

        # Shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(32)
        shadow.setColor(QColor(0, 0, 0, 160))
        shadow.setOffset(-8, 0)
        self.container.setGraphicsEffect(shadow)

        # Layout for container - make it fill the container
        container_layout = QVBoxLayout(self.container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)

        # Header
        header = QFrame()
        header.setStyleSheet("border-bottom: 1px solid rgba(255, 255, 255, 0.1);")
        header.setFixedHeight(70)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 20, 20, 16)

        self.title_label = QLabel(self.tr('chat_title'))
        self.title_label.setStyleSheet("""
            font-size: 22px;
            font-weight: 700;
            color: white;
        """)
        header_layout.addWidget(self.title_label)

        header_layout.addStretch()

        # Close button
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(36, 36)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255, 255, 255, 0.1);
                border: none;
                border-radius: 18px;
                font-size: 16px;
                color: white;
            }
            QPushButton:hover {
                background: rgba(255, 255, 255, 0.2);
            }
        """)
        close_btn.clicked.connect(self.hide_panel)
        header_layout.addWidget(close_btn)

        container_layout.addWidget(header)

        # Content container - this will hold the chat widget
        self.content_container = QWidget()
        self.content_container.setStyleSheet("background: transparent;")
        self.content_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.content_layout = QVBoxLayout(self.content_container)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(0)
        container_layout.addWidget(self.content_container, 1)  # stretch

        # Footer
        self.footer_label = QLabel(self.tr('chat_footer'))
        self.footer_label.setAlignment(Qt.AlignCenter)
        self.footer_label.setFixedHeight(50)
        self.footer_label.setStyleSheet("""
            color: #94a3b8;
            font-size: 12px;
            padding: 16px;
            border-top: 1px solid rgba(255, 255, 255, 0.1);
        """)
        container_layout.addWidget(self.footer_label)

        # Store the chat widget reference
        self.chat_widget = None
        self._chat_widget_is_mainwindow = False
        self._chat_central_widget = None

        # Animation properties
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(300)
        self.animation.setEasingCurve(QEasingCurve.OutCubic)

        # Initially hidden - geometry set on first show
        self._initial_pos_set = False
        self.hide()

        # Backdrop - created lazily
        self.backdrop = None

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

    def update_ui_texts(self):
        """Update chat panel UI texts."""
        self.title_label.setText(self.tr('chat_title'))
        self.footer_label.setText(self.tr('chat_footer'))
        # Update chat widget if it has language support
        if hasattr(self, 'chat_widget') and self.chat_widget:
            if hasattr(self.chat_widget, 'set_language'):
                parent = self._parent
                if parent and hasattr(parent, 'current_language'):
                    self.chat_widget.set_language(parent.current_language)

    def _ensure_backdrop(self):
        """Create or update the backdrop widget."""
        parent = self._parent
        if not parent:
            return

        if self.backdrop is None or self.backdrop.parent() != parent:
            if self.backdrop:
                self.backdrop.deleteLater()
            self.backdrop = QFrame(parent)
            self.backdrop.setStyleSheet("background: rgba(0, 0, 0, 0.35);")
            self.backdrop.setGeometry(0, 0, parent.width(), parent.height())
            self.backdrop.hide()
            self.backdrop.mousePressEvent = lambda e: self.hide_panel()

    def set_chat_widget(self, widget):
        """Set the chat widget inside the panel.

        Handles both regular QWidget and QMainWindow subclasses.
        For QMainWindow, extracts the central widget automatically.
        """
        # Clean up previous widget
        if self.chat_widget:
            self.content_layout.removeWidget(self.chat_widget)
            self.chat_widget.hide()
            self.chat_widget.setParent(None)
            if self._chat_central_widget:
                self._chat_central_widget.setParent(None)
                self._chat_central_widget = None
            self._chat_widget_is_mainwindow = False

        self.chat_widget = widget

        # Check if widget is a QMainWindow subclass
        if widget is None:
            return

        # Try to detect if it's a QMainWindow by checking for centralWidget method
        widget_to_embed = widget

        try:
            # Check if this is a QMainWindow (has centralWidget method and it's callable)
            if hasattr(widget, 'centralWidget') and callable(getattr(widget, 'centralWidget')):
                central = widget.centralWidget()
                if central is not None:
                    # It's a QMainWindow - extract central widget
                    self._chat_widget_is_mainwindow = True
                    self._chat_central_widget = central

                    # Hide the main window but keep it alive
                    widget.hide()

                    # Create a wrapper to hold the central widget's contents
                    wrapper = QWidget()
                    wrapper.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
                    wrapper_layout = QVBoxLayout(wrapper)
                    wrapper_layout.setContentsMargins(0, 0, 0, 0)
                    wrapper_layout.setSpacing(0)

                    # Move all children from central to wrapper
                    central_layout = central.layout()
                    if central_layout:
                        while central_layout.count():
                            item = central_layout.takeAt(0)
                            if item.widget():
                                w = item.widget()
                                w.setParent(None)
                                wrapper_layout.addWidget(w)
                    else:
                        # No layout - just add central widget itself
                        central.setParent(None)
                        wrapper_layout.addWidget(central)

                    widget_to_embed = wrapper
                    print("✅ ChatPanel: Extracted QMainWindow central widget")
        except Exception as e:
            print(f"⚠️ ChatPanel: Could not extract central widget: {e}")

        # Add the widget to the content layout
        widget_to_embed.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.content_layout.addWidget(widget_to_embed)
        widget_to_embed.show()
        print(f"✅ ChatPanel: Chat widget embedded successfully")

    def show_panel(self):
        """Show the chat panel with animation."""
        parent = self._parent
        if not parent:
            return

        # Set initial position if not done
        if not self._initial_pos_set:
            self.setGeometry(parent.width(), 0, self.width(), self.height())
            self._initial_pos_set = True

        # Ensure backdrop is ready
        self._ensure_backdrop()

        target_rect = QRect(parent.width() - self.width(), 0, self.width(), self.height())
        self.animation.setEndValue(target_rect)
        self.animation.start()
        self.show()
        if self.backdrop:
            self.backdrop.show()
            self.backdrop.raise_()
        self.raise_()

    def hide_panel(self):
        """Hide the chat panel with animation."""
        parent = self._parent
        if parent:
            target_rect = QRect(parent.width(), 0, self.width(), self.height())
            self.animation.setEndValue(target_rect)
            self.animation.start()

        if self.backdrop:
            self.backdrop.hide()

        # Hide after animation
        QTimer.singleShot(350, self.hide)

    def toggle_panel(self):
        """Toggle the panel visibility."""
        if self.isVisible() and not self.animation.state():
            self.hide_panel()
        else:
            self.show_panel()

    def resizeEvent(self, event):
        """Handle resize to keep panel properly positioned."""
        super().resizeEvent(event)
        parent = self._parent
        if parent:
            # Update container to fill the panel
            self.container.setGeometry(0, 0, self.width(), self.height())
            # Update backdrop size
            if self.backdrop and self.backdrop.parent() == parent:
                self.backdrop.setGeometry(0, 0, parent.width(), parent.height())


class WhiteboardPage(QWidget):
    """Whiteboard module page - loads the actual Whiteboard from main4.py"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")
        
        self.whiteboard_app = None
        self.loading = False
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Show loading initially
        self.loading_widget = QWidget()
        loading_layout = QVBoxLayout(self.loading_widget)
        loading_layout.setAlignment(Qt.AlignCenter)
        
        loading_label = QLabel("🔄 Loading Whiteboard...")
        loading_label.setStyleSheet("font-size: 20px; color: rgba(255,255,255,0.8); background: transparent;")
        loading_layout.addWidget(loading_label)
        
        progress = QProgressBar()
        progress.setRange(0, 0)
        progress.setFixedWidth(200)
        progress.setStyleSheet("""
            QProgressBar {
                border: none;
                border-radius: 4px;
                height: 4px;
                background: rgba(255,255,255,0.1);
            }
            QProgressBar::chunk {
                background: #60a5fa;
                border-radius: 4px;
            }
        """)
        loading_layout.addWidget(progress)
        
        layout.addWidget(self.loading_widget)
        
        # Load the whiteboard after a short delay
        QTimer.singleShot(100, self.load_whiteboard)
#erhfhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh
    def load_whiteboard(self):
        """Load the actual Whiteboard module (robust for frozen builds).
        Protects against duplicated account modules by snapshotting sys.modules
        before the import and restoring any previously-loaded account modules.
        """
        if self.loading or self.whiteboard_app:
            return

        self.loading = True

        import importlib
        import importlib.util
        import sys
        import os
        import traceback
        import tempfile

        # Snapshot sys.path and account-related modules
        old_sys_path = sys.path.copy()
        old_account_modules = {name: sys.modules[name] for name in list(sys.modules.keys()) if name.startswith("account")}

        try:
            # Try normal package import first (works when Whiteboard is included as package)
            try:
                whiteboard_module = importlib.import_module("Whiteboard.main")
                print("✅ Imported Whiteboard via package import")
            except Exception as pkg_err:
                print(f"⚠️ Package import failed: {pkg_err}")

                # Fallback: locate main.py on disk (handle sys._MEIPASS and exe folder)
                base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
                whiteboard_path = os.path.join(base_dir, "Whiteboard", "main.py")
                print(f"Looking for Whiteboard at: {whiteboard_path}")

                if not os.path.exists(whiteboard_path):
                    project_path = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "Whiteboard", "main.py")
                    print(f"Also trying project path: {project_path}")
                    if os.path.exists(project_path):
                        whiteboard_path = project_path

                if os.path.exists(whiteboard_path):
                    spec = importlib.util.spec_from_file_location("whiteboard_module", whiteboard_path)
                    whiteboard_module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(whiteboard_module)
                    print("✅ Loaded Whiteboard from file path")
                else:
                    raise FileNotFoundError(f"Whiteboard main.py not found at: {whiteboard_path}")

            # If Whiteboard provided wrapper, create it
            if hasattr(whiteboard_module, 'WhiteboardAppWrapper'):
                self.whiteboard_app = whiteboard_module.WhiteboardAppWrapper(self)
                self.whiteboard_app.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
                if hasattr(self.whiteboard_app, 'setStyleSheet'):
                    self.whiteboard_app.setStyleSheet("background: transparent;")

                if self.loading_widget:
                    try:
                        self.layout().removeWidget(self.loading_widget)
                        self.loading_widget.deleteLater()
                    except Exception:
                        pass
                    self.loading_widget = None

                self.layout().addWidget(self.whiteboard_app)
                print("✅ Whiteboard loaded successfully")
            else:
                raise ImportError("WhiteboardAppWrapper not found in Whiteboard module")

        except Exception as e:
            tb = traceback.format_exc()
            print(f"❌ Error loading Whiteboard: {e}")
            print(tb)
            try:
                logpath = os.path.join(tempfile.gettempdir(), "teacher_whiteboard_import.log")
                with open(logpath, "w", encoding="utf-8") as logf:
                    logf.write("Error loading Whiteboard:\n")
                    logf.write(tb)
                print(f"Traceback written to {logpath}")
            except Exception:
                pass
            self.show_error(f"Error loading Whiteboard: {e}")

        finally:
            # Restore sys.path (important) to original ordering
            try:
                sys.path[:] = old_sys_path
            except Exception:
                pass

            # Detect any account.* modules that were loaded during the Whiteboard import
            try:
                new_account_names = [name for name in list(sys.modules.keys()) if name.startswith("account")]
                for name in new_account_names:
                    if name in old_account_modules:
                        # if object changed, restore original module object
                        if sys.modules.get(name) is not old_account_modules.get(name):
                            sys.modules[name] = old_account_modules[name]
                            print(f"↩️ Restored original module for {name}")
                    else:
                        # new account.* module introduced: remove it to avoid duplicates
                        # (only remove submodules introduced by Whiteboard import)
                        if name != "account":
                            sys.modules.pop(name, None)
                            print(f"🗑️ Removed newly added module {name}")
            except Exception:
                pass

            self.loading = False

    def show_error(self, message):
        """Show an error message in the whiteboard area."""
        if self.loading_widget:
            self.layout().removeWidget(self.loading_widget)
            self.loading_widget.deleteLater()
            self.loading_widget = None
        
        error_widget = QWidget()
        error_layout = QVBoxLayout(error_widget)
        error_layout.setAlignment(Qt.AlignCenter)
        
        error_icon = QLabel("⚠️")
        error_icon.setStyleSheet("font-size: 48px; color: rgba(255,200,0,0.8); background: transparent;")
        error_layout.addWidget(error_icon)
        
        error_label = QLabel(message)
        error_label.setStyleSheet("font-size: 16px; color: rgba(255,255,255,0.7); background: transparent;")
        error_label.setWordWrap(True)
        error_label.setAlignment(Qt.AlignCenter)
        error_layout.addWidget(error_label)
        
        retry_btn = QPushButton("Retry")
        retry_btn.setCursor(Qt.PointingHandCursor)
        retry_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.15);
                border: none;
                border-radius: 8px;
                padding: 8px 24px;
                color: white;
                font-weight: 600;
                margin-top: 10px;
            }
            QPushButton:hover {
                background: rgba(255,255,255,0.25);
            }
        """)
        retry_btn.clicked.connect(self.load_whiteboard)
        error_layout.addWidget(retry_btn)
        
        self.layout().addWidget(error_widget)

    def shutdown(self):
        if hasattr(self, 'whiteboard_app') and self.whiteboard_app:
            if hasattr(self.whiteboard_app, 'close'):
                self.whiteboard_app.close()
            self.whiteboard_app = None


# ============= PDF VIEWER WRAPPER =============
class PDFViewerWrapper(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.viewer = None
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Placeholder with a load button
        self.placeholder = QWidget()
        placeholder_layout = QVBoxLayout(self.placeholder)
        placeholder_layout.setAlignment(Qt.AlignCenter)
        icon_label = QLabel("📄")
        icon_label.setStyleSheet("font-size: 80px; color: rgba(255,255,255,0.6); background: transparent;")
        placeholder_layout.addWidget(icon_label)
        info = QLabel("No PDF loaded")
        info.setStyleSheet("color: rgba(255,255,255,0.7); font-size: 16px; background: transparent;")
        placeholder_layout.addWidget(info)
        load_btn = QPushButton("Load PDF File")
        load_btn.setCursor(Qt.PointingHandCursor)
        load_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.15);
                border: none;
                border-radius: 12px;
                padding: 12px 24px;
                color: white;
                font-weight: 600;
            }
            QPushButton:hover {
                background: rgba(255,255,255,0.25);
            }
        """)
        load_btn.clicked.connect(self.load_pdf_dialog)
        placeholder_layout.addWidget(load_btn)

        layout.addWidget(self.placeholder)

    def load_pdf_dialog(self):
        """Open file dialog to select a PDF."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open PDF",
            "",
            "PDF Files (*.pdf)"
        )
        if file_path:
            self.load_pdf(file_path)

    def load_pdf(self, file_path):
        """Load a PDF file into the viewer."""
        if self.viewer:
            self.viewer.close_document()
            self.viewer.deleteLater()
            self.viewer = None

        # Remove placeholder
        self.placeholder.setParent(None)
        self.placeholder.deleteLater()

        self.viewer = PDFViewer(file_path)
        self.viewer.setStyleSheet("background: transparent;")
        self.layout().addWidget(self.viewer)

    def shutdown(self):
        if self.viewer:
            self.viewer.close_document()
            self.viewer.deleteLater()
            self.viewer = None


# ============= BROWSER WRAPPER =============
class BrowserWrapper(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")
        
        # Create the browser window as a child widget
        self.browser = BrowserWindow()
        self.browser.setParent(self)
        self.browser.setWindowFlags(Qt.Widget)  # Make it a widget, not a window
        self.browser.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Remove the status bar from the browser to save space
        self.browser.status_bar.hide()
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.browser)

    def shutdown(self):
        if hasattr(self, 'browser'):
            self.browser.close()
            self.browser.deleteLater()
            self.browser = None


# ============= FIRST DOCK CONTAINER (3 Tabs) =============
class FirstDockContainer(QWidget):
    """Container that holds Whiteboard (Company), PDF (Personal), and Browser (Browser)"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")

        self.stack = QStackedWidget(self)
        self.stack.setStyleSheet("background: transparent;")

        # Page 0: Whiteboard (Company)
        self.whiteboard_page = WhiteboardPage(self)
        self.stack.addWidget(self.whiteboard_page)

        # Page 1: PDF Viewer (Personal)
        self.pdf_wrapper = PDFViewerWrapper(self)
        self.stack.addWidget(self.pdf_wrapper)

        # Page 2: Browser (Browser)
        self.browser_wrapper = BrowserWrapper(self)
        self.stack.addWidget(self.browser_wrapper)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.stack)

        # Default to Company (whiteboard)
        self._current_mode = "company"

    def set_mode(self, mode):
        """Switch between 'company' (whiteboard), 'personal' (PDF), and 'browser' (Browser)."""
        if self._current_mode == mode:
            return
        self._current_mode = mode
        if mode == "company":
            self.stack.setCurrentIndex(0)
        elif mode == "personal":
            self.stack.setCurrentIndex(1)
        elif mode == "browser":
            self.stack.setCurrentIndex(2)

    def get_mode(self):
        return self._current_mode

    def shutdown(self):
        if hasattr(self, 'whiteboard_page'):
            self.whiteboard_page.shutdown()
        if hasattr(self, 'pdf_wrapper'):
            self.pdf_wrapper.shutdown()
        if hasattr(self, 'browser_wrapper'):
            self.browser_wrapper.shutdown()


# ============= UI CODE START =============

class ToggleSwitch(QWidget):
    """Modern toggle switch widget for theme switching"""
    
    toggled = Signal(bool)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(70, 34)
        self._checked = False
        self._offset = 0.0
        self._animation = QPropertyAnimation(self, b"offset")
        self._animation.setDuration(200)
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        if self._checked:
            bg_color = QColor(255, 193, 7)
        else:
            bg_color = QColor(100, 108, 118)
        
        painter.setBrush(bg_color)
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(0, 0, self.width(), self.height(), 17, 17)
        
        handle_size = self.height() - 4
        handle_x = 2 + self._offset
        handle_y = 2
        
        painter.setBrush(QColor(255, 255, 255))
        painter.drawEllipse(int(handle_x), int(handle_y), int(handle_size), int(handle_size))
        
        if self._checked:
            center_x = handle_x + handle_size / 2
            center_y = handle_y + handle_size / 2
            size = handle_size * 0.85
            self.draw_sun_on_handle(painter, center_x, center_y, size)
        else:
            center_x = handle_x + handle_size / 2
            center_y = handle_y + handle_size / 2
            size = handle_size * 0.9
            self.draw_moon_on_handle(painter, center_x, center_y, size)
    
    def draw_sun_on_handle(self, painter, cx, cy, size):
        scale = size / 100
        painter.save()
        painter.translate(cx - 50 * scale, cy - 50 * scale)
        painter.scale(scale, scale)
        
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(255, 140, 0))
        painter.drawEllipse(32, 32, 36, 36)
        painter.setBrush(QColor(255, 215, 0))
        painter.drawEllipse(40, 40, 20, 20)
        
        pen = QPen()
        pen.setColor(QColor(255, 140, 0))
        pen.setWidth(4)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        painter.drawLine(50, 5, 50, 20)
        painter.drawLine(50, 80, 50, 95)
        painter.drawLine(5, 50, 20, 50)
        painter.drawLine(80, 50, 95, 50)
        painter.drawLine(72, 28, 82, 18)
        painter.drawLine(72, 72, 82, 82)
        painter.drawLine(28, 72, 18, 82)
        painter.drawLine(28, 28, 18, 18)
        
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(255, 224, 130))
        painter.drawEllipse(42, 42, 4, 4)
        painter.drawEllipse(54, 42, 4, 4)
        
        smile_pen = QPen()
        smile_pen.setColor(QColor(255, 224, 130))
        smile_pen.setWidth(2)
        painter.setPen(smile_pen)
        painter.setBrush(Qt.NoBrush)
        smile_path = QPainterPath()
        smile_path.moveTo(45, 55)
        smile_path.quadTo(50, 62, 55, 55)
        painter.drawPath(smile_path)
        
        painter.restore()
    
    def draw_moon_on_handle(self, painter, cx, cy, size):
        scale = size / 100
        painter.save()
        painter.translate(cx - 50 * scale, cy - 50 * scale)
        painter.scale(scale, scale)
        
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(245, 245, 220))
        painter.drawEllipse(20, 20, 60, 60)
        
        painter.setBrush(QColor(192, 184, 152))
        painter.setOpacity(0.8)
        painter.drawEllipse(44, 24, 18, 18)
        painter.setOpacity(0.7)
        painter.drawEllipse(22, 48, 12, 12)
        painter.drawEllipse(38, 62, 10, 10)
        painter.setOpacity(0.6)
        painter.drawEllipse(30, 34, 6, 6)
        painter.drawEllipse(54, 44, 5, 5)
        painter.drawEllipse(28, 58, 4, 4)
        painter.drawEllipse(48, 50, 3, 3)
        
        painter.setOpacity(1.0)
        painter.restore()
    
    def mousePressEvent(self, event):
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


class IconButton(QPushButton):
    def __init__(self, icon_paths=None, parent=None):
        super().__init__(parent)
        self.setFixedSize(56, 56)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.08);
                border: none;
                border-radius: 28px;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.15);
            }
        """)
        self.icon_paths = icon_paths or []
        self.icon_color = QColor(255, 255, 255)

    def set_icon_paths(self, paths):
        self.icon_paths = paths
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.icon_paths:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(self.icon_color, 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)

        w, h = 20, 20
        x = (self.width() - w) // 2
        y = (self.height() - h) // 2
        painter.translate(x, y)

        for path in self.icon_paths:
            painter.drawPath(path)


class DockCircle(QPushButton):
    def __init__(self, icon_paths=None, parent=None, button_index=None):
        super().__init__(parent)
        self.setFixedSize(48, 48)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.icon_paths = icon_paths or []
        self._active = False
        self.icon_color = QColor(255, 255, 255, 204)
        self.button_index = button_index
        self.update_style()
        self.add_shadow()

    def add_shadow(self):
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 100))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)

    def update_style(self):
        if self._active:
            self.setStyleSheet("""
                QPushButton {
                    background-color: #ffffff;
                    border: none;
                    border-radius: 24px;
                }
                QPushButton:hover {
                    background-color: #e0e0e0;
                }
            """)
            self.icon_color = QColor(17, 17, 17)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 255, 255, 0.08);
                    border: none;
                    border-radius: 24px;
                }
                QPushButton:hover {
                    background-color: rgba(255, 255, 255, 0.15);
                }
            """)
            self.icon_color = QColor(255, 255, 255, 204)

    def set_active(self, active):
        self._active = active
        self.update_style()
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.icon_paths:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(self.icon_color, 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)

        w, h = 24, 24
        x = (self.width() - w) // 2
        y = (self.height() - h) // 2
        painter.translate(x, y)

        for path in self.icon_paths:
            painter.drawPath(path)


class MinimizeButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(36, 36)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton {
                background-color: #ffcc00;
                border: none;
                border-radius: 18px;
                font-size: 20px;
                font-weight: bold;
                color: #1d1d1f;
            }
            QPushButton:hover {
                background-color: #ffd633;
            }
            QPushButton:pressed {
                background-color: #e6b800;
            }
        """)
        self.setText("−")
        self.clicked.connect(self.minimize_app)
    
    def minimize_app(self):
        window = self.window()
        if window:
            window.showMinimized()


class MaximizeButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(36, 36)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton {
                background-color: #34c759;
                border: none;
                border-radius: 18px;
                font-size: 18px;
                font-weight: bold;
                color: white;
            }
            QPushButton:hover {
                background-color: #5fd88f;
            }
            QPushButton:pressed {
                background-color: #28a745;
            }
        """)
        self.setText("▢")
        self.clicked.connect(self.maximize_app)
    
    def maximize_app(self):
        window = self.window()
        if window:
            window.showFullScreen()


class CloseButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(36, 36)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton {
                background-color: #ff3b30;
                border: none;
                border-radius: 18px;
                font-size: 20px;
                font-weight: bold;
                color: white;
            }
            QPushButton:hover {
                background-color: #ff6b5e;
            }
            QPushButton:pressed {
                background-color: #cc2f24;
            }
        """)
        self.setText("✕")
        self.clicked.connect(self.close_app)
    
    def close_app(self):
        QApplication.quit()


class LogoutButton(QPushButton):
    """Button showing logout icon, with tooltip."""
    def __init__(self, logout_path: QPainterPath, parent=None):
        super().__init__(parent)
        self._parent = parent
        self.logout_path = logout_path
        self.setFixedSize(46, 46)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.08);
                border-radius: 23px;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.15);
            }
        """)
        self.setToolTip(self.tr('logout_tooltip'))
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(12)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)
    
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
    
    def update_tooltip(self):
        self.setToolTip(self.tr('logout_tooltip'))
    
    def paintEvent(self, event):
        super().paintEvent(event)  # draw background
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(QColor(255, 255, 255), 2))
        painter.setBrush(Qt.NoBrush)
        
        rect = self.logout_path.boundingRect()
        if rect.width() > 0 and rect.height() > 0:
            size = 24
            scale = min(size / rect.width(), size / rect.height())
            painter.translate(self.width() / 2, self.height() / 2)
            painter.scale(scale, scale)
            painter.translate(-rect.center().x(), -rect.center().y())
            painter.drawPath(self.logout_path)


class OceanBlueTabBar(QWidget):
    tab_changed = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._parent = parent
        self.setFixedHeight(42)
        self.setStyleSheet("QWidget { background: transparent; }")
        
        self.tab_container = QFrame(self)
        self.tab_container.setFixedHeight(42)
        self.tab_container.setStyleSheet("""
            QFrame {
                background-color: rgba(10, 15, 26, 0.6);
                border: 1px solid rgba(59, 130, 246, 0.3);
                border-radius: 21px;
            }
        """)
        
        self.tab_layout = QHBoxLayout(self.tab_container)
        self.tab_layout.setSpacing(3)
        self.tab_layout.setContentsMargins(5, 5, 5, 5)
        
        self.tabs = []
        # Three tabs: Company, Personal, Browser
        self.tab_names = ["company", "personal", "browser"]
        self.active_index = 0
        
        self.slider = QFrame(self.tab_container)
        self.slider.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #60a5fa, stop:1 #2563eb);
                border-radius: 15px;
            }
        """)
        self.slider.hide()
        
        self.tab_buttons = []
        for i, name in enumerate(self.tab_names):
            btn = QPushButton(self.tr(f'tab_{name}'))
            btn.setFixedHeight(32)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet(self.get_tab_style(i == 0))
            btn.clicked.connect(lambda checked=False, idx=i: self.switch_tab(idx))
            self.tab_layout.addWidget(btn)
            self.tab_buttons.append(btn)
            self.tabs.append(btn)
        
        container_layout = QVBoxLayout(self)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.addWidget(self.tab_container)
        
        QTimer.singleShot(100, self.init_slider)
        
        self.animation = QPropertyAnimation(self.slider, b"geometry")
        self.animation.setDuration(400)
        self.animation.setEasingCurve(QEasingCurve.Type.OutBack)
    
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
    
    def update_tab_texts(self):
        """Update tab button texts when language changes."""
        for i, btn in enumerate(self.tab_buttons):
            btn.setText(self.tr(f'tab_{self.tab_names[i]}'))
    
    def get_tab_style(self, is_active):
        if is_active:
            return """
                QPushButton {
                    background: transparent;
                    color: #ffffff;
                    border: none;
                    border-radius: 15px;
                    font-weight: 700;
                    font-size: 13px;
                    padding: 0 18px;
                    letter-spacing: 0.3px;
                }
                QPushButton:hover {
                    color: #ffffff;
                }
            """
        else:
            return """
                QPushButton {
                    background: transparent;
                    color: #94a3b8;
                    border: none;
                    border-radius: 15px;
                    font-weight: 600;
                    font-size: 13px;
                    padding: 0 18px;
                    letter-spacing: 0.3px;
                }
                QPushButton:hover {
                    color: #bfdbfe;
                }
            """
    
    def init_slider(self):
        if not self.tabs:
            return
        first_tab = self.tabs[0]
        tab_rect = first_tab.geometry()
        self.slider.setGeometry(tab_rect)
        self.slider.show()
        self.slider.lower()
        for tab in self.tabs:
            tab.raise_()
    
    def switch_tab(self, index):
        if index == self.active_index:
            return
        self.active_index = index
        for i, tab in enumerate(self.tabs):
            tab.setStyleSheet(self.get_tab_style(i == index))
        target_tab = self.tabs[index]
        target_rect = target_tab.geometry()
        self.animation.setEndValue(target_rect)
        self.animation.start()
        self.tab_changed.emit(self.tab_names[index])
    
    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.slider.isVisible() and self.tabs:
            current_tab = self.tabs[self.active_index]
            self.slider.setGeometry(current_tab.geometry())
            self.slider.lower()
            for tab in self.tabs:
                tab.raise_()


class Dashboard(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_language = 'en'
        self.setWindowTitle(self.tr('window_title'))

        screen = QApplication.primaryScreen()
        if screen is not None:
            screen_rect = screen.geometry()
            self.setGeometry(screen_rect)
            self.setFixedSize(screen_rect.size())
        else:
            self.setMinimumSize(1100, 650)
        
        self.setWindowState(Qt.WindowState.WindowFullScreen)

        self.current_tab = "company"
        self.current_dock_index = 0
        self.current_theme = "dashboard"

        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        central = QWidget()
        central.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        central.setStyleSheet("background: transparent;")
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.dashboard = QFrame()
        self.dashboard.setObjectName("dashboard")
        self.dashboard.setStyleSheet("""
            QFrame#dashboard {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #000000,
                    stop:0.4 #04007a,
                    stop:0.65 #1510cc,
                    stop:0.85 #7f8fff,
                    stop:1 #bcc6ff);
                border-radius: 48px;
                border: 1px solid rgba(255, 255, 255, 0.06);
            }
        """)
        main_layout.addWidget(self.dashboard)

        dock_layout = QVBoxLayout(self.dashboard)
        dock_layout.setContentsMargins(0, 0, 0, 0)
        dock_layout.setSpacing(0)

        # Create the hero stacked widget
        self.hero_stack = QStackedWidget()
        self.hero_stack.setStyleSheet("background: transparent;")
        self.hero_stack.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        # Create the first dock container and add it to the stack
        self.first_dock_container = FirstDockContainer()
        self.first_dock_container.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )
        self.first_dock_container.setStyleSheet("background: transparent;")
        self.hero_stack.addWidget(self.first_dock_container)

        # Create a placeholder for other dock buttons
        self.placeholder_widget = QWidget()
        self.placeholder_widget.setStyleSheet("background: transparent;")
        # Ensure placeholder has a layout
        QVBoxLayout(self.placeholder_widget)
        self.hero_stack.addWidget(self.placeholder_widget)

        # Create feedback container and add it to the stack
        self.feedback_container = FeedbackContainer(self)
        self.feedback_container.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )
        self.feedback_container.setStyleSheet("background: transparent;")
        self.hero_stack.addWidget(self.feedback_container)

        # Create chat and logout paths
        chat_svg = "M17 3.33782C15.5291 2.48697 13.8214 2 12 2C6.47715 2 2 6.47715 2 12C2 13.5997 2.37562 15.1116 3.04346 16.4525C3.22094 16.8088 3.28001 17.2161 3.17712 17.6006L2.58151 19.8267C2.32295 20.793 3.20701 21.677 4.17335 21.4185L6.39939 20.8229C6.78393 20.72 7.19121 20.7791 7.54753 20.9565C8.88837 21.6244 10.4003 22 12 22C17.5228 22 22 17.5228 22 12C22 10.1786 21.513 8.47087 20.6622 7"
        logout_svg = "M8.00171 7C8.01382 4.82497 8.11027 3.64706 8.87865 2.87868C9.75733 2 11.1715 2 14 2H15C17.8284 2 19.2426 2 20.1213 2.87868C21 3.75736 21 5.17157 21 8V16C21 18.8284 21 20.2426 20.1213 21.1213C19.2426 22 17.8284 22 15 22H14C11.1715 22 9.75733 22 8.87865 21.1213C8.11027 20.3529 8.01382 19.175 8.00171 17 M8 19.5C5.64298 19.5 4.46447 19.5 3.73223 18.7678C3 18.0355 3 16.857 3 14.5V9.5C3 7.14298 3 5.96447 3.73223 5.23223C4.46447 4.5 5.64298 4.5 8 4.5 M15 12L6 12M6 12L8 14M6 12L8 10"

        self.chat_path = parse_svg_path(chat_svg)
        self.logout_path = parse_svg_path(logout_svg)

        self.create_top_nav(dock_layout)
        self.create_hero_visual(dock_layout)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(60)
        shadow.setColor(QColor(0, 0, 0, 180))
        shadow.setOffset(0, 30)
        self.dashboard.setGraphicsEffect(shadow)

        self.drag_position = None

        # Create chat panel
        self.chat_panel = ChatPanel(self)
        self.chat_panel.hide()  # start hidden
        
        # Initialize chat panel after a short delay (wait for UI to be ready)
        QTimer.singleShot(500, self.init_chat_panel)
    
    # ========== TRANSLATION ==========
    def tr(self, key, **kwargs):
        text = TRANSLATIONS[self.current_language].get(key, key)
        if kwargs:
            return text.format(**kwargs)
        return text
    
    def toggle_language(self):
        self.current_language = 'ko' if self.current_language == 'en' else 'en'
        self.lang_btn.setText(self.tr('language_toggle'))
        self.update_all_texts()
    
    def update_all_texts(self):
        # Window title
        self.setWindowTitle(self.tr('window_title'))
        
        # Logo
        if hasattr(self, 'logo_text'):
            self.logo_text.setText(self.tr('logo_text'))
        
        # Overview
        if hasattr(self, 'overview_label'):
            self.overview_label.setText(self.tr('overview_text'))
        
        # Tab buttons
        if hasattr(self, 'tab_widget'):
            self.tab_widget.update_tab_texts()
        
        # Chat panel
        if hasattr(self, 'chat_panel'):
            self.chat_panel.update_ui_texts()
        
        # Chat button tooltip
        if hasattr(self, 'chat_btn'):
            self.chat_btn.update_tooltip()
        
        # Logout button tooltip
        if hasattr(self, 'logout_btn'):
            self.logout_btn.update_tooltip()
        
        # Feedback UI
        if hasattr(self, 'feedback_container'):
            self.feedback_container.update_ui_texts()

    def init_chat_panel(self):
        """Initialize the chat panel with the chat widget."""
        if not hasattr(self, 'chat_panel') or not self.chat_panel:
            return
        
        # Check if chat widget already exists
        if hasattr(self, 'chat_client') and self.chat_client:
            return
        
        try:
            # Try to import the chat client
            from chat.chat import TeacherChatClient
            
            # Create the chat widget
            self.chat_client = TeacherChatClient()
            self.chat_client.setParent(self.chat_panel.content_container)
            self.chat_client.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            
            # Set it in the panel
            self.chat_panel.set_chat_widget(self.chat_client)
            
            # Connect signals to update badge
            self.chat_client.new_text_received.connect(self._on_chat_message_received)
            self.chat_client.new_audio_received.connect(self._on_chat_message_received)
            self.chat_client.new_permission_request.connect(self._on_chat_message_received)
            
            print("✅ Chat panel initialized with TeacherChatClient")
            
        except ImportError as e:
            print(f"⚠️ Could not import TeacherChatClient: {e}")
            self._show_chat_placeholder()
        except Exception as e:
            print(f"❌ Error initializing chat: {e}")
            import traceback
            traceback.print_exc()
            self._show_chat_placeholder()

    def _show_chat_placeholder(self):
        """Show a placeholder message when chat is not available."""
        placeholder = QLabel(self.tr('chat_not_available'))
        placeholder.setAlignment(Qt.AlignCenter)
        placeholder.setStyleSheet("""
            color: #94a3b8;
            font-size: 16px;
            background: transparent;
        """)
        placeholder.setWordWrap(True)
        if hasattr(self, 'chat_panel') and self.chat_panel:
            self.chat_panel.set_chat_widget(placeholder)

    def _on_chat_message_received(self, *args):
        """Handle new chat messages to update the badge."""
        if hasattr(self, 'chat_badge'):
            # Increment badge count
            current_text = self.chat_badge.text()
            if current_text:
                try:
                    count = int(current_text) + 1
                except ValueError:
                    count = 1
            else:
                count = 1
            self.chat_badge.setText(str(count))
            self.chat_badge.show()

    def _clear_hero_layout(self):
        """Clear the hero layout, but keep the hero stack."""
        for i in reversed(range(self.hero_layout.count())):
            item = self.hero_layout.itemAt(i)
            widget = item.widget()
            if widget is not None:
                if widget is self.hero_stack:
                    # Keep the hero stack
                    pass
                else:
                    widget.deleteLater()

    def resizeEvent(self, event: QResizeEvent):
        super().resizeEvent(event)
        self.update_bottom_dock_height()
        # Update chat panel position if it exists
        if hasattr(self, 'chat_panel') and self.chat_panel:
            # Update panel size and position
            if self.chat_panel.isVisible() and not self.chat_panel.animation.state():
                self.chat_panel.setGeometry(
                    self.width() - self.chat_panel.width(), 0,
                    self.chat_panel.width(), self.height()
                )
            # Update backdrop (lazy creation - may be None)
            if hasattr(self.chat_panel, 'backdrop') and self.chat_panel.backdrop:
                self.chat_panel.backdrop.setGeometry(0, 0, self.width(), self.height())
    
    def update_bottom_dock_height(self):
        if hasattr(self, 'bottom_dock'):
            self.bottom_dock.setFixedHeight(100)
    
    def switch_background_theme(self, checked):
        if checked:
            self.dashboard.setStyleSheet("""
                QFrame#dashboard {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #a78bfa,
                        stop:0.3 #c4b5fd,
                        stop:0.5 #60a5fa,
                        stop:0.7 #38bdf8,
                        stop:1 #bcc6ff);
                    border-radius: 48px;
                    border: 1px solid rgba(255, 255, 255, 0.06);
                }
            """)
            self.current_theme = "feedback"
        else:
            self.dashboard.setStyleSheet("""
                QFrame#dashboard {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #000000,
                        stop:0.4 #04007a,
                        stop:0.65 #1510cc,
                        stop:0.85 #7f8fff,
                        stop:1 #bcc6ff);
                    border-radius: 48px;
                    border: 1px solid rgba(255, 255, 255, 0.06);
                }
            """)
            self.current_theme = "dashboard"
    
    def switch_tab(self, tab_name):
        if tab_name == self.current_tab:
            return
        self.current_tab = tab_name
        
        # Update the first dock container mode
        if hasattr(self, 'first_dock_container'):
            self.first_dock_container.set_mode(tab_name)
        
        # Switch to the first dock if we're not already there
        if self.current_dock_index != 0:
            self.switch_dock_button(0)
        else:
            # If we're already on the first dock, just show it
            self.hero_stack.setCurrentWidget(self.first_dock_container)
    
    def switch_dock_button(self, index):
        if index == self.current_dock_index:
            return
        self.dock_buttons[self.current_dock_index].set_active(False)
        self.dock_buttons[index].set_active(True)
        self.current_dock_index = index
        self.update_dock_content(index)
    
    def on_dock_button_clicked(self):
        button = self.sender()
        if button and hasattr(button, 'button_index'):
            self.switch_dock_button(button.button_index)
    
    def update_dock_content(self, index):
        # Show the appropriate widget in the hero stack
        if index == 0:
            # First dock - show the first dock container
            self.hero_stack.setCurrentWidget(self.first_dock_container)
        elif index == 7:
            # Feedback - show the feedback container
            self.hero_stack.setCurrentWidget(self.feedback_container)
        else:
            # Other dock buttons - show placeholder with content
            self.hero_stack.setCurrentWidget(self.placeholder_widget)
            self.update_placeholder_content(index)

    def update_placeholder_content(self, index):
        """Update the placeholder widget content based on dock button index."""
        # Ensure placeholder widget has a layout
        layout = self.placeholder_widget.layout()
        if layout is None:
            layout = QVBoxLayout(self.placeholder_widget)
            layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        else:
            # Clear existing content
            for i in reversed(range(layout.count())):
                item = layout.itemAt(i)
                if item.widget():
                    item.widget().deleteLater()

        dock_names = [
            "analytics", "statistics", "schedule", "night_mode", 
            "favorites", "messages"
        ]
        dock_index = index - 1
        
        title = QLabel(self.tr(f'dock_{dock_names[dock_index]}'))
        title.setStyleSheet("color: white; font-size: 48px; font-weight: 700; background: transparent;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        subtitle = QLabel(self.tr('placeholder_selected', section=self.tr(f'dock_{dock_names[dock_index]}')))
        subtitle.setStyleSheet("color: rgba(255, 255, 255, 0.7); font-size: 18px; background: transparent;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

    def create_top_nav(self, parent_layout):
        top = QWidget()
        top.setFixedHeight(72)
        top.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        top.setStyleSheet("background: transparent;")
        top.mousePressEvent = self.drag_start
        top.mouseMoveEvent = self.drag_move
        layout = QHBoxLayout(top)
        layout.setContentsMargins(28, 0, 20, 0)

        logo_container = QWidget()
        logo_container.setStyleSheet("background: transparent;")
        logo_layout = QHBoxLayout(logo_container)
        logo_layout.setContentsMargins(0, 0, 0, 0)
        logo_layout.setSpacing(12)
        
        close_btn = CloseButton()
        logo_layout.addWidget(close_btn)
        minimize_btn = MinimizeButton()
        logo_layout.addWidget(minimize_btn)
        maximize_btn = MaximizeButton()
        logo_layout.addWidget(maximize_btn)
        self.logo_text = QLabel(self.tr('logo_text'))
        self.logo_text.setStyleSheet("color: white; font-size: 20px; font-weight: 700; letter-spacing: -0.3px; background: transparent;")
        logo_layout.addWidget(self.logo_text)
        layout.addWidget(logo_container)

        self.tab_widget = OceanBlueTabBar(self)
        self.tab_widget.tab_changed.connect(self.switch_tab)
        layout.addWidget(self.tab_widget, alignment=Qt.AlignmentFlag.AlignCenter)

        right = QWidget()
        right.setStyleSheet("background: transparent;")
        right_layout = QHBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(12)
        
        self.theme_toggle = ToggleSwitch()
        self.theme_toggle.toggled.connect(self.switch_background_theme)
        right_layout.addWidget(self.theme_toggle)
        
        # Language toggle button
        self.lang_btn = QPushButton(self.tr('language_toggle'))
        self.lang_btn.setFixedSize(60, 30)
        self.lang_btn.setCursor(Qt.PointingHandCursor)
        self.lang_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.15);
                color: white;
                border: 1px solid rgba(255,255,255,0.2);
                border-radius: 6px;
                font-size: 10px;
                font-weight: 500;
                padding: 0 6px;
            }
            QPushButton:hover {
                background: rgba(255,255,255,0.25);
            }
        """)
        self.lang_btn.clicked.connect(self.toggle_language)
        right_layout.addWidget(self.lang_btn)
        
        notif_btn = IconButton(self.create_bell_icon())
        notif_btn.setToolTip(self.tr('notifications_tooltip'))
        search_btn = IconButton(self.create_search_icon())
        search_btn.setToolTip(self.tr('search_tooltip'))
        right_layout.addWidget(notif_btn)
        right_layout.addWidget(search_btn)
        
        # Chat button - using SVG path
        self.chat_btn = ChatButton(self.chat_path, self)
        self.chat_btn.clicked.connect(self.toggle_chat_panel)
        right_layout.addWidget(self.chat_btn)
        
        # Store badge reference for chat panel to update
        self.chat_badge = self.chat_btn.badge
        
        dot = QLabel(notif_btn)
        dot.setFixedSize(8, 8)
        dot.setStyleSheet("background-color: white; border-radius: 4px;")
        dot.move(40, 8)
        
        layout.addWidget(right, alignment=Qt.AlignmentFlag.AlignRight)

        parent_layout.addWidget(top)

    def toggle_chat_panel(self):
        """Toggle the chat panel visibility."""
        if hasattr(self, 'chat_panel'):
            # Initialize chat panel if not already done
            if not hasattr(self, 'chat_client') or not self.chat_client:
                self.init_chat_panel()
            
            self.chat_panel.toggle_panel()
            
            # Clear badge when opening
            if self.chat_panel.isVisible() and hasattr(self, 'chat_badge'):
                self.chat_badge.hide()
                self.chat_badge.setText("")

    def create_hero_visual(self, parent_layout):
        hero = QWidget()
        hero.setMinimumHeight(400)
        hero.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        hero.setStyleSheet("background: transparent;")
        
        self.hero_layout = QVBoxLayout(hero)
        self.hero_layout.setContentsMargins(0, 0, 0, 0)
        self.hero_layout.setSpacing(0)
        
        parent_layout.addWidget(hero, 1)
        
        self.create_bottom_dock(parent_layout)
        
        # Initialize with company tab
        self.first_dock_container.set_mode("company")
        self.hero_layout.addWidget(self.hero_stack)

    def create_search_icon(self):
        path = QPainterPath()
        path.addEllipse(3, 3, 16, 16)
        path.moveTo(16.65, 16.65)
        path.lineTo(21, 21)
        return [path]

    def create_bell_icon(self):
        path = QPainterPath()
        path.moveTo(18, 8)
        path.cubicTo(18, 4, 14, 2, 12, 2)
        path.cubicTo(10, 2, 6, 4, 6, 8)
        path.lineTo(3, 17)
        path.lineTo(21, 17)
        path.lineTo(18, 8)
        path.moveTo(13.73, 21)
        path.arcTo(11.54, 19, 2.92, 2.92, 0, 180)
        return [path]

    def create_grid_icon(self):
        """Whiteboard / First Dock — 2×2 grid layout"""
        path = QPainterPath()
        path.addRect(3, 3, 8, 8)
        path.addRect(13, 3, 8, 8)
        path.addRect(3, 13, 8, 8)
        path.addRect(13, 13, 8, 8)
        return [path]

    def create_wave_icon(self):
        """Quiz — document with checkmark"""
        path = QPainterPath()
        # Page outline
        path.addRect(6, 2, 12, 20)
        # Folded corner
        path.moveTo(15, 2)
        path.lineTo(15, 7)
        path.lineTo(18, 7)
        # Question lines
        path.moveTo(9, 10)
        path.lineTo(15, 10)
        path.moveTo(9, 14)
        path.lineTo(13, 14)
        # Checkmark
        path.moveTo(9, 18)
        path.lineTo(11, 20)
        path.lineTo(15, 16)
        return [path]

    def create_bars_icon(self):
        """StudentManager — two people (class/students)"""
        path = QPainterPath()
        # Front person
        path.addEllipse(8, 4, 4, 4)
        path.moveTo(6, 20)
        path.lineTo(6, 14)
        path.cubicTo(6, 12, 14, 12, 14, 14)
        path.lineTo(14, 20)
        # Back person (smaller, offset)
        path.addEllipse(14, 5, 3, 3)
        path.moveTo(13, 18)
        path.lineTo(13, 14)
        path.cubicTo(13, 13, 18, 13, 18, 14)
        path.lineTo(18, 18)
        return [path]

    def create_clock_icon(self):
        """Poll — bar chart / voting results"""
        path = QPainterPath()
        path.addRect(4, 14, 4, 6)   # 30%
        path.addRect(10, 8, 4, 12)  # 100%
        path.addRect(16, 11, 4, 9)  # 75%
        return [path]

    def create_moon_icon(self):
        """AI Dashboard — circuit / AI brain"""
        path = QPainterPath()
        # Hexagon brain shape
        path.moveTo(12, 2)
        path.lineTo(20, 7)
        path.lineTo(20, 17)
        path.lineTo(12, 22)
        path.lineTo(4, 17)
        path.lineTo(4, 7)
        path.closeSubpath()
        # Circuit lines
        path.moveTo(12, 7)
        path.lineTo(12, 11)
        path.lineTo(15, 11)
        path.moveTo(12, 9)
        path.lineTo(9, 9)
        path.moveTo(12, 13)
        path.lineTo(12, 17)
        return [path]

    def create_star_icon(self):
        """Feedback — speech bubble"""
        path = QPainterPath()
        # Bubble body
        path.addRect(3, 3, 18, 13)
        # Tail
        path.moveTo(8, 16)
        path.lineTo(5, 21)
        path.lineTo(11, 16)
        # Text lines
        path.moveTo(7, 8)
        path.lineTo(17, 8)
        path.moveTo(7, 12)
        path.lineTo(14, 12)
        return [path]

    def create_email_icon(self):
        """Account — user profile silhouette"""
        path = QPainterPath()
        # Head
        path.addEllipse(8, 3, 8, 8)
        # Shoulders
        path.moveTo(4, 22)
        path.cubicTo(4, 16, 20, 16, 20, 22)
        return [path]

    def create_chat_icon(self):
        """QuizViewer — eye / preview monitor"""
        path = QPainterPath()
        # Eye outline (almond shape)
        path.moveTo(2, 12)
        path.cubicTo(6, 4, 18, 4, 22, 12)
        path.cubicTo(18, 20, 6, 20, 2, 12)
        # Pupil / iris
        path.addEllipse(9, 9, 6, 6)
        return [path]

    def create_bottom_dock(self, parent_layout):
        self.bottom_dock = QFrame()
        self.bottom_dock.setObjectName("bottomDock")
        self.bottom_dock.setFixedHeight(100)
        self.bottom_dock.setStyleSheet("""
            QFrame#bottomDock {
                background-color: #070707;
                border-radius: 0 0 48px 48px;
            }
        """)
        
        self.bottom_dock.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.bottom_dock.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.bottom_dock.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, False)
        
        layout = QHBoxLayout(self.bottom_dock)
        layout.setContentsMargins(28, 0, 28, 0)

        self.overview_label = QLabel(self.tr('overview_text'))
        self.overview_label.setStyleSheet("""
            color: white;
            font-size: 24px;
            font-weight: 500;
            font-family: 'Courier New', monospace;
            letter-spacing: -0.5px;
            background: transparent;
        """)
        layout.addWidget(self.overview_label)

        icons_container = QWidget()
        icons_container.setStyleSheet("background: transparent;")
        icons_layout = QHBoxLayout(icons_container)
        icons_layout.setSpacing(10)

        # Module-matched dock icons
        icon_paths_list = [
            self.create_grid_icon(),      # 0: Whiteboard / First Dock
            self.create_wave_icon(),      # 1: Quiz
            self.create_bars_icon(),      # 2: StudentManager
            self.create_clock_icon(),     # 3: Poll
            self.create_moon_icon(),      # 4: AI Dashboard
            self.create_star_icon(),      # 5: Feedback
            self.create_email_icon(),     # 6: Account
            self.create_chat_icon(),      # 7: QuizViewer
        ]

        self.dock_buttons = []
        for i, paths in enumerate(icon_paths_list):
            btn = DockCircle(paths, button_index=i)
            if i == 0:
                btn.set_active(True)
            btn.clicked.connect(self.on_dock_button_clicked)
            self.dock_buttons.append(btn)
            icons_layout.addWidget(btn)
        layout.addWidget(icons_container, alignment=Qt.AlignmentFlag.AlignCenter)

        right_container = QWidget()
        right_container.setStyleSheet("background: transparent;")
        right_container.setFixedHeight(100)
        right_layout = QHBoxLayout(right_container)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(10)

        self.graph_embed = GraphEmbedWidget()
        right_layout.addWidget(self.graph_embed)
        layout.addWidget(right_container)

        # Logout button moved to a safer bottom-right location.
        self.logout_btn = LogoutButton(self.logout_path, self)
        logout_container = QWidget()
        logout_container.setStyleSheet("background: transparent;")
        logout_container.setFixedHeight(100)
        logout_layout = QHBoxLayout(logout_container)
        logout_layout.setContentsMargins(0, 0, 0, 0)
        logout_layout.addStretch()
        logout_layout.addWidget(self.logout_btn)
        layout.addWidget(logout_container, alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        parent_layout.addWidget(self.bottom_dock)
        self.update_bottom_dock_height()

    def drag_start(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint()

    def drag_move(self, event: QMouseEvent):
        if event.buttons() == Qt.MouseButton.LeftButton and self.drag_position is not None:
            delta = event.globalPosition().toPoint() - self.drag_position
            self.move(self.pos() + delta)
            self.drag_position = event.globalPosition().toPoint()

    def closeEvent(self, event):
        if hasattr(self, 'graph_embed'):
            self.graph_embed.stop_timer()
        if hasattr(self, 'first_dock_container'):
            self.first_dock_container.shutdown()
        # Clean up chat client
        if hasattr(self, 'chat_client') and self.chat_client:
            try:
                self.chat_client.closeEvent(None)
            except:
                pass
        event.accept()


def main():
    app = QApplication(sys.argv)
    font = QFont("Inter", 10)
    app.setFont(font)
    window = Dashboard()
    window.showFullScreen()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
