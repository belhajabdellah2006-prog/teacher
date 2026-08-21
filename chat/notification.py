#!/usr/bin/env python3
"""
Complete Notification System with Profile Images
Aether style – clean, modern, minimal – with ultra‑high‑res avatars
"""

import sys
import os
import subprocess
import threading
import json
import traceback
import requests
from pathlib import Path
from PySide6.QtCore import QThread, Signal, Qt, QPropertyAnimation, QEasingCurve, QPoint, QTimer, QParallelAnimationGroup
from PySide6.QtGui import QColor, QPainter, QPen, QBrush, QPixmap, QFont, QLinearGradient, QPainterPath
from PySide6.QtWidgets import QApplication, QWidget, QLabel, QHBoxLayout, QVBoxLayout, QPushButton, QFrame

# -------------------------------------------------------------------
# SOUND PLAYER FUNCTION
# -------------------------------------------------------------------
def play_sound_async(sound_type):
    """
    Play sound using external executable - completely independent
    Sound continues playing even after Python exits
    """
    sound_type = sound_type.lower().strip()
    
    if sound_type == "news":
        args = ["sound_player.exe", "--news"]
        print("🔊 Playing news notification sound...")
    elif sound_type == "live alert":
        args = ["sound_player.exe", "--live"]
        print("🔊 Playing live alert sound...")
    else:
        args = ["sound_player.exe", "--news"]  # Default
        print(f"🔊 Playing default sound for type '{sound_type}'...")
    
    try:
        if not os.path.exists("sound_player.exe"):
            print("❌ sound_player.exe not found!")
            print("   Place sound_player.exe in the same directory")
            return False
        
        creation_flags = 0
        if os.name == 'nt':
            creation_flags = (
                subprocess.CREATE_NO_WINDOW |
                subprocess.DETACHED_PROCESS |
                subprocess.CREATE_NEW_PROCESS_GROUP
            )
        
        subprocess.Popen(
            args,
            creationflags=creation_flags,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        
        print(f"✅ Sound player launched independently")
        return True
        
    except Exception as e:
        print(f"❌ Failed to launch sound player: {e}")
        return False

# -------------------------------------------------------------------
# PROFILE IMAGE LOADER THREAD – ultra high resolution
# -------------------------------------------------------------------
class ProfileImageLoader(QThread):
    loaded = Signal(str, object)  # username, QPixmap
    
    def __init__(self, username, dimension="256x256"):
        super().__init__()
        self.username = username
        self.dimension = dimension
        
    def run(self):
        try:
            profile_server_url = 'https://localhost:8443'
            url = f"{profile_server_url}/profile/{self.username}/{self.dimension}"
            
            requests.packages.urllib3.disable_warnings()
            response = requests.get(url, timeout=5, verify=False)
            
            if response.status_code == 200:
                from PySide6.QtGui import QPixmap
                pixmap = QPixmap()
                pixmap.loadFromData(response.content)
                if not pixmap.isNull():
                    print(f"✅ Loaded ultra‑high‑res profile image for {self.username}")
                    self.loaded.emit(self.username, pixmap)
                    return
            
            print(f"⚠️ Failed to load profile image for {self.username}, using default")
            self.loaded.emit(self.username, None)
            
        except Exception as e:
            print(f"❌ Error loading profile image for {self.username}: {e}")
            self.loaded.emit(self.username, None)

# -------------------------------------------------------------------
# NOTIFICATION DISPLAY FUNCTION
# -------------------------------------------------------------------
def show_notification_display(title, description, notification_type, username=None):
    """
    Show notification display in a separate process
    """
    try:
        display_type = notification_type.lower().strip()
        if display_type not in ['news', 'live alert', 'custom']:
            display_type = 'news'
        
        print(f"📱 Showing notification: {title}")
        if username:
            print(f"   👤 Username: {username}")
        
        args = [
            sys.executable,
            __file__,
            "--display-only",
            title,
            description,
            display_type
        ]
        
        if username:
            args.append(username)
        
        creation_flags = 0
        if os.name == 'nt':
            creation_flags = (
                subprocess.CREATE_NO_WINDOW |
                subprocess.DETACHED_PROCESS |
                subprocess.CREATE_NEW_PROCESS_GROUP
            )
        
        subprocess.Popen(args, creationflags=creation_flags)
        print(f"✅ Display launched independently")
        return True
        
    except Exception as e:
        print(f"❌ Failed to launch display: {e}")
        return False

# -------------------------------------------------------------------
# DISPLAY CLASS – AETHER STYLE with ultra‑high‑quality images
# -------------------------------------------------------------------
class NotificationDisplay:
    """Qt-based notification display with ultra‑high‑res profile images – Aether style"""
    
    @staticmethod
    def run_display(title, description, notification_type, username=None):
        """Run the Qt display window with profile image"""
        try:
            from PySide6.QtWidgets import QApplication, QWidget, QLabel, QHBoxLayout, QVBoxLayout, QPushButton, QFrame
            from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QPoint, QTimer, QParallelAnimationGroup
            from PySide6.QtGui import QColor, QPainter, QPen, QBrush, QPixmap, QLinearGradient, QPainterPath
            
            print(f"🔵 NotificationDisplay: username={username}")
            
            # -------------------------------------------------------------------
            # Circular Profile Label – ultra‑high‑quality rendering
            # -------------------------------------------------------------------
            class CircularProfileLabel(QLabel):
                def __init__(self, username=None, accent_color=None, parent=None):
                    super().__init__(parent)
                    self.setFixedSize(72, 72)
                    self.setAlignment(Qt.AlignCenter)
                    self.username = username
                    self.accent_color = accent_color if accent_color else QColor(91, 140, 255)
                    self.current_pixmap = None
                    self.loader = None
                    self.image_loaded = False
                    
                    # Enable high DPI scaling for crisp rendering
                    self.setAttribute(Qt.WA_TranslucentBackground)
                    
                    print(f"🔄 CircularProfileLabel created for: {username}")
                    
                    if username:
                        self.load_profile_image()
                    else:
                        self.set_default_icon()
                
                def load_profile_image(self):
                    print(f"📥 Loading ultra‑high‑res profile image for: {self.username}")
                    self.loader = ProfileImageLoader(self.username, "256x256")
                    self.loader.loaded.connect(self.on_profile_loaded)
                    self.loader.start()
                
                def on_profile_loaded(self, username, pixmap):
                    print(f"📥 Profile loaded callback for: {username}, has_pixmap={pixmap is not None}")
                    if pixmap and not pixmap.isNull():
                        self.current_pixmap = pixmap
                        self.image_loaded = True
                        print(f"✅ Ultra‑high‑res profile image loaded for {username}")
                    else:
                        print(f"⚠️ No pixmap for {username}, using default")
                        self.set_default_icon()
                    self.update()
                
                def set_default_icon(self):
                    print(f"🎨 Setting default icon for: {self.username}")
                    pixmap = QPixmap(72, 72)
                    pixmap.fill(Qt.transparent)
                    
                    painter = QPainter(pixmap)
                    painter.setRenderHint(QPainter.Antialiasing)
                    painter.setRenderHint(QPainter.TextAntialiasing)
                    
                    if self.username:
                        import hashlib
                        hash_val = int(hashlib.md5(self.username.encode()).hexdigest()[:6], 16)
                        r = (hash_val >> 16) & 0xFF
                        g = (hash_val >> 8) & 0xFF
                        b = hash_val & 0xFF
                        r = min(255, r + 100)
                        g = min(255, g + 100)
                        b = min(255, b + 100)
                        color = QColor(r, g, b)
                        letter = self.username[0].upper()
                    else:
                        color = QColor(91, 140, 255)
                        letter = "?"
                    
                    painter.setBrush(QBrush(color))
                    painter.setPen(Qt.NoPen)
                    painter.drawEllipse(0, 0, 72, 72)
                    
                    painter.setPen(QPen(Qt.white, 2))
                    if len(letter) == 1 and letter.isalpha():
                        painter.setFont(QFont("Segoe UI", 28, QFont.Bold))
                        painter.drawText(18, 46, letter)
                    else:
                        painter.setFont(QFont("Segoe UI", 24))
                        painter.drawText(18, 46, letter)
                    
                    painter.end()
                    self.current_pixmap = pixmap
                    self.image_loaded = False
                
                def paintEvent(self, event):
                    painter = QPainter(self)
                    painter.setRenderHint(QPainter.Antialiasing)
                    painter.setRenderHint(QPainter.SmoothPixmapTransform)
                    painter.setRenderHint(QPainter.TextAntialiasing)
                    
                    # Draw conic‑style ring (accent border)
                    ring_pen = QPen(self.accent_color, 3)
                    ring_pen.setCapStyle(Qt.RoundCap)
                    painter.setPen(ring_pen)
                    painter.setBrush(Qt.NoBrush)
                    painter.drawEllipse(0, 0, self.width(), self.height())
                    
                    # Clip for image (slightly smaller to fit inside ring)
                    path = QPainterPath()
                    path.addEllipse(3, 3, self.width()-6, self.height()-6)
                    painter.setClipPath(path)
                    
                    if self.current_pixmap and not self.current_pixmap.isNull():
                        # Ultra‑high‑quality scaling
                        target_size = self.width() - 6
                        scaled_pixmap = self.current_pixmap.scaled(
                            target_size, target_size,
                            Qt.KeepAspectRatioByExpanding,
                            Qt.SmoothTransformation
                        )
                        x = (self.width() - scaled_pixmap.width()) // 2
                        y = (self.height() - scaled_pixmap.height()) // 2
                        painter.drawPixmap(x, y, scaled_pixmap)
                    else:
                        painter.fillRect(self.rect(), QColor(20, 28, 43, 200))
                    
                    painter.setClipPath(QPainterPath())
            
            # -------------------------------------------------------------------
            # Animated Notification Class – Aether style
            # -------------------------------------------------------------------
            class AnimatedNotification(QWidget):
                def __init__(self, title, description, notification_type="news", username=None):
                    super().__init__()
                    self.title = title
                    self.description = description
                    self.notification_type = notification_type.lower()
                    self.username = username
                    self.close_anim_group = None
                    
                    # Enable high DPI support
                    self.setAttribute(Qt.WA_TranslucentBackground)
                    
                    print(f"🔵 AnimatedNotification created: username={username}")
                    
                    # Color schemes – Aether accents
                    self.themes = {
                        "news": {
                            "accent": QColor(91, 140, 255),
                            "accent2": QColor(139, 124, 247),
                            "background": QColor(12, 18, 30, 225),
                            "title_color": QColor(240, 244, 254),
                            "desc_color": QColor(203, 213, 225),
                            "action_color": QColor(91, 140, 255),
                        },
                        "live alert": {
                            "accent": QColor(255, 107, 74),
                            "accent2": QColor(255, 138, 111),
                            "background": QColor(12, 18, 30, 225),
                            "title_color": QColor(240, 244, 254),
                            "desc_color": QColor(203, 213, 225),
                            "action_color": QColor(255, 107, 74),
                        },
                        "custom": {
                            "accent": QColor(52, 211, 153),
                            "accent2": QColor(110, 231, 183),
                            "background": QColor(12, 18, 30, 225),
                            "title_color": QColor(240, 244, 254),
                            "desc_color": QColor(203, 213, 225),
                            "action_color": QColor(52, 211, 153),
                        }
                    }
                    
                    if self.notification_type not in self.themes:
                        self.notification_type = "news"
                    
                    self.theme = self.themes[self.notification_type]
                    
                    # Background logo (optional)
                    self.background_pixmap = None
                    logo_path = "logo.png"
                    if os.path.exists(logo_path):
                        temp_pixmap = QPixmap(logo_path)
                        if not temp_pixmap.isNull():
                            self.background_pixmap = temp_pixmap
                    
                    # Window flags
                    self.setWindowFlags(
                        Qt.FramelessWindowHint |
                        Qt.Tool |
                        Qt.WindowStaysOnTopHint
                    )
                    self.setStyleSheet("background: transparent;")
                    
                    self.setup_ui()
                    
                    # Position at bottom‑right
                    screen_geo = QApplication.primaryScreen().availableGeometry()
                    self.start_pos = QPoint(
                        screen_geo.right() - self.width() - 20,
                        screen_geo.bottom() + 20
                    )
                    self.end_pos = QPoint(
                        screen_geo.right() - self.width() - 20,
                        screen_geo.bottom() - self.height() - 20
                    )
                    
                    self.move(self.start_pos)
                    self.setup_animations()
                    
                    # Auto‑close after 10 seconds
                    self.auto_close_timer = QTimer()
                    self.auto_close_timer.setSingleShot(True)
                    self.auto_close_timer.timeout.connect(self.close_with_animation)
                    self.auto_close_timer.start(10000)
                
                def setup_ui(self):
                    self.setFixedSize(480, 175)
                    
                    # Main container (glass)
                    self.container = QWidget(self)
                    self.container.setGeometry(0, 0, self.width(), self.height())
                    self.container.setObjectName("container")
                    
                    # Top shimmer bar - MINIMIZED WIDTH (shorter, doesn't reach corners)
                    self.shimmer = QFrame(self.container)
                    shimmer_width = self.width() - 80  # 40px padding on each side
                    shimmer_x = 40
                    self.shimmer.setGeometry(shimmer_x, 0, shimmer_width, 3)
                    self.shimmer.setStyleSheet(f"""
                        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                            stop:0 transparent,
                            stop:0.2 {self.theme['accent'].name()},
                            stop:0.5 {self.theme['accent'].name()},
                            stop:0.8 {self.theme['accent'].name()},
                            stop:1 transparent);
                        border-radius: 2px;
                    """)
                    self.shimmer.raise_()
                    
                    # Main layout
                    main_layout = QHBoxLayout(self.container)
                    main_layout.setContentsMargins(22, 22, 24, 18)
                    main_layout.setSpacing(18)
                    
                    # Avatar
                    self.avatar = CircularProfileLabel(
                        self.username,
                        accent_color=self.theme['accent'],
                        parent=self.container
                    )
                    main_layout.addWidget(self.avatar)
                    
                    # Content area
                    content_widget = QWidget()
                    content_layout = QVBoxLayout(content_widget)
                    content_layout.setContentsMargins(0, 0, 0, 0)
                    content_layout.setSpacing(6)
                    
                    # Top row: @username + close
                    top_widget = QWidget()
                    top_layout = QHBoxLayout(top_widget)
                    top_layout.setContentsMargins(0, 0, 0, 0)
                    
                    self.username_label = QLabel()
                    self.username_label.setText(f"@{self.username}" if self.username else "@user")
                    self.username_label.setStyleSheet("""
                        color: rgba(255,255,255,0.55);
                        font-size: 12px;
                        font-weight: 500;
                    """)
                    top_layout.addWidget(self.username_label)
                    top_layout.addStretch()
                    
                    self.close_button = QPushButton("✕")
                    self.close_button.setFixedSize(30, 30)
                    self.close_button.setStyleSheet("""
                        QPushButton {
                            background: rgba(255,255,255,0.03);
                            color: rgba(255,255,255,0.2);
                            border: none;
                            border-radius: 15px;
                            font-size: 16px;
                            font-weight: 400;
                        }
                        QPushButton:hover {
                            background: rgba(255,255,255,0.08);
                            color: white;
                        }
                        QPushButton:pressed {
                            background: rgba(255,255,255,0.12);
                        }
                    """)
                    self.close_button.clicked.connect(self.close_with_animation)
                    top_layout.addWidget(self.close_button)
                    
                    content_layout.addWidget(top_widget)
                    
                    # Title
                    self.title_label = QLabel(self.title)
                    self.title_label.setWordWrap(True)
                    self.title_label.setStyleSheet(f"""
                        color: {self.theme['title_color'].name()};
                        font-size: 16px;
                        font-weight: 600;
                        background: transparent;
                        line-height: 1.3;
                    """)
                    content_layout.addWidget(self.title_label)
                    
                    # Description
                    self.desc_label = QLabel(self.description)
                    self.desc_label.setWordWrap(True)
                    self.desc_label.setStyleSheet(f"""
                        color: {self.theme['desc_color'].name()};
                        font-size: 13px;
                        font-weight: 400;
                        background: transparent;
                        line-height: 1.5;
                        opacity: 0.85;
                    """)
                    content_layout.addWidget(self.desc_label)
                    
                    # Footer: timestamp + action
                    footer_widget = QWidget()
                    footer_layout = QHBoxLayout(footer_widget)
                    footer_layout.setContentsMargins(0, 8, 0, 0)
                    footer_layout.setSpacing(12)
                    
                    self.time_label = QLabel("⏱ 2 min ago")
                    self.time_label.setStyleSheet("""
                        color: rgba(255,255,255,0.2);
                        font-size: 11px;
                        font-weight: 500;
                    """)
                    footer_layout.addWidget(self.time_label)
                    footer_layout.addStretch()
                    
                    # "View →" button with PERFECTLY SMOOTH corners
                    self.action_button = QPushButton("View →")
                    self.action_button.setFixedHeight(32)
                    self.action_button.setMinimumWidth(80)
                    self.action_button.setStyleSheet(f"""
                        QPushButton {{
                            color: {self.theme['accent'].name()};
                            background-color: rgba(255,255,255,0.04);
                            border: 1px solid rgba(255,255,255,0.04);
                            border-radius: 16px;
                            font-size: 11px;
                            font-weight: 600;
                            padding: 4px 18px;
                        }}
                        QPushButton:hover {{
                            background-color: rgba(255,255,255,0.10);
                            border-color: rgba(255,255,255,0.08);
                        }}
                        QPushButton:pressed {{
                            background-color: rgba(255,255,255,0.15);
                        }}
                    """)
                    self.action_button.setCursor(Qt.PointingHandCursor)
                    footer_layout.addWidget(self.action_button)
                    
                    content_layout.addWidget(footer_widget)
                    main_layout.addWidget(content_widget)
                    
                    # Container background (glass)
                    bg = self.theme['background']
                    self.container.setStyleSheet(f"""
                        #container {{
                            background-color: rgba({bg.red()}, {bg.green()}, {bg.blue()}, {bg.alpha()/255});
                            border-radius: 28px;
                            border: 1px solid rgba(255,255,255,0.05);
                        }}
                    """)
                
                def setup_animations(self):
                    self.show_anim = QPropertyAnimation(self, b"pos")
                    self.show_anim.setDuration(800)
                    self.show_anim.setStartValue(self.start_pos)
                    self.show_anim.setEndValue(self.end_pos)
                    self.show_anim.setEasingCurve(QEasingCurve.OutBack)
                
                def showEvent(self, event):
                    super().showEvent(event)
                    self.show_anim.start()
                
                def close_with_animation(self):
                    self.auto_close_timer.stop()
                    self.close_button.setEnabled(False)
                    
                    self.close_anim_group = QParallelAnimationGroup()
                    
                    screen_geo = QApplication.primaryScreen().availableGeometry()
                    slide_anim = QPropertyAnimation(self, b"pos")
                    slide_anim.setDuration(500)
                    slide_anim.setStartValue(self.pos())
                    slide_anim.setEndValue(QPoint(
                        self.pos().x(),
                        screen_geo.bottom() + 100
                    ))
                    slide_anim.setEasingCurve(QEasingCurve.InBack)
                    
                    fade_anim = QPropertyAnimation(self, b"windowOpacity")
                    fade_anim.setDuration(500)
                    fade_anim.setStartValue(self.windowOpacity())
                    fade_anim.setEndValue(0.0)
                    fade_anim.setEasingCurve(QEasingCurve.InCubic)
                    
                    self.close_anim_group.addAnimation(slide_anim)
                    self.close_anim_group.addAnimation(fade_anim)
                    
                    def on_finished():
                        self.hide()
                        QTimer.singleShot(100, self.deleteLater)
                        self.close_anim_group = None
                    
                    self.close_anim_group.finished.connect(on_finished)
                    self.close_anim_group.start()
                
                def paintEvent(self, event):
                    # Draw background logo with rounded clip
                    painter = QPainter(self)
                    painter.setRenderHint(QPainter.Antialiasing)
                    painter.setRenderHint(QPainter.SmoothPixmapTransform)
                    
                    if self.background_pixmap and not self.background_pixmap.isNull():
                        scaled = self.background_pixmap.scaled(
                            self.size(), Qt.KeepAspectRatioByExpanding,
                            Qt.SmoothTransformation
                        )
                        x = (self.width() - scaled.width()) // 2
                        y = (self.height() - scaled.height()) // 2
                        
                        path = QPainterPath()
                        path.addRoundedRect(self.rect(), 28, 28)
                        painter.setClipPath(path)
                        painter.setOpacity(0.75)
                        painter.drawPixmap(x, y, scaled)
                        painter.setClipPath(QPainterPath())
                    
                    # Glass overlay
                    painter.setPen(Qt.NoPen)
                    gradient = QLinearGradient(0, 0, self.width(), self.height())
                    accent = self.theme['accent']
                    gradient.setColorAt(0, QColor(accent.red(), accent.green(), accent.blue(), 30))
                    gradient.setColorAt(0.5, QColor(accent.red(), accent.green(), accent.blue(), 15))
                    gradient.setColorAt(1, QColor(255, 255, 255, 10))
                    painter.setBrush(QBrush(gradient))
                    painter.drawRoundedRect(self.rect(), 28, 28)
            
            # Run Qt application with high DPI support
            QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
            app = QApplication([])
            notification = AnimatedNotification(title, description, notification_type, username)
            notification.show()
            app.exec()
            
            return True
            
        except ImportError as e:
            print(f"❌ PySide6 not installed: {e}")
            print("   Install with: pip install PySide6")
            return False
        except Exception as e:
            print(f"❌ Display error: {e}")
            traceback.print_exc()
            return False

# -------------------------------------------------------------------
# MAIN NOTIFICATION FUNCTION
# -------------------------------------------------------------------
def show_notification(title, description, notification_type="news", username=None):
    """
    Main function to show notification with sound and display
    """
    print(f"\n🔔 NOTIFICATION: {notification_type.upper()}")
    print(f"   Title: {title}")
    print(f"   Description: {description}")
    if username:
        print(f"   👤 User: {username}")
    
    # Play sound in background
    sound_thread = threading.Thread(
        target=play_sound_async,
        args=(notification_type,),
        daemon=True
    )
    sound_thread.start()
    
    # Show display
    display_success = show_notification_display(title, description, notification_type, username)
    return display_success

def show_notification_from_json(notification_json):
    try:
        data = json.loads(notification_json)
        title = data.get('title', 'Notification')
        description = data.get('description', '')
        notification_type = data.get('type', 'news')
        username = data.get('username', None)
        return show_notification(title, description, notification_type, username)
    except json.JSONDecodeError:
        return show_notification("Notification", notification_json, "news")

# -------------------------------------------------------------------
# CLASS INTERFACE
# -------------------------------------------------------------------
class NotificationSystem:
    @staticmethod
    def show(title, description, notification_type="news", username=None):
        return show_notification(title, description, notification_type, username)
    
    @staticmethod
    def show_from_json(json_string):
        return show_notification_from_json(json_string)
    
    @staticmethod
    def show_notification(title, description, notification_type="news", username=None):
        return show_notification(title, description, notification_type, username)

notification = NotificationSystem()
notification_system = NotificationSystem()

# -------------------------------------------------------------------
# COMMAND LINE
# -------------------------------------------------------------------
def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--display-only":
        if len(sys.argv) >= 5:
            username = sys.argv[5] if len(sys.argv) >= 6 else None
            print(f"📥 Display-only with username: {username}")
            NotificationDisplay.run_display(sys.argv[2], sys.argv[3], sys.argv[4], username)
        return
    
    print("📢 Notification System v2.0 (Aether Style)")
    print("=" * 50)
    
    if len(sys.argv) < 4:
        print("\nUsage:")
        print('  python notification.py "Title" "Description" "type" [username]')
        print('  python notification.py \'{"title":"Test","description":"Hello","type":"news","username":"john"}\'')
        print("\nTypes: 'news', 'live alert', or 'custom'")
        print("\nExamples:")
        print('  python notification.py "Update" "System update available" "news"')
        print('  python notification.py "ALERT" "Emergency situation" "live alert"')
        print('  python notification.py "Message" "John sent you a message" "custom" "john"')
        print('  python notification.py \'{"title":"Test","description":"Message","type":"live alert","username":"alice"}\'')
        print("\nRequired files:")
        print('  - sound_player.exe, news.wav, live.wav (optional)')
        print('  - logo.png (optional background)')
        print('  - PySide6 installed (pip install PySide6)')
        return
    
    if len(sys.argv) == 2 and sys.argv[1].startswith('{'):
        show_notification_from_json(sys.argv[1])
    else:
        title = sys.argv[1]
        description = sys.argv[2]
        notification_type = sys.argv[3]
        username = sys.argv[4] if len(sys.argv) >= 5 else None
        show_notification(title, description, notification_type, username)
    
    print("\n✅ Notification sent. Components are running independently.")
    print("   Python process can exit now.")

if __name__ == "__main__":
    main()