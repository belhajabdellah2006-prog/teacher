import os
import subprocess
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QMessageBox, QFrame, QPushButton, 
                              QProgressBar, QLabel, QSizePolicy)
from PySide6.QtCore import Qt, Signal, QSize, QByteArray, QTimer, QThread
from PySide6.QtGui import QPainter, QPixmap, QIcon, QBrush, QPen, QColor, QPainterPath, QFont
from PySide6.QtSvg import QSvgRenderer
import soundfile as sf

# ========== PROFILE IMAGE LOADER FOR AUDIO WIDGET ==========
class ProfileImageLoaderForAudio(QThread):
    loaded = Signal(str, QPixmap)
    
    def __init__(self, username, dimension="32x32", cache_manager=None):
        super().__init__()
        self.username = username
        self.dimension = dimension
        self.cache_manager = cache_manager
        
    def run(self):
        # Check cache first
        if self.cache_manager:
            cached_pixmap = self.cache_manager.get_pixmap(self.username)
            if cached_pixmap:
                self.loaded.emit(self.username, cached_pixmap)
                return
        
        # Download from server
        try:
            import requests
            profile_server_url = 'https://localhost:8443'
            url = f"{profile_server_url}/profile/{self.username}/{self.dimension}"
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                pixmap = QPixmap()
                pixmap.loadFromData(response.content)
                
                if not pixmap.isNull() and self.cache_manager:
                    self.cache_manager.save_to_cache(self.username, pixmap)
                
                self.loaded.emit(self.username, pixmap)
            else:
                print(f"Failed to load profile for {self.username}: {response.status_code}")
                if self.cache_manager:
                    cached_pixmap = self.cache_manager.load_from_cache(self.username)
                    if cached_pixmap:
                        self.loaded.emit(self.username, cached_pixmap)
        except Exception as e:
            print(f"Error loading profile image for {self.username}: {e}")
            if self.cache_manager:
                cached_pixmap = self.cache_manager.load_from_cache(self.username)
                if cached_pixmap:
                    self.loaded.emit(self.username, cached_pixmap)

class AvatarLabelForAudio(QLabel):
    def __init__(self, username, initial, color, cache_manager=None, parent=None):
        super().__init__(parent)
        self.username = username
        self.initial = initial
        self.color = color
        self.cache_manager = cache_manager
        self.pixmap = None
        self.setFixedSize(32, 32)
        self.setAlignment(Qt.AlignCenter)
        
        # Start loading profile image
        self.load_profile_image()
        
    def load_profile_image(self):
        self.loader = ProfileImageLoaderForAudio(self.username, "32x32", self.cache_manager)
        self.loader.loaded.connect(self.on_profile_loaded)
        self.loader.start()
        
    def on_profile_loaded(self, username, pixmap):
        if username == self.username:
            self.pixmap = pixmap
            self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
        
        path = QPainterPath()
        path.addEllipse(0, 0, self.width(), self.height())
        painter.setClipPath(path)
        
        if self.pixmap and not self.pixmap.isNull():
            scaled = self.pixmap.scaled(
                self.size(), 
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )
            x = (self.width() - scaled.width()) / 2
            y = (self.height() - scaled.height()) / 2
            painter.drawPixmap(x, y, scaled)
        else:
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(QColor(self.color)))
            painter.drawEllipse(0, 0, self.width(), self.height())
            
            font = painter.font()
            font.setPointSize(14)
            font.setBold(True)
            painter.setFont(font)
            painter.setPen(QPen(Qt.white))
            painter.drawText(self.rect(), Qt.AlignCenter, self.initial)

