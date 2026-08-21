from PySide6.QtWidgets import QPushButton
from PySide6.QtCore import Qt, Signal,QSize
from PySide6.QtGui import QPainter, QBrush, QColor, QIcon, QPixmap
from PySide6.QtSvg import QSvgRenderer

class AudioRecorderButton(QPushButton):
    """Custom audio recorder button with SVG icon"""

    recording_started = Signal()
    recording_stopped = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self._setup_style()
        
    def _setup_ui(self):
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(60, 60)
        self.toggled.connect(self._on_toggle)
        
        self.svg_data = """<svg xmlns="https://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" class="size-6">
  <path d="M8.25 4.5a3.75 3.75 0 1 1 7.5 0v8.25a3.75 3.75 0 1 1-7.5 0V4.5Z" />
  <path d="M6 10.5a.75.75 0 0 1 .75.75v1.5a5.25 5.25 0 1 0 10.5 0v-1.5a.75.75 0 0 1 1.5 0v1.5a6.751 6.751 0 0 1-6 6.709v2.291h3a.75.75 0 0 1 0 1.5h-7.5a.75.75 0 0 1 0-1.5h3v-2.291a6.751 6.751 0 0 1-6-6.709v-1.5A.75.75 0 0 1 6 10.5Z" />
</svg>""".encode('utf-8')
        
    def _setup_style(self):
        self._update_appearance()
        
    def _update_appearance(self):
        if self.isChecked():
            self.setStyleSheet("""
                QPushButton {
                    background-color: #ff4444;
                    border: 2px solid #cc0000;
                    border-radius: 30px;
                    color: white;
                }
            """)
            self.setIcon(QIcon())
        else:
            self.setStyleSheet("""
                QPushButton {
                    background-color: #f0f0f0;
                    border: 2px solid #d0d0d0;
                    border-radius: 30px;
                }
                QPushButton:hover {
                    background-color: #e0e0e0;
                }
            """)
            renderer = QSvgRenderer(self.svg_data)
            pixmap = QPixmap(24, 24)
            pixmap.fill(Qt.transparent)
            painter = QPainter(pixmap)
            renderer.render(painter)
            painter.end()
            self.setIcon(QIcon(pixmap))
            self.setIconSize(QSize(24, 24))

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.isChecked():
            painter = QPainter(self)
            painter.setRenderHint(QPainter.Antialiasing)
            square_size = 20
            square_x = (self.width() - square_size) / 2
            square_y = (self.height() - square_size) / 2
            painter.setPen(Qt.NoPen)
            painter.setBrush(QBrush(QColor(255, 255, 255, 220)))
            painter.drawRect(square_x, square_y, square_size, square_size)

    def _on_toggle(self, active):
        self._update_appearance()
        if active:
            self.recording_started.emit()
        else:
            self.recording_stopped.emit()