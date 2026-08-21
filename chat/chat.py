"""
Teacher Chat Module - Integrated as a Widget
Provides real-time text, audio, and permission request functionality
"""

import sys
import os
import socket
import sounddevice as sd
import soundfile as sf
from threading import Thread
import ssl
import json
from cryptography.fernet import Fernet
from datetime import datetime

from PySide6.QtCore import Qt, QTimer, QThread, Signal, QObject, Slot
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QPushButton, QLabel,
                               QMessageBox, QHBoxLayout, QScrollArea, QFrame,
                               QSizePolicy)
from PySide6.QtGui import QColor, QPalette, QPixmap, QPainter, QPainterPath, QBrush, QPen

# Import audio widgets (assumed to be in the same directory or available)
try:
    from audio_recorder_button import AudioRecorderButton
    from audio_message_widget import AudioMessageWidget
except ImportError:
    # Fallback: create dummy classes if the imports fail
    print("⚠️ Warning: audio_recorder_button or audio_message_widget not found")
    class AudioRecorderButton(QPushButton):
        recording_started = Signal()
        recording_stopped = Signal()
        def __init__(self, parent=None):
            super().__init__("🎤", parent)
            self.setFixedSize(60, 60)
            self.setStyleSheet("""
                QPushButton {
                    background-color: #0078d4;
                    color: white;
                    border: none;
                    border-radius: 30px;
                    font-size: 24px;
                }
                QPushButton:hover { background-color: #0066b3; }
                QPushButton:pressed { background-color: #005299; }
            """)
    
    class AudioMessageWidget(QWidget):
        play_requested = Signal(object)
        def __init__(self, path, username, main_window=None, cache=None, parent=None):
            super().__init__(parent)
            self.path = path
            self.username = username
            layout = QHBoxLayout(self)
            layout.setContentsMargins(0, 5, 0, 5)
            self.setStyleSheet("background-color: #e8f0fe; border-radius: 12px; padding: 8px;")
        def stop_playback(self):
            pass

# Import token manager (assumed to be in the parent directory)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# DO NOT validate token at import time - will be retrieved in __init__
print("📝 Chat module loaded (token validation deferred to __init__)")

# Import notification (optional)
try:
    from notification import notification_system as notification
except ImportError:
    print("⚠️ Warning: notification not found")
    class notification:
        @staticmethod
        def show_notification(title="", description="", notification_type="", username=None):
            print(f"🔔 {title}: {description}")

profile_server_url = 'https://localhost:8443'

# ========== PROFILE CACHE MANAGER ==========
class ProfileCacheManager:
    """Manages local caching of profile images - NO DISK CACHING"""
    
    def __init__(self):
        # NO disk caching - only memory for current session
        self.memory_cache = {}
        
    def get_profile_path(self, username):
        # No file path needed - always fetch from server
        return None
    
    def has_cached(self, username):
        # Always return False to force server fetch
        return False
    
    def load_from_cache(self, username):
        # Never load from disk cache
        return None
    
    def save_to_cache(self, username, pixmap):
        # Only keep in memory for current session
        if pixmap and not pixmap.isNull():
            self.memory_cache[username] = pixmap
            print(f"💾 Cached profile for {username} in memory (session only)")
    
    def get_pixmap(self, username):
        # Check memory cache only (session-only)
        if username in self.memory_cache:
            return self.memory_cache[username]
        return None
    
    def clear_memory_cache(self):
        """Clear the in-memory cache on app close"""
        self.memory_cache.clear()
        print("🧹 Memory cache cleared")

# ========== PROFILE IMAGE LOADER ==========
class ProfileImageLoader(QThread):
    loaded = Signal(str, QPixmap)
    
    def __init__(self, username, dimension="480x480", cache_manager=None):
        super().__init__()
        self.username = username
        self.dimension = dimension
        self.cache_manager = cache_manager
        
    def run(self):
        # Check memory cache only (no disk cache)
        if self.cache_manager:
            cached_pixmap = self.cache_manager.get_pixmap(self.username)
            if cached_pixmap:
                self.loaded.emit(self.username, cached_pixmap)
                return
        
        # Always fetch from server - NO DISK CACHING
        try:
            import requests
            # Disable SSL verification for development
            requests.packages.urllib3.disable_warnings()
            url = f"{profile_server_url}/profile/{self.username}/{self.dimension}"
            response = requests.get(url, timeout=5, verify=False)
            
            if response.status_code == 200:
                pixmap = QPixmap()
                pixmap.loadFromData(response.content)
                
                if not pixmap.isNull() and self.cache_manager:
                    # Store in memory only (no disk)
                    self.cache_manager.save_to_cache(self.username, pixmap)
                
                self.loaded.emit(self.username, pixmap)
            else:
                print(f"Failed to load profile for {self.username}: {response.status_code}")
                # Don't fall back to disk cache - just use default avatar
        except Exception as e:
            print(f"Error loading profile image for {self.username}: {e}")
            # Don't fall back to disk cache - just use default avatar

