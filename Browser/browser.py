import sys
from pathlib import Path

from PySide6.QtCore import (
    Qt, QUrl, QThread, Signal, QObject, QTimer,
    QStandardPaths, Slot, qInstallMessageHandler
)
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QToolBar, QLineEdit,
    QStatusBar, QProgressBar, QPushButton, QHBoxLayout, QWidget, QStyleFactory, QGraphicsDropShadowEffect, QFrame
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import (
    QWebEnginePage, QWebEngineSettings, QWebEngineProfile
)
from PySide6.QtGui import QPainter, QColor, QBrush, QIcon, QPixmap, QPalette, QPainterPath
from PySide6.QtSvg import QSvgRenderer

# ---------- Suppress noisy WebEngine console messages ----------
def suppress_qt_messages(msg_type, context, message):
    if "js:" in message or "QtWebEngine" in message or "TypeError: Can't call meta function" in message:
        return
    print(message, file=sys.stderr)


# ---------- Custom URL Bar with integrated progress and forced rounded corners ----------
class UrlBarWithProgress(QLineEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.progress_value = 0
        self.setPlaceholderText("Enter URL and press Enter")
        
        # Force the widget to use custom styling with !important
        self.setStyleSheet("""
            QLineEdit#urlBar {
                background: rgba(255, 255, 255, 0.10);
                border: 1px solid rgba(245, 166, 35, 0.22);
                border-radius: 20px !important;
                padding: 8px 12px;
                font-size: 14px;
                color: #ffffff;
                selection-background-color: rgba(245, 166, 35, 0.35);
                min-height: 20px;
            }
            QLineEdit#urlBar:focus {
                background: rgba(255, 255, 255, 0.16);
                border: 1px solid rgba(245, 166, 35, 0.35);
                border-radius: 20px !important;
            }
            QLineEdit#urlBar:hover {
                background: rgba(255, 255, 255, 0.14);
                border: 1px solid rgba(245, 166, 35, 0.28);
            }
        """)
        self.setObjectName("urlBar")
        
        # Add a subtle shadow to create an outline effect
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(10)
        shadow.setColor(QColor(255, 255, 255, 20))
        shadow.setOffset(0, 0)
        self.setGraphicsEffect(shadow)
        
        # Make background transparent
        palette = self.palette()
        palette.setColor(QPalette.Base, Qt.transparent)
        palette.setColor(QPalette.Text, Qt.white)
        palette.setColor(QPalette.PlaceholderText, QColor(255, 255, 255, 128))
        self.setPalette(palette)

    def setProgress(self, value):
        self.progress_value = value
        self.update()

    def paintEvent(self, event):
        # Draw the rounded background manually to ensure corners are smooth
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw the background with rounded corners
        path = QPainterPath()
        path.addRoundedRect(self.rect(), 20, 20)
        
        # Fill with semi-transparent background
        painter.fillPath(path, QColor(255, 255, 255, 20))
        
        # Call the base class paint to draw text
        painter.end()
        super().paintEvent(event)
        
        # Draw progress bar overlay
        if 0 < self.progress_value < 100:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.Antialiasing)
            rect = self.rect()
            width = int((self.progress_value / 100) * rect.width())
            painter.setBrush(QBrush(QColor(245, 166, 35, 110)))
            painter.setPen(Qt.NoPen)
            
            # Clip to rounded rect for smooth progress
            path = QPainterPath()
            path.addRoundedRect(0, 0, width, rect.height(), 20, 20)
            painter.drawPath(path)


