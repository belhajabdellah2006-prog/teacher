import sys
from PySide6.QtCore import Qt, QPointF
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QGridLayout,
    QHBoxLayout, QLabel, QFileDialog, QLineEdit, QPushButton,
    QGraphicsDropShadowEffect
)
from PySide6.QtPdf import QPdfDocument
from PySide6.QtPdfWidgets import QPdfView


class PDFViewer(QMainWindow):
    def __init__(self, file_path):
        super().__init__()
        self.file_path = file_path
        self.setWindowTitle("PDF Viewer")
        self.resize(800, 600)

        # Central widget with grid layout (no margins)
        central = QWidget()
        self.setCentralWidget(central)
        grid = QGridLayout(central)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(0)

        # ----- PDF View (full area) -----
        self.pdf_view = QPdfView()
        self.pdf_view.setPageMode(QPdfView.PageMode.MultiPage)
        self.pdf_view.setZoomMode(QPdfView.ZoomMode.FitToWidth)

        # White background for PDF pages
        palette = self.pdf_view.palette()
        palette.setColor(QPalette.Window, Qt.white)
        self.pdf_view.setPalette(palette)
        self.pdf_view.setBackgroundRole(QPalette.Window)

        # Load document
        self.pdf_document = QPdfDocument()
        self.pdf_document.load(file_path)
        if self.pdf_document.pageCount() == 0:
            self.close()
            return

        self.pdf_view.setDocument(self.pdf_document)

        # ----- Page Navigator -----
        self.navigator = self.pdf_view.pageNavigator()
        self.navigator.currentPageChanged.connect(self.update_page_info)

        # Add PDF to grid
        grid.addWidget(self.pdf_view, 0, 0, 1, 1)

        # ----- Floating Controls (overlay) -----
        self.panel = QWidget()
        # Smooth top corners, normal (sharp) bottom corners
        self.panel.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #1e3c72, stop:1 #2a5298);
                border-top-left-radius: 24px;
                border-top-right-radius: 24px;
                border-bottom-left-radius: 0px;
                border-bottom-right-radius: 0px;
                padding: 8px 15px;
            }
        """)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(25)
        shadow.setColor(QColor(30, 60, 114, 180))
        shadow.setOffset(0, -4)
        self.panel.setGraphicsEffect(shadow)

        panel_layout = QHBoxLayout(self.panel)
        panel_layout.setSpacing(10)
        panel_layout.setContentsMargins(10, 5, 10, 5)

        # Page label — smooth pill shape
        self.page_label = QLabel("Page: 0/0")
        self.page_label.setAlignment(Qt.AlignCenter)
        self.page_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 14px;
                font-weight: bold;
                background: rgba(0, 0, 0, 40);
                padding: 8px 20px;
                border-radius: 15px;
                min-width: 80px;
            }
        """)

        # Go to page input — perfectly smooth capsule
        self.page_input = QLineEdit()
        self.page_input.setPlaceholderText("Page #")
        self.page_input.setFixedWidth(70)
        self.page_input.setFixedHeight(34)
        self.page_input.setAlignment(Qt.AlignCenter)
        self.page_input.setStyleSheet("""
            QLineEdit {
                background: rgba(255, 255, 255, 0.2);
                color: white;
                border: 1px solid rgba(255, 255, 255, 0.4);
                border-radius: 17px;
                padding: 5px 10px;
                font-size: 13px;
                font-weight: bold;
            }
            QLineEdit:focus {
                background: rgba(255, 255, 255, 0.35);
                border: 2px solid #87ceeb;
            }
        """)
        self.page_input.returnPressed.connect(self.go_to_page)

        # Go button — perfectly smooth capsule matching input
        self.go_button = QPushButton("Go")
        self.go_button.setFixedSize(50, 34)
        self.go_button.setCursor(Qt.PointingHandCursor)
        self.go_button.setStyleSheet("""
            QPushButton {
                border-radius: 17px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #00c6ff, stop:1 #0072ff);
                color: white;
                font-size: 12px;
                font-weight: bold;
                border: none;
                padding: 5px 10px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #33d1ff, stop:1 #3399ff);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #0099cc, stop:1 #0055cc);
            }
        """)
        self.go_button.clicked.connect(self.go_to_page)

        # Assemble panel
        panel_layout.addWidget(self.page_label)
        panel_layout.addWidget(self.page_input)
        panel_layout.addWidget(self.go_button)

        # Add panel directly to the same grid cell, aligned bottom-center
        grid.addWidget(self.panel, 0, 0, 1, 1, Qt.AlignBottom | Qt.AlignHCenter)

        # Force initial update
        self.update_page_info()

    def update_page_info(self):
        """Update the page label with current page / total pages."""
        total = self.pdf_document.pageCount()
        if total > 0:
            current = self.navigator.currentPage() + 1
            self.page_label.setText(f"Page: {current}/{total}")

    def go_to_page(self):
        """Navigate to the page number entered in the input field."""
        total_pages = self.pdf_document.pageCount()
        if total_pages == 0:
            return
        
        try:
            page_num = int(self.page_input.text().strip())
            
            if 1 <= page_num <= total_pages:
                self.pdf_view.pageNavigator().jump(page_num - 1, QPointF(0, 0))
                self.page_input.clear()
                self.page_input.setStyleSheet("""
                    QLineEdit {
                        background: rgba(255, 255, 255, 0.2);
                        color: white;
                        border: 1px solid rgba(255, 255, 255, 0.4);
                        border-radius: 17px;
                        padding: 5px 10px;
                        font-size: 13px;
                        font-weight: bold;
                    }
                    QLineEdit:focus {
                        background: rgba(255, 255, 255, 0.35);
                        border: 2px solid #87ceeb;
                    }
                """)
            else:
                self.page_input.setStyleSheet("""
                    QLineEdit {
                        background: rgba(255, 0, 0, 0.2);
                        color: white;
                        border: 2px solid #ff4444;
                        border-radius: 17px;
                        padding: 5px 10px;
                        font-size: 13px;
                        font-weight: bold;
                    }
                """)
                self.page_input.selectAll()
                
        except ValueError:
            self.page_input.setStyleSheet("""
                QLineEdit {
                    background: rgba(255, 0, 0, 0.2);
                    color: white;
                    border: 2px solid #ff4444;
                    border-radius: 17px;
                    padding: 5px 10px;
                    font-size: 13px;
                    font-weight: bold;
                }
            """)
            self.page_input.selectAll()

    def showEvent(self, event):
        """Ensure page info is updated when the window becomes visible."""
        super().showEvent(event)
        self.update_page_info()


if __name__ == "__main__":
    app = QApplication(sys.argv)

    file_path, _ = QFileDialog.getOpenFileName(
        None,
        "Select PDF File",
        "",
        "PDF Files (*.pdf);;All Files (*)"
    )

    if file_path:
        viewer = PDFViewer(file_path)
        viewer.show()
        sys.exit(app.exec())
    else:
        print("No file selected.")
        sys.exit(0)