# ========== AVATAR LABEL ==========
class AvatarLabel(QLabel):
    def __init__(self, username, initial, color=None, cache_manager=None, parent=None):
        super().__init__(parent)
        self.username = username
        self.initial = initial
        self.color = color
        self.cache_manager = cache_manager
        self.pixmap = None
        self.setFixedSize(40, 40)
        self.setAlignment(Qt.AlignCenter)
        self.load_profile_image()
        
    def load_profile_image(self):
        self.loader = ProfileImageLoader(self.username, "40x40", self.cache_manager)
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
            painter.setBrush(QBrush(QColor(self.color or "#5e5e5e")))
            painter.drawEllipse(0, 0, self.width(), self.height())
            
            font = painter.font()
            font.setPointSize(14)
            font.setBold(True)
            painter.setFont(font)
            painter.setPen(QPen(Qt.white))
            painter.drawText(self.rect(), Qt.AlignCenter, self.initial)

# ========== PERMISSION REQUEST WIDGET ==========
class PermissionRequestWidget(QWidget):
    """Widget for displaying permission requests with Accept/Reject buttons"""
    
    def __init__(self, username, cache_manager=None, parent=None):
        super().__init__(parent)
        self.username = username
        self.cache_manager = cache_manager
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.MinimumExpanding)
        # Keep permission request widgets a consistent, fixed height
        self.setFixedHeight(144)
        
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 5, 0, 5)
        main_layout.setSpacing(10)
        
        main_layout.addStretch()
        
        # Avatar
        self.avatar = AvatarLabel(username, username[0].upper(), "#5e5e5e", self.cache_manager)
        main_layout.addWidget(self.avatar)
        
        # Message container (permission request) - use yellow theme
        self.message_frame = QFrame()
        self.message_frame.setStyleSheet("""
            background-color: #FFD54F;
            color: #222;
            border-radius: 12px;
            border: none;
        """)
        # Keep inner message frame slightly smaller than the widget height
        self.message_frame.setFixedHeight(112)
        self.message_frame.setSizePolicy(QSizePolicy.MinimumExpanding, QSizePolicy.MinimumExpanding)
        self.message_frame.setMinimumWidth(200)
        
        content_layout = QVBoxLayout(self.message_frame)
        content_layout.setContentsMargins(15, 12, 15, 12)
        content_layout.setSpacing(8)
        
        # Header
        header_layout = QHBoxLayout()
        self.user_label = QLabel(username)
        self.user_label.setStyleSheet("font-weight: bold; font-size: 14px; color: #333;")
        header_layout.addWidget(self.user_label)
        
        self.time_label = QLabel(datetime.now().strftime("%H:%M"))
        self.time_label.setStyleSheet("font-size: 11px; color: #666;")
        header_layout.addStretch()
        header_layout.addWidget(self.time_label)
        content_layout.addLayout(header_layout)
        
        # Message text
        self.text_label = QLabel("🎤 Requesting permission to speak")
        self.text_label.setStyleSheet("font-size: 14px; color: #333; padding: 5px 0;")
        content_layout.addWidget(self.text_label)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.accept_btn = QPushButton(" Accept")
        self.accept_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 8px 18px;
                font-weight: 600;
                font-size: 13px;
                box-shadow: 0 2px 6px rgba(0,0,0,0.08);
                transition: background-color 120ms ease, transform 120ms ease;
            }
            QPushButton:hover {
                background-color: #43a047;
                transform: translateY(-1px);
            }
            QPushButton:pressed {
                background-color: #388e3c;
                transform: translateY(0);
            }
        """)
        # Fixed height for modern button appearance
        self.accept_btn.setFixedHeight(36)
        self.accept_btn.setCursor(Qt.PointingHandCursor)
        
        self.reject_btn = QPushButton("❌ Reject")
        self.reject_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 8px 18px;
                font-weight: 600;
                font-size: 13px;
                box-shadow: 0 2px 6px rgba(0,0,0,0.08);
                transition: background-color 120ms ease, transform 120ms ease;
            }
            QPushButton:hover {
                background-color: #e53935;
                transform: translateY(-1px);
            }
            QPushButton:pressed {
                background-color: #c62828;
                transform: translateY(0);
            }
        """)
        # Fixed height for modern button appearance
        self.reject_btn.setFixedHeight(36)
        self.reject_btn.setCursor(Qt.PointingHandCursor)
        
        button_layout.addStretch()
        button_layout.addWidget(self.accept_btn)
        button_layout.addWidget(self.reject_btn)
        content_layout.addLayout(button_layout)
        
        main_layout.addWidget(self.message_frame)
        main_layout.addStretch()
    
    def set_respond_callback(self, callback):
        """Set the callback for when a response is made"""
        self.accept_btn.clicked.connect(lambda: callback(self.username, True))
        self.reject_btn.clicked.connect(lambda: callback(self.username, False))