# ---------- Circular button with optional SVG icon ----------
class CircularButton(QPushButton):
    def __init__(self, text="", svg_data=None, parent=None):
        super().__init__(text, parent)
        self.setFixedSize(36, 36)
        self.setCursor(Qt.PointingHandCursor)
        
        if svg_data:
            self._set_svg_icon(svg_data)
        self._update_style(True)

    def _set_svg_icon(self, svg_data):
        renderer = QSvgRenderer(svg_data.encode('utf-8'))
        if renderer.isValid():
            pixmap = QPixmap(20, 20)
            pixmap.fill(Qt.transparent)
            painter = QPainter(pixmap)
            renderer.render(painter)
            painter.end()
            self.setIcon(QIcon(pixmap))
            self.setIconSize(pixmap.size())
            self.setText("")

    def _update_style(self, enabled):
        if enabled:
            self.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 255, 255, 0.10);
                    border: 1px solid rgba(245, 166, 35, 0.22) !important;
                    border-radius: 18px !important;
                    color: #ffffff;
                    font-size: 14px;
                    font-weight: bold;
                    padding: 0px;
                    margin: 0px;
                    min-width: 36px;
                    min-height: 36px;
                }
                QPushButton:hover {
                    background-color: rgba(245, 166, 35, 0.15);
                }
                QPushButton:pressed {
                    background-color: rgba(245, 166, 35, 0.22);
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background-color: rgba(255, 255, 255, 0.04);
                    border: 1px solid rgba(245, 166, 35, 0.12) !important;
                    border-radius: 18px !important;
                    color: rgba(255, 255, 255, 0.4);
                    padding: 0px;
                    margin: 0px;
                    min-width: 36px;
                    min-height: 36px;
                }
                QPushButton:hover {
                    background-color: rgba(255, 255, 255, 0.08);
                }
            """)

    def setEnabled(self, enabled):
        super().setEnabled(enabled)
        self._update_style(enabled)


# ---------- Navigation widget (toolbar contents) ----------
class NavigationWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
        
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")
        self.setAutoFillBackground(False)
        
        layout = QHBoxLayout()
        layout.setSpacing(6)
        layout.setContentsMargins(6, 6, 6, 6)

        self.back_btn = CircularButton("←")
        self.back_btn.clicked.connect(lambda: self.main_window.go_back())
        self.back_btn.setToolTip("Back (Alt+Left)")
        layout.addWidget(self.back_btn)

        self.forward_btn = CircularButton("→")
        self.forward_btn.clicked.connect(lambda: self.main_window.go_forward())
        self.forward_btn.setToolTip("Forward (Alt+Right)")
        layout.addWidget(self.forward_btn)

        self.reload_btn = CircularButton("⟳")
        self.reload_btn.clicked.connect(lambda: self.main_window.web_view.reload())
        self.reload_btn.setToolTip("Reload (F5)")
        layout.addWidget(self.reload_btn)

        self.stop_btn = CircularButton("✕")
        self.stop_btn.clicked.connect(lambda: self.main_window.web_view.stop())
        self.stop_btn.setToolTip("Stop (Esc)")
        layout.addWidget(self.stop_btn)

        self.url_bar = UrlBarWithProgress()
        self.url_bar.returnPressed.connect(self.main_window.navigate_to_url)
        layout.addWidget(self.url_bar, stretch=1)

        home_svg = '''<?xml version="1.0" encoding="utf-8"?>
        <svg width="800px" height="800px" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M1 6V15H6V11C6 9.89543 6.89543 9 8 9C9.10457 9 10 9.89543 10 11V15H15V6L8 0L1 6Z" fill="#ffffff"/>
        </svg>'''
        self.home_btn = CircularButton(svg_data=home_svg)
        self.home_btn.clicked.connect(self.main_window.go_home)
        self.home_btn.setToolTip("Home (Ctrl+H)")
        layout.addWidget(self.home_btn)

        self.setLayout(layout)
        self.update_nav_buttons()

    def update_nav_buttons(self):
        if self.main_window and self.main_window.web_view:
            self.back_btn.setEnabled(self.main_window.web_view.history().canGoBack())
            self.forward_btn.setEnabled(self.main_window.web_view.history().canGoForward())

    def set_progress(self, value):
        self.url_bar.setProgress(value)


# ---------- Custom page to handle navigation ----------
class CustomWebEnginePage(QWebEnginePage):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent

    def javaScriptConsoleMessage(self, level, message, line_number, source_id):
        pass

    def acceptNavigationRequest(self, url, navigation_type, is_main_frame):
        if url.isValid() and self.main_window:
            if is_main_frame and self.main_window:
                self.main_window.clear_navigation_data()
            url_str = url.toString()
            if not url_str.startswith("data:"):
                self.main_window.nav_widget.url_bar.setText(url_str)
            else:
                self.main_window.nav_widget.url_bar.clear()
            return True
        return False

    def createWindow(self, window_type):
        return self


# ---------- Download worker (threaded) ----------
class DownloadWorker(QObject):
    progress = Signal(int)
    finished = Signal(bool)

    def __init__(self, url, dest_path):
        super().__init__()
        self.url = url
        self.dest = dest_path

    @Slot()
    def run(self):
        try:
            for i in range(101):
                QThread.msleep(20)
                self.progress.emit(i)
            self.finished.emit(True)
        except Exception:
            self.finished.emit(False)


# ---------- Main Browser Window ----------
class BrowserWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setWindowFlags(Qt.Widget)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:1, stop:0 #0a2e5c, stop:1 #0a4a7a);")
        
        self.download_thread = None
        self.download_worker = None

        self.web_view = QWebEngineView()
        self.web_view.setStyleSheet("background: transparent;")
        self.web_page = CustomWebEnginePage(self)
        self.web_view.setPage(self.web_page)
        self.setCentralWidget(self.web_view)

        profile = QWebEngineProfile.defaultProfile()
        self.profile = profile
        settings = self.web_view.settings()
        settings.setAttribute(QWebEngineSettings.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.PluginsEnabled, False)
        settings.setAttribute(QWebEngineSettings.FullScreenSupportEnabled, False)
        settings.setAttribute(QWebEngineSettings.WebGLEnabled, False)
        settings.setAttribute(QWebEngineSettings.LocalStorageEnabled, True)
        settings.setAttribute(QWebEngineSettings.AutoLoadImages, True)
        settings.setAttribute(QWebEngineSettings.ErrorPageEnabled, True)
        settings.setAttribute(QWebEngineSettings.JavascriptCanOpenWindows, True)

        cache_dir = Path(QStandardPaths.writableLocation(QStandardPaths.CacheLocation)) / "browser_cache"
        cache_dir.mkdir(parents=True, exist_ok=True)
        profile.setCachePath(str(cache_dir))
        profile.setPersistentStoragePath(str(cache_dir))
        profile.setHttpCacheType(QWebEngineProfile.DiskHttpCache)
        profile.setHttpCacheMaximumSize(50 * 1024 * 1024)

        self.toolbar = QToolBar()
        self.toolbar.setMovable(False)
        self.toolbar.setStyleSheet("""
            QToolBar {
                background: rgba(10, 46, 92, 0.85);
                border: none;
                padding: 4px;
                spacing: 0px;
            }
        """)
        self.nav_widget = NavigationWidget(self)
        self.toolbar.addWidget(self.nav_widget)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, self.toolbar)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.setStyleSheet("""
            QStatusBar {
                background: rgba(10, 46, 92, 0.75);
                color: rgba(245, 166, 35, 0.9);
                font-size: 12px;
                padding: 4px 8px;
            }
        """)

        self.web_view.urlChanged.connect(self.update_url_bar)
        self.web_view.loadProgress.connect(self.update_progress)
        self.web_view.loadFinished.connect(self.on_load_finished)
        self.web_view.titleChanged.connect(self.update_window_title)
        self.web_view.urlChanged.connect(lambda: self.nav_widget.update_nav_buttons())

        self.go_home()
        self.destroyed.connect(self.cleanup)

    # ---------- Navigation methods ----------
    def navigate_to_url(self):
        text = self.nav_widget.url_bar.text().strip()
        if not text:
            return
        if not text.startswith(("http://", "https://")):
            text = "https://" + text
        self.clear_navigation_data()
        self.web_view.setUrl(QUrl(text))

    def go_back(self):
        if self.web_view.history().canGoBack():
            self.clear_navigation_data()
            self.web_view.back()
            self.status_bar.clearMessage()
        else:
            self.status_bar.showMessage("No page to go back to", 2000)

    def go_forward(self):
        if self.web_view.history().canGoForward():
            self.clear_navigation_data()
            self.web_view.forward()
            self.status_bar.clearMessage()
        else:
            self.status_bar.showMessage("No page to go forward to", 2000)

    def clear_navigation_data(self):
        if not hasattr(self, 'profile') or self.profile is None:
            return
        try:
            self.profile.clearHttpCache()
            self.profile.clearAllVisitedLinks()
            cookie_store = self.profile.cookieStore()
            if cookie_store is not None and hasattr(cookie_store, 'deleteAllCookies'):
                cookie_store.deleteAllCookies()
        except Exception:
            pass

    def go_home(self):
        blank_html = """
        <!DOCTYPE html>
        <html>
        <head><meta charset="UTF-8"><title>Teacher Navigation Browser</title>
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
                margin: 0;
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                background: radial-gradient(circle at top left, rgba(245, 166, 35, 0.16), transparent 24%),
                            radial-gradient(circle at bottom right, rgba(120, 80, 255, 0.16), transparent 20%),
                            linear-gradient(135deg, #0a2e5c 0%, #0a2e5c 35%, #0a4a7a 100%);
                color: #f5f7ff;
                overflow: hidden;
            }
            body::before {
                content: "";
                position: absolute;
                inset: 0;
                background: radial-gradient(circle at center, rgba(255, 255, 255, 0.08), transparent 35%);
                pointer-events: none;
            }
            .container {
                position: relative;
                z-index: 1;
                width: min(580px, calc(100vw - 40px));
                text-align: center;
                padding: 48px 36px;
                border-radius: 24px;
                background: rgba(255, 255, 255, 0.07);
                border: 1px solid rgba(245, 166, 35, 0.18);
                box-shadow: 0 30px 80px rgba(0, 0, 0, 0.24);
                backdrop-filter: blur(18px);
            }
            .icon {
                font-size: 52px;
                margin-bottom: 14px;
            }
            h1 {
                margin: 0;
                font-size: clamp(2rem, 4vw, 3.4rem);
                letter-spacing: 0.02em;
                background: linear-gradient(135deg, #f5a623, #e8910e);
                -webkit-background-clip: text;
                color: transparent;
                text-shadow: 0 0 18px rgba(245, 166, 35, 0.28);
            }
            p {
                margin: 20px auto 0;
                max-width: 460px;
                color: rgba(245, 247, 255, 0.85);
                font-size: 1rem;
                line-height: 1.8;
            }
            .tip {
                margin-top: 28px;
                padding: 18px 22px;
                border-radius: 16px;
                background: rgba(10, 46, 92, 0.85);
                border: 1px solid rgba(245, 166, 35, 0.16);
                color: rgba(255, 255, 255, 0.85);
                font-size: 0.95rem;
                line-height: 1.7;
            }
            .tip strong {
                color: #f5a623;
            }
        </style>
        </head>
        <body>
            <div class="container">
                <div class="icon">🌐</div>
                <h1>Teacher Navigation Browser</h1>
                <p>This browser supports teachers in navigating the internet while instructing students and sharing lesson content clearly during the class.</p>
                <div class="tip"><strong>Tip:</strong> Use ← → or Alt+Left/Alt+Right to navigate through your browsing history.</div>
            </div>
        </body>
        </html>
        """
        self.web_view.setHtml(blank_html, QUrl("about:blank"))
        self.nav_widget.url_bar.clear()
        self.setWindowTitle("Teacher Navigation Browser")
        self.status_bar.clearMessage()
        self.nav_widget.update_nav_buttons()

    def update_url_bar(self, url):
        url_str = url.toString()
        if url_str.startswith("data:") or url_str == "about:blank":
            self.nav_widget.url_bar.clear()
        else:
            self.nav_widget.url_bar.setText(url_str)

    def update_progress(self, progress):
        self.nav_widget.set_progress(progress)

    def on_load_finished(self, ok):
        if not ok:
            self.status_bar.showMessage("Failed to load page", 3000)
        else:
            self.status_bar.clearMessage()
        QTimer.singleShot(1000, lambda: self.nav_widget.set_progress(0))

    def update_window_title(self, title):
        if title and title != "Super Browser":
            self.setWindowTitle(f"{title} - Super Stable Browser")
        else:
            self.setWindowTitle("Super Stable Browser")

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Backspace and event.modifiers() & Qt.AltModifier:
            self.go_back()
        elif event.key() == Qt.Key_Forward and event.modifiers() & Qt.AltModifier:
            self.go_forward()
        else:
            super().keyPressEvent(event)

    # ---------- Download (threaded) ----------
    def start_download(self, url, dest):
        if self.download_thread and self.download_thread.isRunning():
            self.download_thread.quit()
            self.download_thread.wait(1000)

        self.download_thread = QThread()
        self.download_worker = DownloadWorker(url, dest)
        self.download_worker.moveToThread(self.download_thread)

        self.download_thread.started.connect(self.download_worker.run)
        self.download_worker.progress.connect(self.on_download_progress)
        self.download_worker.finished.connect(self.on_download_finished)
        self.download_worker.finished.connect(self.download_thread.quit)
        self.download_worker.finished.connect(self.download_worker.deleteLater)
        self.download_thread.finished.connect(self.download_thread.deleteLater)

        self.status_bar.showMessage("Download started...")
        self.download_thread.start()

    @Slot(int)
    def on_download_progress(self, value):
        self.nav_widget.set_progress(value)

    @Slot(bool)
    def on_download_finished(self, success):
        if success:
            self.status_bar.showMessage("Download completed", 3000)
        else:
            self.status_bar.showMessage("Download failed", 3000)
        QTimer.singleShot(1000, lambda: self.nav_widget.set_progress(0))
        self.download_thread = None
        self.download_worker = None

    def closeEvent(self, event):
        if self.web_view:
            self.web_view.stop()
            self.web_view.deleteLater()
            self.web_view = None

        if self.download_thread and self.download_thread.isRunning():
            self.download_thread.quit()
            self.download_thread.wait(1000)
            self.download_thread = None
            self.download_worker = None

        self.status_bar.clearMessage()
        event.accept()

    def cleanup(self):
        self.nav_widget = None
        self.web_page = None


# ---------- Main entry point ----------
def create_browser_app():
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setApplicationName("SuperBrowser")
    app.setOrganizationName("MyOrg")
    app.setStyle(QStyleFactory.create("Fusion"))
    return app


def main():
    qInstallMessageHandler(suppress_qt_messages)
    app = create_browser_app()
    window = BrowserWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()