class AudioMessageWidget(QWidget):
    """Audio message widget with progress bar and play/pause controls"""
    
    playback_finished = Signal()
    play_requested = Signal(QWidget)

    def __init__(self, filename, username, main_window, cache=None, parent=None):
        super().__init__(parent)
        # Fix widget height to keep audio message rows consistent
        self.setFixedHeight(72)
        self.filename = filename
        self.username = username
        self.main_window = main_window
        self.is_playing = False
        self.is_user = username == "You"
        self.cache_manager = cache  # This is the ProfileCacheManager
        
        # Audio process
        self.audio_process = None
        self.position_timer = QTimer(self)
        self.position_timer.timeout.connect(self.update_position)
        self.current_position = 0
        self.duration = 0
        
        # Main layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 5, 0, 5)
        main_layout.setSpacing(10)
        
        # Alignment
        if self.is_user:
            main_layout.addStretch()
        
        # Avatar (only for received messages)
        if not self.is_user:
            avatar_color = "#5e5e5e"
            display_username = username
            self.avatar = AvatarLabelForAudio(username, display_username[0].upper(), avatar_color, self.cache_manager)
            main_layout.addWidget(self.avatar)
        
        # Message container
        self.message_frame = QFrame()
        self.message_frame.setStyleSheet(self.get_message_style())
        # Keep the inner frame height slightly smaller than the widget
        self.message_frame.setFixedHeight(56)
        self.message_frame.setSizePolicy(QSizePolicy.MinimumExpanding, QSizePolicy.MinimumExpanding)
        self.message_frame.setMinimumWidth(200)
        
        # Content layout
        content_layout = QVBoxLayout(self.message_frame)
        content_layout.setContentsMargins(15, 12, 15, 12)
        
        # Progress bar with play/pause button
        progress_layout = QHBoxLayout()
        progress_layout.setContentsMargins(0, 0, 0, 0)
        progress_layout.setSpacing(10)
        
        # Play/pause button
        self.play_button = QPushButton()
        self.play_button.setFixedSize(24, 24)
        self.play_button.setCursor(Qt.PointingHandCursor)
        self.play_button.setStyleSheet("background: transparent; border: none;")
        self.play_button.clicked.connect(self.toggle_playback)
        self.update_play_button_icon()
        progress_layout.addWidget(self.play_button)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 1000)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                height: 8px;
                background-color: %s;
                border-radius: 4px;
            }
            QProgressBar::chunk {
                background-color: %s;
                border-radius: 4px;
            }
        """ % ("rgba(255, 255, 255, 0.3)" if self.is_user else "rgba(0, 0, 0, 0.1)",
               "#ffffff" if self.is_user else "#FFC107"))
        
        progress_layout.addWidget(self.progress_bar, 1)
        
        # Duration label
        self.duration_label = QLabel("00:00")
        self.duration_label.setStyleSheet("font-size: 11px; color: %s;" % ("white" if self.is_user else "#666"))
        self.duration_label.setFixedWidth(40)
        progress_layout.addWidget(self.duration_label)
        
        content_layout.addLayout(progress_layout)
        main_layout.addWidget(self.message_frame)
        
        if not self.is_user:
            main_layout.addStretch()
        
        self.playback_finished.connect(self.on_playback_finished)
        if self.main_window and hasattr(self.main_window, 'handle_audio_play_request'):
            self.play_requested.connect(self.main_window.handle_audio_play_request)

        # Load audio file metadata
        self.load_audio_metadata()

    def load_audio_metadata(self):
        """Load audio file metadata without loading the entire file"""
        try:
            with sf.SoundFile(self.filename) as audio_file:
                self.duration = len(audio_file) / float(audio_file.samplerate)
                self.duration_label.setText(f" {self.format_duration(self.duration)}")
        except Exception as e:
            print(f"Error loading audio metadata: {e}")
            self.duration_label.setText("--:-- / --:--")

    def update_play_button_icon(self):
        if self.is_playing:
            svg_data = QByteArray("""<svg xmlns="https://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="white">
                <path fill-rule="evenodd" d="M2.25 12c0-5.385 4.365-9.75 9.75-9.75s9.75 4.365 9.75 9.75-4.365 9.75-9.75 9.75S2.25 17.385 2.25 12ZM9 8.25a.75.75 0 0 0-.75.75v6c0 .414.336.75.75.75h.75a.75.75 0 0 0 .75-.75V9a.75.75 0 0 0-.75-.75H9Zm5.25 0a.75.75 0 0 0-.75.75v6c0 .414.336.75.75.75H15a.75.75 0 0 0 .75-.75V9a.75.75 0 0 0-.75-.75h-.75Z" clip-rule="evenodd"/>
            </svg>""".encode('utf-8'))
        else:
            svg_data = QByteArray("""<svg xmlns="https://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="white">
                <path fill-rule="evenodd" d="M2.25 12c0-5.385 4.365-9.75 9.75-9.75s9.75 4.365 9.75 9.75-4.365 9.75-9.75 9.75S2.25 17.385 2.25 12Zm14.024-.983a1.125 1.125 0 0 1 0 1.966l-5.603 3.113A1.125 1.125 0 0 1 9 15.113V8.887c0-.857.921-1.4 1.671-.983l5.603 3.113Z" clip-rule="evenodd"/>
            </svg>""".encode('utf-8'))
        
        renderer = QSvgRenderer(svg_data)
        pixmap = QPixmap(24, 24)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        renderer.render(painter)
        painter.end()
        self.play_button.setIcon(QIcon(pixmap))

    def toggle_playback(self):
        if self.is_playing:
            self.stop_playback()
        else:
            self.play_requested.emit(self)
            self.start_playback()

    def start_playback(self):
        if self.audio_process and self.audio_process.poll() is None:
            self.audio_process.terminate()
        
        try:
            self.audio_process = subprocess.Popen([
                'ffplay', '-nodisp', '-autoexit', 
                '-loglevel', 'quiet', self.filename
            ])
            
            self.is_playing = True
            self.update_play_button_icon()
            self.position_timer.start(100)
            
        except Exception as e:
            print(f"Error playing audio: {e}")
            QMessageBox.critical(self, "Playback Error", "Could not play audio file")

    def stop_playback(self):
        if self.audio_process and self.audio_process.poll() is None:
            self.audio_process.terminate()
            self.audio_process.wait()
        
        self.is_playing = False
        self.current_position = 0
        self.progress_bar.setValue(0)
        self.position_timer.stop()
        self.update_play_button_icon()
        self.playback_finished.emit()

    def update_position(self):
        if self.audio_process and self.audio_process.poll() is not None:
            self.on_playback_finished()
            return
        
        if self.duration > 0:
            self.current_position += 0.1
            progress = min(int((self.current_position / self.duration) * 1000), 1000)
            self.progress_bar.setValue(progress)
            
            remaining = max(0, self.duration - self.current_position)
            self.duration_label.setText(
                f"{self.format_duration(self.current_position)}"
            )

    def on_playback_finished(self):
        self.is_playing = False
        self.current_position = 0
        self.progress_bar.setValue(0)
        self.position_timer.stop()
        self.update_play_button_icon()
        self.duration_label.setText(f"{self.format_duration(self.duration)}")

    def format_duration(self, seconds):
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f"{minutes:02d}:{seconds:02d}"

    def get_message_style(self):
        # Yellow-themed audio bubbles
        if self.is_user:
            return """
                background-color: #FFD54F;
                color: #222;
                border-radius: 15px;
                border-bottom-right-radius: 5px;
            """
        else:
            return """
                background-color: #FFEB3B;
                color: #222;
                border-radius: 15px;
                border-bottom-left-radius: 5px;
            """