# ========== MESSAGE WIDGET ==========
class MessageWidget(QWidget):
    def __init__(self, message, username, cache_manager=None, parent=None, timestamp=None, unread=False):
        super().__init__(parent)
        self.is_user = (username == USERNAME or username == "You")  # USERNAME will be set in __init__
        self.timestamp = timestamp if timestamp else datetime.now()
        self.cache_manager = cache_manager
        self.unread = unread
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.MinimumExpanding)
        if username == "System":
            # Keep system messages a consistent height
            self.setFixedHeight(72)
        
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 5, 0, 5)
        main_layout.setSpacing(10)
        
        if self.is_user:
            main_layout.addStretch()
        
        avatar_color = "#0078d4" if self.is_user else "#5e5e5e"
        display_username = "You" if self.is_user else username
        
        if not self.is_user:
            self.avatar = AvatarLabel(username, display_username[0].upper(), avatar_color, self.cache_manager)
            main_layout.addWidget(self.avatar)
        
        self.message_frame = QFrame()
        self.message_frame.setStyleSheet(self.get_message_style())
        # For user messages keep expanding; for others allow preferred width so frame
        # will size according to text (up to a max width)
        if self.is_user:
            self.message_frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.MinimumExpanding)
            self.message_frame.setMinimumWidth(100)
        else:
            self.message_frame.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.MinimumExpanding)
            self.message_frame.setMaximumWidth(520)
        if username == "System":
            self.message_frame.setFixedHeight(56)
        
        content_layout = QVBoxLayout(self.message_frame)
        content_layout.setContentsMargins(12, 10, 12, 10)
        content_layout.setSpacing(5)
        
        header_layout = QHBoxLayout()
        self.user_label = QLabel(username)
        self.user_label.setStyleSheet("font-weight: bold; font-size: 12px;")
        header_layout.addWidget(self.user_label)

        self.time_label = QLabel(self.timestamp.strftime("%H:%M"))
        time_style = "font-size: 10px; color: %s;" % ("white" if self.is_user else "#666")
        self.time_label.setStyleSheet(time_style)
        header_layout.addStretch()
        header_layout.addWidget(self.time_label)
        
        self.unread_dot = QLabel()
        self.unread_dot.setFixedSize(10, 10)
        self.unread_dot.setStyleSheet("background-color: red; border-radius: 5px;")
        self.unread_dot.setVisible(unread)
        header_layout.addWidget(self.unread_dot)
        
        content_layout.addLayout(header_layout)
        
        self.text_label = QLabel(message)
        if username == "System":
            self.text_label.setStyleSheet("font-size: 14px; color: white;")
        else:
            self.text_label.setStyleSheet("font-size: 14px;")
        self.text_label.setWordWrap(True)
        content_layout.addWidget(self.text_label)
        
        main_layout.addWidget(self.message_frame)
        
        if not self.is_user:
            main_layout.addStretch()
        
        self.message_frame.mousePressEvent = self.mark_as_read_event
    
    def mark_as_read_event(self, event):
        self.mark_as_read()
    
    def mark_as_read(self):
        if self.unread_dot.isVisible():
            self.unread_dot.hide()
            self.unread = False
    
    def get_message_style(self):
        # Use yellow-themed message bubbles for both audio/other widgets as requested.
        if self.is_user:
            return """
                background-color: #FFD54F;
                color: #222;
                border-radius: 12px;
                border-bottom-right-radius: 3px;
            """
        else:
            return """
                background-color: #FFEB3B;
                color: #222;
                border-radius: 12px;
                border-bottom-left-radius: 3px;
            """

# ========== AUDIO RECORDER THREAD FOR TEACHER ==========
class AudioRecorderThread(QThread):
    volume_updated = Signal(float)
    recording_finished = Signal(object)
    
    def __init__(self, input_device, sample_rate=44100, channels=2):
        super().__init__()
        self.input_device = input_device
        self.sample_rate = sample_rate
        self.channels = channels
        self.recording = False
        self.audio_data = []
        
    def run(self):
        try:
            self.recording = True
            self.audio_data = []
            
            def audio_callback(indata, frames, time, status):
                if self.recording:
                    self.audio_data.extend(indata.copy())
                    if len(indata) > 0:
                        volume = min(1.0, abs(indata).mean() * 8)
                        self.volume_updated.emit(volume)
            
            self.stream = sd.InputStream(
                callback=audio_callback,
                samplerate=self.sample_rate,
                channels=self.channels,
                device=self.input_device,
                dtype='float32'
            )
            self.stream.start()
            
            while self.recording:
                self.msleep(100)
                
        except Exception as e:
            print(f"Recording thread error: {e}")
        finally:
            if hasattr(self, 'stream') and self.stream:
                self.stream.stop()
                self.stream.close()
    
    def stop_recording(self):
        self.recording = False
        self.msleep(200)
        self.recording_finished.emit(self.audio_data)

# ========== CONNECTION THREAD ==========
class ConnectionThread(QThread):
    """Thread for connecting to the server without blocking the UI"""
    connected = Signal(object, object)  # socket, cipher
    error = Signal(str)
    
    def __init__(self, token, room, username):
        super().__init__()
        self.token = token
        self.room = room
        self.username = username
        
    def run(self):
        try:
            print("🔌 Attempting to connect to server...")
            
            # Create SSL context that doesn't verify certificate
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            
            # Create socket and connect
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)  # 10 second timeout
            
            print(f"🔌 Connecting to localhost:5003...")
            sock.connect(('localhost', 5003))
            print(" Socket connected")
            
            # Wrap with SSL
            audio_sock = context.wrap_socket(sock, server_hostname='localhost')
            print(" SSL handshake complete")
            
            # Send login
            login = json.dumps({
                'token': self.token,
                'room': self.room,
                'role': 'teacher'  # Important: role is 'teacher'
            })
            print(f"📤 Sending login: {login}")
            audio_sock.sendall(login.encode())
            
            # Receive response
            response = audio_sock.recv(1024).decode()
            print(f"📥 Received response: {response}")
            resp = json.loads(response)
            
            if resp.get('status') != 'success':
                raise Exception(resp.get('message', 'Login failed'))
            
            # Get encryption key (for compatibility only)
            print("🔑 Requesting encryption key...")
            audio_sock.sendall(b'GET_KEY')
            key = audio_sock.recv(1024)
            cipher = Fernet(key)
            print(" Encryption key received")
            
            self.connected.emit(audio_sock, cipher)
            
        except socket.timeout:
            self.error.emit("Connection timeout - server not responding")
        except ConnectionRefusedError:
            self.error.emit("Connection refused - server may not be running")
        except Exception as e:
            self.error.emit(f"Connection error: {str(e)}")
            print(f"❌ Connection error: {e}")

# ========== MESSAGE RECEIVER THREAD ==========
class MessageReceiverThread(QThread):
    """Thread for receiving messages from the server"""
    new_audio = Signal(str, str)
    new_text = Signal(str, str)
    permission_request = Signal(str)
    connection_lost = Signal()
    
    def __init__(self, socket, cipher):
        super().__init__()
        self.socket = socket
        self.cipher = cipher  # Kept for compatibility but NOT used for decryption
        self.running = True
        self.audio_folder = "audio_sendreceive"
        os.makedirs(self.audio_folder, exist_ok=True)
        
    def stop(self):
        self.running = False
        
    def run(self):
        while self.running:
            try:
                self.socket.settimeout(1.0)
                
                try:
                    type_len = self.socket.recv(4)
                except socket.timeout:
                    continue
                except socket.error as e:
                    print(f"Socket error: {e}")
                    break
                    
                if not type_len or len(type_len) != 4:
                    print("Connection closed by server")
                    break
                
                msg_type = self.socket.recv(int.from_bytes(type_len, 'big')).decode()
                print(f"📥 [DEBUG] Received message type: {msg_type}")
                
                if msg_type == 'TEXT_MESSAGE':
                    self._receive_text()
                elif msg_type == 'AUDIO_MESSAGE':
                    self._receive_audio()
                elif msg_type == 'PERMISSION_REQUEST':
                    print("📥 [DEBUG] PERMISSION_REQUEST received, calling _receive_permission_request")
                    self._receive_permission_request()
                elif msg_type == 'HISTORY_BATCH':
                    self._receive_history()
                else:
                    print(f"Unknown message type: {msg_type}")
                    
            except Exception as e:
                print(f"Receive error: {e}")
                break
                
        self.connection_lost.emit()
        
    def _receive_text(self):
        try:
            length = int.from_bytes(self.socket.recv(4), 'big')
            raw_data = b''
            while len(raw_data) < length:
                chunk = self.socket.recv(min(4096, length - len(raw_data)))
                if not chunk:
                    break
                raw_data += chunk
            
            username_len = int.from_bytes(self.socket.recv(4), 'big')
            username = self.socket.recv(username_len).decode()
            
            # Parse JSON directly (NO DECRYPTION)
            data = json.loads(raw_data.decode('utf-8'))
            msg = data.get('content', '')
            self.new_text.emit(msg, username)
        except Exception as e:
            print(f"Error receiving text: {e}")
            
    def _receive_audio(self):
        try:
            length = int.from_bytes(self.socket.recv(4), 'big')
            raw_data = b''
            while len(raw_data) < length:
                chunk = self.socket.recv(min(4096, length - len(raw_data)))
                if not chunk:
                    break
                raw_data += chunk
            
            # Try parsing as JSON first
            try:
                data = json.loads(raw_data.decode('utf-8'))
                username = data.get('username', '')
                filename = data.get('filename', '')
                file_data_hex = data.get('file_data', '')
                file_data = bytes.fromhex(file_data_hex) if file_data_hex else b''
                
                if file_data:
                    save_path = os.path.join(self.audio_folder, f"received_{filename}")
                    with open(save_path, 'wb') as f:
                        f.write(file_data)
                    self.new_audio.emit(save_path, username)
                    return
            except Exception as e:
                print(f"JSON audio parse failed: {e}")
            
            # Try parsing as FlatBuffers
            try:
                # Import FlatBuffers if available
                import flatbuffers
                from Attention import Envelope, AudioMessage
                
                envelope = Envelope.EnvelopeGetRootAs(raw_data, 0)
                inner_type = envelope.MsgType().decode() if envelope.MsgType() else ''
                payload = envelope.PayloadAsNumpy().tobytes() if envelope.PayloadLength() > 0 else b''
                
                if inner_type == 'AUDIO_MESSAGE':
                    audio = AudioMessage.AudioMessageGetRootAs(payload, 0)
                    username = audio.Username().decode() if audio.Username() else ''
                    filename = audio.Filename().decode() if audio.Filename() else ''
                    file_data = audio.FileDataAsNumpy().tobytes() if audio.FileDataLength() > 0 else b''
                    
                    if file_data:
                        save_path = os.path.join(self.audio_folder, f"received_{filename}")
                        with open(save_path, 'wb') as f:
                            f.write(file_data)
                        self.new_audio.emit(save_path, username)
                        return
            except Exception as e:
                print(f"FlatBuffers audio parse failed: {e}")
            
        except Exception as e:
            print(f"Error receiving audio: {e}")
            
    def _receive_permission_request(self):
        try:
            print("📨 [DEBUG] _receive_permission_request started")
            
            # Read the length of the data
            length_data = self.socket.recv(4)
            if not length_data or len(length_data) != 4:
                print("❌ [DEBUG] Failed to read length for permission request")
                return
                
            length = int.from_bytes(length_data, 'big')
            print(f"📨 [DEBUG] Permission request data length: {length} bytes")
            
            # Read the actual data
            raw_data = b''
            while len(raw_data) < length:
                chunk = self.socket.recv(min(4096, length - len(raw_data)))
                if not chunk:
                    break
                raw_data += chunk
            
            print(f"📨 [DEBUG] Received {len(raw_data)} bytes of permission request data")
            print(f"📨 [DEBUG] Raw data preview: {raw_data[:200]}...")
            
            # Try parsing as JSON first (this is what the student sends)
            try:
                data = json.loads(raw_data.decode('utf-8'))
                print(f"📨 [DEBUG] Parsed JSON: {data}")
                student_name = data.get('student', '')
                timestamp = data.get('timestamp', '')
                print(f"📨 [DEBUG] Student: {student_name}, Timestamp: {timestamp}")
                
                if student_name:
                    print(f" [DEBUG] Emitting permission_request signal for: {student_name}")
                    self.permission_request.emit(student_name)
                    return
                else:
                    print(f"⚠️ [DEBUG] No 'student' field in JSON data")
            except Exception as e:
                print(f"❌ [DEBUG] JSON parse failed: {e}")
            
            # Try parsing as FlatBuffers
            try:
                import flatbuffers
                from Attention import Envelope, PermissionRequest
                
                envelope = Envelope.EnvelopeGetRootAs(raw_data, 0)
                inner_type = envelope.MsgType().decode() if envelope.MsgType() else ''
                payload = envelope.PayloadAsNumpy().tobytes() if envelope.PayloadLength() > 0 else b''
                
                if inner_type == 'PERMISSION_REQUEST':
                    req = PermissionRequest.PermissionRequestGetRootAs(payload, 0)
                    student_name = req.Student().decode() if req.Student() else ''
                    if student_name:
                        print(f" [DEBUG] Parsed FlatBuffers: student={student_name}")
                        self.permission_request.emit(student_name)
                        return
            except Exception as e:
                print(f"❌ [DEBUG] FlatBuffers parse failed: {e}")
            
            print(f"⚠️ [DEBUG] Could not parse permission request data")
            
        except Exception as e:
            print(f"❌ [DEBUG] Error in _receive_permission_request: {e}")
            import traceback
            traceback.print_exc()
            
    def _receive_history(self):
        try:
            length = int.from_bytes(self.socket.recv(4), 'big')
            raw_data = b''
            while len(raw_data) < length:
                chunk = self.socket.recv(4096)
                if not chunk:
                    break
                raw_data += chunk
            print("📜 History ignored (teacher shows only live messages)")
        except Exception as e:
            print(f"Error receiving history: {e}")

# ========== CLIENT SIGNALS ==========
class ClientSignals(QObject):
    new_audio = Signal(str, str)
    new_text = Signal(str, str)
    permission_request = Signal(str)
    connection_status = Signal(bool, str)

# ========== TEACHER CHAT CLIENT (WIDGET VERSION) ==========
class TeacherChatClient(QWidget):
    """Teacher Chat Client as a QWidget - can be embedded in any container"""
    
    # Signals for parent to listen to new events
    new_text_received = Signal(str, str)          # message, username
    new_audio_received = Signal(str, str)        # filepath, username
    new_permission_request = Signal(str)         # student name
    connection_status_changed = Signal(bool, str) # connected, message
    
    def __init__(self, parent=None):
        super().__init__(parent)
        print("🔧 Initializing TeacherChatClient (widget)...")
        
        # Get token from token_manager (should already be set by main())
        from token_manager import get_current_room, get_token, get_username
        
        self.username = get_username() or "Teacher"
        self.room = get_current_room() or "room1"
        self.token = get_token()
        
        if not self.token:
            print("⚠️ No token available - chat may not work properly")
            # Show a message but don't crash
            QTimer.singleShot(100, lambda: QMessageBox.warning(
                self, 
                "Authentication Required", 
                "No valid authentication token found.\n"
                "Please log in first to use the chat feature."
            ))
        
        print(f"📝 Chat client initialized with Room: {self.room}, Username: {self.username}, Token: {'✅ Present' if self.token else '❌ Missing'}")
        
        self.audio_folder = "audio_sendreceive"
        os.makedirs(self.audio_folder, exist_ok=True)

        self.sample_rate = 44100
        self.channels = 2
        self.temp_filename = os.path.join(self.audio_folder, "temp_audio.wav")
        self.signals = ClientSignals()
        self.audio_sock = None
        self.cipher = None
        self.current_playing_audio = None
        self.pending_students = {}
        self.recorder_thread = None
        self.pending_widgets = {}
        self.connection_thread = None
        self.receiver_thread = None
        
        self.profile_cache_manager = ProfileCacheManager()

        self.signals.new_audio.connect(self.display_received_audio)
        self.signals.new_text.connect(self.display_received_text)
        self.signals.permission_request.connect(self.display_permission_request)
        self.signals.connection_status.connect(self.on_connection_status)

        print("🔧 Getting input device...")
        self.input_device = self.get_default_input_device()
        if self.input_device is None:
            print("No audio device detected - recording will be disabled")

        print("🔧 Initializing UI...")
        self.init_ui()
        
        # Connect to server asynchronously
        print("🔧 Starting connection thread...")
        self.connect_to_server()
        #self._is_connected = False

    def get_default_input_device(self):
        try:
            devices = sd.query_devices()
            for i, dev in enumerate(devices):
                if dev['max_input_channels'] > 0:
                    print(f"Found input device: {i} - {dev['name']}")
                    return i
            return None
        except Exception as e:
            print(f"Error querying audio devices: {e}")
            return None

    def init_ui(self):
        """Initialize the user interface"""
        self.setStyleSheet("""
            QWidget {
                background-color: #f0f0f0;
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Scroll area for messages
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        # Blue ocean background for message area
        self.scroll.setStyleSheet("background: #0B74B8; border: none;")
        self.scroll_content = QWidget()
        self.messages_layout = QVBoxLayout(self.scroll_content)
        self.messages_layout.setContentsMargins(15, 15, 15, 15)
        self.messages_layout.setSpacing(10)
        self.messages_layout.addStretch()  # Important: Add stretch at the end
        self.scroll.setWidget(self.scroll_content)
        main_layout.addWidget(self.scroll)

        # Input area - only audio recorder button
        input_frame = QFrame()
        input_frame.setStyleSheet("background: white; border-top: 1px solid #ddd;")
        input_frame.setFixedHeight(80)
        input_layout = QHBoxLayout(input_frame)
        input_layout.setContentsMargins(15, 10, 15, 10)
        input_layout.setAlignment(Qt.AlignCenter)

        self.recorder_button = AudioRecorderButton()
        if self.input_device is None:
            self.recorder_button.setEnabled(False)
            self.recorder_button.setToolTip("No audio input device detected")
        else:
            self.recorder_button.recording_started.connect(self.start_recording)
            self.recorder_button.recording_stopped.connect(self.stop_recording)
        self.recorder_button.setEnabled(False)  # Disabled until connected
        input_layout.addWidget(self.recorder_button)

        self.status_label = QLabel("Connecting to server...")
        self.status_label.setStyleSheet("color: #666; font-size: 12px; padding-left: 15px;")
        input_layout.addWidget(self.status_label)

        main_layout.addWidget(input_frame)
        
        print(" UI initialized")

    def connect_to_server(self):
        """Start the connection thread"""
        if not self.token:
            self.status_label.setText("❌ No authentication token")
            self.recorder_button.setEnabled(False)
            return
            
        self.status_label.setText("Connecting to server...")
        self.recorder_button.setEnabled(False)
        
        self.connection_thread = ConnectionThread(self.token, self.room, self.username)
        self.connection_thread.connected.connect(self.on_connected)
        self.connection_thread.error.connect(self.on_connection_error)
        self.connection_thread.start()

    def on_connected(self, audio_sock, cipher):
        """Called when connection is established"""
        print(" [DEBUG] on_connected called")
        self.audio_sock = audio_sock
        self.cipher = cipher
        
        # Start message receiver thread
        self.receiver_thread = MessageReceiverThread(audio_sock, cipher)
        self.receiver_thread.new_audio.connect(self.signals.new_audio.emit)
        self.receiver_thread.new_text.connect(self.signals.new_text.emit)
        self.receiver_thread.permission_request.connect(self.signals.permission_request.emit)
        self.receiver_thread.connection_lost.connect(self.on_connection_lost)
        self.receiver_thread.start()
        
        # Enable UI
        self.recorder_button.setEnabled(True)
        self.status_label.setText("Connected! Press microphone to record and send audio")
        print(" Connected to server successfully")
        
        self.signals.connection_status.emit(True, "Connected")
        self.connection_status_changed.emit(True, "Connected")
        self._is_connected = True

    def on_connection_error(self, error_msg):
        """Called when connection fails"""
        self.status_label.setText(f"Connection failed: {error_msg}")
        self.recorder_button.setEnabled(False)
        print(f"❌ Connection error: {error_msg}")
        
        # Show error dialog
        QMessageBox.warning(self, "Connection Error", 
            f"Failed to connect to server:\n\n{error_msg}\n\n"
            "Please make sure the server is running and try again.")
        
        self.signals.connection_status.emit(False, error_msg)
        self.connection_status_changed.emit(False, error_msg)

    def on_connection_lost(self):
        """Called when connection is lost"""
        self.status_label.setText("Connection lost to server")
        self.recorder_button.setEnabled(False)
        print("❌ Connection lost")
        
        QMessageBox.warning(self, "Connection Lost", 
            "Connection to the server was lost.\n\n"
            "Please restart the application.")
        
        self.signals.connection_status.emit(False, "Connection lost")
        self.connection_status_changed.emit(False, "Connection lost")

    def on_connection_status(self, success, message):
        """Handle connection status updates"""
        if success:
            print(f" {message}")
        else:
            print(f"❌ {message}")

    # ---------- Display permission request ----------
    def display_permission_request(self, student):
        """Display a permission request from a student"""
        print(f"👤 [DEBUG] display_permission_request called for: {student}")
        
        if student in self.pending_students:
            print(f"⚠️ [DEBUG] Student {student} already has a pending request")
            return
        
        # Create permission request widget
        widget = PermissionRequestWidget(student, self.profile_cache_manager)
        widget.set_respond_callback(self.respond_to_request)
        
        # Store reference
        self.pending_students[student] = widget
        self.pending_widgets[student] = widget
        
        # Insert before stretch (at the end)
        count = self.messages_layout.count()
        print(f"📊 [DEBUG] Layout count: {count} items")
        
        # Insert before the stretch (which is the last item)
        self.messages_layout.insertWidget(count - 1, widget)
        self.scroll_to_bottom()
        
        self.status_label.setText(f"📨 Permission request from {student}")
        print(f" [DEBUG] Permission request widget added for {student}")
        
        # Emit signal for parent (to show red dot)
        self.new_permission_request.emit(student)
        
        # Show notification with student's profile image
        try:
            notification.show_notification(
                title=f"🎤 Permission Request",
                description=f"{student} wants to speak",
                notification_type="live alert",
                username=student  # This will load the student's profile image
            )
        except Exception as e:
            print(f"Notification error: {e}")


    def respond_to_request(self, student, accept):
        """Handle teacher's response to a permission request"""
        print(f"📤 [DEBUG] respond_to_request: {student}, accept={accept}")

        # Remove widget from chat
        widget = self.pending_widgets.pop(student, None)
        if widget:
            self.messages_layout.removeWidget(widget)
            widget.deleteLater()
        self.pending_students.pop(student, None)

        # Prepare and send response (network part)
        response = {
            'student': student,
            'accept': accept,
            'countdown': 3 if accept else 0
        }
        payload = json.dumps(response).encode('utf-8')

        try:
            msg_type = b'PERMISSION_RESPONSE'
            self.audio_sock.sendall(len(msg_type).to_bytes(4, 'big'))
            self.audio_sock.sendall(msg_type)
            self.audio_sock.sendall(len(payload).to_bytes(4, 'big'))
            self.audio_sock.sendall(payload)
            print(f" [DEBUG] Sent permission response to {student}: {'Accepted' if accept else 'Rejected'}")
        except Exception as e:
            print(f"❌ Failed to send response: {e}")
            self.status_label.setText("Failed to send response")
            return   # Stop here; don't update UI if send failed

        # Update UI (status label and chat messages)
        try:
            status_msg = f" {student} can speak!" if accept else f" {student} rejected"
            self.status_label.setText(status_msg)

            if accept:
                self.display_received_text(f" {student} Accepted ", "System")
            else:
                self.display_received_text(f"{student} rejected", "System")
        except Exception as e:
            print(f"⚠️ Failed to update UI after response: {e}")




    def start_recording(self):
        try:
            self.recorder_thread = AudioRecorderThread(
                self.input_device,
                self.sample_rate,
                self.channels
            )
            self.recorder_thread.recording_finished.connect(self.on_recording_finished)
            self.recorder_thread.start()
            self.status_label.setText("🔴 Recording... Click again to stop")
            print(" Recording started")
        except Exception as e:
            print(f"❌ Recording error: {e}")
            QMessageBox.critical(self, "Recording Error", str(e))

    def stop_recording(self):
        if self.recorder_thread and self.recorder_thread.isRunning():
            self.recorder_thread.stop_recording()
            self.recorder_thread.wait()
            self.recorder_thread = None
            
            print(" Recording stopped")

    def on_recording_finished(self, audio_data):
        if len(audio_data) > 0:
            print(f" Recording saved: {len(audio_data)} samples")
            self.save_and_send_audio(audio_data)
        else:
            print("❌ No audio data recorded")
            self.status_label.setText("No audio recorded")

    def save_and_send_audio(self, audio_data):
        try:
            sf.write(self.temp_filename, audio_data, self.sample_rate)
            self.send_audio()
        except Exception as e:
            print(f"❌ Error saving audio: {e}")
            self.status_label.setText(f"Error saving audio: {str(e)}")

    def send_audio(self):
        try:
            data, sr = sf.read(self.temp_filename)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"voice_{timestamp}.wav"
            save_path = os.path.join(self.audio_folder, filename)
            sf.write(save_path, data, sr, format='WAV', subtype='PCM_16')
            
            with open(save_path, 'rb') as f:
                file_data = f.read()
            
            print(f"📤 Sending audio: {filename} ({len(file_data)} bytes)")
            
            # Build JSON payload (matching student's format)
            audio_dict = {
                'username': self.username,
                'filename': filename,
                'file_data': file_data.hex()  # Use hex encoding for binary
            }
            payload = json.dumps(audio_dict).encode('utf-8')
            
            msg_type = b'AUDIO_MESSAGE'
            self.audio_sock.sendall(len(msg_type).to_bytes(4, 'big'))
            self.audio_sock.sendall(msg_type)
            self.audio_sock.sendall(len(payload).to_bytes(4, 'big'))
            self.audio_sock.sendall(payload)

            self.display_received_audio(save_path, "You")
            self.status_label.setText(" Audio sent successfully!")
            print(" Audio sent successfully")
            
        except Exception as e:
            print(f"❌ Error sending audio: {e}")
            self.status_label.setText(f"Error sending audio: {str(e)}")

    # ---------- Display methods ----------
    def display_received_text(self, msg, username):
        widget = MessageWidget(msg, username, self.profile_cache_manager)
        self.messages_layout.insertWidget(self.messages_layout.count() - 1, widget)
        self.scroll_to_bottom()
        if username != self.username and username != "System":
            try:
                # Pass username to show profile image
                notification.show_notification(
                    title=f"Message from {username}",
                    description=msg[:50] + ("..." if len(msg) > 50 else ""),
                    notification_type="news",
                    username=username  # This will load the sender's profile image
                )
            except Exception as e:
                print(f"Notification error: {e}")
        # Emit signal for parent (to show red dot)
        self.new_text_received.emit(msg, username)

    def display_received_audio(self, path, username):
        try:
            if not os.path.exists(path):
                print(f"Audio file not found: {path}")
                return
            
            widget = AudioMessageWidget(path, username, main_window=self, cache=self.profile_cache_manager)
            widget.play_requested.connect(self.handle_audio_play_request)
            self.messages_layout.insertWidget(self.messages_layout.count() - 1, widget)
            self.scroll_to_bottom()
            
            if username != self.username and username != "You":
                try:
                    # Pass username to show profile image
                    notification.show_notification(
                        title=f"Voice message from {username}",
                        description="🎤 New voice message received!",
                        notification_type="news",
                        username=username  # This will load the sender's profile image
                    )
                except Exception as e:
                    print(f"Notification error: {e}")
            # Emit signal for parent (to show red dot)
            self.new_audio_received.emit(path, username)
        except Exception as e:
            print(f"Error displaying audio: {e}")

    def handle_audio_play_request(self, audio_widget):
        if self.current_playing_audio and self.current_playing_audio != audio_widget:
            self.current_playing_audio.stop_playback()
        self.current_playing_audio = audio_widget

    def scroll_to_bottom(self):
        scrollbar = self.scroll.verticalScrollBar()
        QTimer.singleShot(100, lambda: scrollbar.setValue(scrollbar.maximum()))

    # ---------- Audio cleanup ----------
    def _cleanup_audio_files(self):
        """Delete all audio files in the audio folder on app close"""
        try:
            if hasattr(self, 'audio_folder') and os.path.exists(self.audio_folder):
                print(f"🧹 Cleaning up audio files in: {self.audio_folder}")
                files_deleted = 0
                for filename in os.listdir(self.audio_folder):
                    file_path = os.path.join(self.audio_folder, filename)
                    if os.path.isfile(file_path) and filename.endswith('.wav'):
                        try:
                            os.remove(file_path)
                            files_deleted += 1
                        except Exception as e:
                            print(f"⚠️ Could not delete {file_path}: {e}")
                if files_deleted > 0:
                    print(f"✅ Deleted {files_deleted} audio files")
        except Exception as e:
            print(f"⚠️ Error cleaning up audio folder: {e}")

    # ---------- Close event ----------
    def closeEvent(self, event):
        """Clean up resources when closing"""
        print("🛑 Closing teacher chat widget...")
        
        # Clean up audio files
        self._cleanup_audio_files()
        
        # Clear memory cache
        if hasattr(self, 'profile_cache_manager') and self.profile_cache_manager:
            self.profile_cache_manager.clear_memory_cache()
        
        if hasattr(self, 'recorder_thread') and self.recorder_thread:
            self.recorder_thread.stop_recording()
            self.recorder_thread.wait()
        if hasattr(self, 'receiver_thread') and self.receiver_thread:
            self.receiver_thread.stop()
            self.receiver_thread.wait()
        if hasattr(self, 'connection_thread') and self.connection_thread:
            if self.connection_thread.isRunning():
                self.connection_thread.quit()
                self.connection_thread.wait()
        if self.audio_sock:
            try:
                self.audio_sock.close()
            except:
                pass
        event.accept()


# ========== STANDALONE TESTING ==========
if __name__ == "__main__":
    import sys
    from PySide6.QtWidgets import QApplication, QMainWindow
    
    class TestWindow(QMainWindow):
        def __init__(self):
            super().__init__()
            self.setWindowTitle("Chat Test")
            self.setGeometry(100, 100, 800, 600)
            self.setCentralWidget(TeacherChatClient(self))
    
    app = QApplication(sys.argv)
    window = TestWindow()
    window.show()
    sys.exit(app.exec())