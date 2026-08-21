#!/usr/bin/env python3
"""
Teacher Application – Integrated with Dashboard UI
All modules: Whiteboard, Quiz, Poll, AI Dashboard, Feedback, StudentManager, Account, QuizViewer
With transparent backgrounds to show gradient from ui.py
"""

import sys
import os
import traceback
import contextlib
import io
import importlib.util
import asyncio
import subprocess
import requests
import json
import socket
import ssl
import gc
import weakref
import signal
from concurrent.futures import TimeoutError
from typing import Optional, Dict, Any, List
from datetime import datetime

# ============================================================
# 🔍 إعداد التشخيص المتقدم (Advanced Diagnostics)
# ============================================================
DEBUG_LOG_FILE = os.path.join(os.path.dirname(__file__), "debug_import.log")
IMPORT_LOG_FILE = os.path.join(os.path.dirname(__file__), "import_details.log")

def debug_log(message, also_print=True, log_file=DEBUG_LOG_FILE):
    """اكتب رسالة في ملف السجل وفي الطرفية."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    line = f"[{timestamp}] {message}\n"
    if also_print:
        print(line.strip())
    try:
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(line)
    except Exception:
        pass

def debug_log_import(module_name, success=True, error=None, details=None):
    """سجل تفاصيل استيراد وحدة معينة."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    status = "✅ نجح" if success else "❌ فشل"
    line = f"[{timestamp}] 📦 استيراد: {module_name} → {status}\n"
    if error:
        line += f"   ❌ الخطأ: {error}\n"
        line += f"   📋 التفاصيل:\n{traceback.format_exc()}\n"
    if details:
        line += f"   📝 معلومات إضافية: {details}\n"
    line += "-" * 60 + "\n"
    print(line.strip())
    try:
        with open(IMPORT_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line)
    except Exception:
        pass

def debug_sys_path(label="sys.path"):
    """اطبع sys.path وأضفه إلى السجل."""
    debug_log("=" * 60)
    debug_log(f"🔍 {label} ({len(sys.path)} entries):")
    for i, p in enumerate(sys.path):
        debug_log(f"  {i}: {p}")
    debug_log("=" * 60)

def debug_file_exists(filepath, label=""):
    """تحقق من وجود ملف وأضف النتيجة إلى السجل."""
    exists = os.path.exists(filepath)
    is_dir = os.path.isdir(filepath) if exists else False
    icon = '📁' if is_dir else '📄'
    status = '✅ موجود' if exists else '❌ غير موجود'
    debug_log(f"  {icon} {filepath} → {status} {label}")
    return exists

def debug_list_dir(directory, label=""):
    """اسرد محتويات مجلد وأضفها إلى السجل."""
    if not os.path.isdir(directory):
        debug_log(f"  ❌ المجلد غير موجود: {directory} {label}")
        return
    debug_log(f"  📁 محتويات {directory} {label}:")
    try:
        items = os.listdir(directory)
        for item in items:
            full = os.path.join(directory, item)
            if os.path.isdir(full):
                debug_log(f"    📁 {item}/")
            else:
                debug_log(f"    📄 {item}")
    except Exception as e:
        debug_log(f"    ❌ خطأ في قراءة المجلد: {e}")

# بدء التشخيص
debug_log("\n\n" + "=" * 80)
debug_log("🚀 بدء تشغيل التطبيق مع التشخيص المتقدم")
debug_log("=" * 80)
debug_sys_path("sys.path عند بدء التشغيل")

# ============================================================
# ✅ استيراد وحدات account مع تشخيص كامل لكل وحدة
# ============================================================

debug_log("\n" + "=" * 60)
debug_log("🔍 مرحلة 1: التحقق من مجلد account")
debug_log("=" * 60)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
debug_log(f"  BASE_DIR = {BASE_DIR}")

account_dir = os.path.join(BASE_DIR, "account")
debug_file_exists(account_dir, "(مجلد account)")
if os.path.exists(account_dir):
    debug_list_dir(account_dir, "(محتويات account)")

# أضف account إلى sys.path
if account_dir not in sys.path:
    sys.path.insert(0, account_dir)
    debug_log(f"✅ أضفنا {account_dir} إلى sys.path")

debug_sys_path("sys.path بعد إضافة account")

# ============================================================
# 🔍 استيراد وحدات account (واحدة تلو الأخرى مع تشخيص)
# ============================================================

debug_log("\n" + "=" * 60)
debug_log("🔍 مرحلة 2: استيراد وحدات account")
debug_log("=" * 60)

ACCOUNT_AVAILABLE = False
AccountTokenManager = None
ApiWorker = None
LoginWindow = None
MultiStepFormWindow = None
ModernAccountPage = None
account_config = None
sound_manager = None

# 1. account.client2 (TokenManager)
debug_log("\n📦 محاولة استيراد account.client2...")
try:
    debug_log("  استيراد TokenManager من account.client2")
    from account.client2 import TokenManager as AccountTokenManager
    debug_log("  ✅ TokenManager مستورد بنجاح")
    debug_log_import("account.client2", success=True)
except Exception as e:
    error_msg = str(e)
    debug_log(f"  ❌ فشل استيراد TokenManager: {error_msg}")
    debug_log_import("account.client2", success=False, error=error_msg)
    AccountTokenManager = None

# 2. account.ApiWorker
debug_log("\n📦 محاولة استيراد account.ApiWorker...")
try:
    debug_log("  استيراد ApiWorker من account.ApiWorker")
    from account.ApiWorker import ApiWorker
    debug_log("  ✅ ApiWorker مستورد بنجاح")
    debug_log_import("account.ApiWorker", success=True)
except Exception as e:
    error_msg = str(e)
    debug_log(f"  ❌ فشل استيراد ApiWorker: {error_msg}")
    debug_log_import("account.ApiWorker", success=False, error=error_msg)
    ApiWorker = None

# 3. account.LoginWindow
debug_log("\n📦 محاولة استيراد account.LoginWindow...")
try:
    debug_log("  استيراد LoginWindow من account.LoginWindow")
    from account.LoginWindow import LoginWindow
    debug_log("  ✅ LoginWindow مستورد بنجاح")
    debug_log_import("account.LoginWindow", success=True)
except Exception as e:
    error_msg = str(e)
    debug_log(f"  ❌ فشل استيراد LoginWindow: {error_msg}")
    debug_log_import("account.LoginWindow", success=False, error=error_msg)
    LoginWindow = None

# 4. account.MultiStepFormWindow
debug_log("\n📦 محاولة استيراد account.MultiStepFormWindow...")
try:
    debug_log("  استيراد MultiStepFormWindow من account.MultiStepFormWindow")
    from account.MultiStepFormWindow import MultiStepFormWindow
    debug_log("  ✅ MultiStepFormWindow مستورد بنجاح")
    debug_log_import("account.MultiStepFormWindow", success=True)
except Exception as e:
    error_msg = str(e)
    debug_log(f"  ❌ فشل استيراد MultiStepFormWindow: {error_msg}")
    debug_log_import("account.MultiStepFormWindow", success=False, error=error_msg)
    MultiStepFormWindow = None

# 5. account.ModernAccountPage
debug_log("\n📦 محاولة استيراد account.ModernAccountPage...")
try:
    debug_log("  استيراد ModernAccountPage من account.ModernAccountPage")
    from account.ModernAccountPage import ModernAccountPage
    debug_log("  ✅ ModernAccountPage مستورد بنجاح")
    debug_log_import("account.ModernAccountPage", success=True)
except Exception as e:
    error_msg = str(e)
    debug_log(f"  ❌ فشل استيراد ModernAccountPage: {error_msg}")
    debug_log_import("account.ModernAccountPage", success=False, error=error_msg)
    ModernAccountPage = None

# 6. account.account_config
debug_log("\n📦 محاولة استيراد account.account_config...")
try:
    debug_log("  استيراد account_config من account.account_config")
    from account.account_config import account_config
    debug_log("  ✅ account_config مستورد بنجاح")
    debug_log_import("account.account_config", success=True)
except Exception as e:
    error_msg = str(e)
    debug_log(f"  ❌ فشل استيراد account_config: {error_msg}")
    debug_log_import("account.account_config", success=False, error=error_msg)
    account_config = None

# 7. account.SoundManager
debug_log("\n📦 محاولة استيراد account.SoundManager...")
try:
    debug_log("  استيراد sound_manager من account.SoundManager")
    from account.SoundManager import sound_manager
    debug_log("  ✅ sound_manager مستورد بنجاح")
    debug_log_import("account.SoundManager", success=True)
except Exception as e:
    error_msg = str(e)
    debug_log(f"  ❌ فشل استيراد sound_manager: {error_msg}")
    debug_log_import("account.SoundManager", success=False, error=error_msg)
    sound_manager = None

# تحقق من نجاح جميع الوحدات
debug_log("\n" + "=" * 60)
debug_log("📊 ملخص استيراد وحدات account")
debug_log("=" * 60)

account_modules = {
    "AccountTokenManager": AccountTokenManager,
    "ApiWorker": ApiWorker,
    "LoginWindow": LoginWindow,
    "MultiStepFormWindow": MultiStepFormWindow,
    "ModernAccountPage": ModernAccountPage,
    "account_config": account_config,
    "sound_manager": sound_manager,
}

all_success = True
for name, module in account_modules.items():
    status = "✅" if module is not None else "❌"
    debug_log(f"  {status} {name}: {module if module is not None else 'None'}")
    if module is None:
        all_success = False

if all_success:
    ACCOUNT_AVAILABLE = True
    debug_log("\n✅ تم استيراد جميع وحدات account بنجاح!")
else:
    ACCOUNT_AVAILABLE = False
    debug_log("\n❌ فشل استيراد بعض وحدات account.")
    debug_log("   القيم الفارغة:")
    for name, module in account_modules.items():
        if module is None:
            debug_log(f"     ❌ {name} = None")

debug_log(f"\n✅ ACCOUNT_AVAILABLE = {ACCOUNT_AVAILABLE}")

# ============================================================
# 🔍 استيراد باقي الوحدات مع تشخيص
# ============================================================

debug_log("\n" + "=" * 60)
debug_log("🔍 مرحلة 3: استيراد الوحدات الجذرية (config, token_manager, ui, browser, pdfviewer, graph, eyesai, tree)")
debug_log("=" * 60)

# قائمة الوحدات التي سيتم استيرادها مع تشخيص
modules_to_import = [
    ("config", "config"),
    ("token_manager", "token_manager"),
    ("ui", "ui"),
   

]

debug_log("\n📦 محاولة استيراد الوحدات الجذرية...")
for module_name, import_name in modules_to_import:
    debug_log(f"\n📦 محاولة استيراد {module_name}...")
    try:
        # تحقق من وجود الملف
        module_file = os.path.join(BASE_DIR, f"{import_name}.py")
        if os.path.exists(module_file):
            debug_log(f"  📄 ملف موجود: {module_file}")
        else:
            debug_log(f"  ⚠️ ملف غير موجود: {module_file}")
            # Create placeholder if missing
            if module_name == "tree":
                with open(module_file, 'w', encoding='utf-8') as f:
                    f.write('# tree.py - Placeholder module\ndef get_tree():\n    return {}\n')
                debug_log(f"  ✅ Created placeholder: {module_file}")
        
        exec(f"import {import_name}")
        debug_log(f"  ✅ {module_name} مستورد بنجاح")
        debug_log_import(module_name, success=True)
    except ImportError as e:
        error_msg = str(e)
        debug_log(f"  ❌ فشل استيراد {module_name}: {error_msg}")
        debug_log_import(module_name, success=False, error=error_msg)
    except Exception as e:
        error_msg = str(e)
        debug_log(f"  ❌ خطأ غير متوقع في {module_name}: {error_msg}")
        debug_log_import(module_name, success=False, error=error_msg)

# ============================================================
# 🔍 استيراد وحدات المجلدات الفرعية
# ============================================================

debug_log("\n" + "=" * 60)
debug_log("🔍 مرحلة 4: استيراد وحدات المجلدات الفرعية (quiz, poll, chat, StudentManager, quizviewer, stream1, eyesai, feedback)")
debug_log("=" * 60)

# استيراد الوحدات من مجلدات فرعية
sub_modules = [
    ("quiz.quiz", "quiz"),
    ("poll.poll", "poll"),
    ("StudentManager.StudentManager", "StudentManager"),
    ("quizviewer.quizviewer", "quizviewer"),
    ("stream1.streamer", "stream1"),
    
]

debug_log("\n📦 محاولة استيراد وحدات المجلدات الفرعية...")
for import_path, display_name in sub_modules:
    debug_log(f"\n📦 محاولة استيراد {display_name} ({import_path})...")
    try:
        # تحقق من وجود الملف
        module_parts = import_path.split('.')
        if len(module_parts) == 2:
            module_dir = os.path.join(BASE_DIR, module_parts[0])
            module_file = os.path.join(module_dir, f"{module_parts[1]}.py")
            if os.path.exists(module_file):
                debug_log(f"  📄 ملف موجود: {module_file}")
            else:
                debug_log(f"  ⚠️ ملف غير موجود: {module_file}")
                # Create placeholder directories and files for missing modules
                if display_name in ["eyesai", "feedback"]:
                    os.makedirs(module_dir, exist_ok=True)
                    init_file = os.path.join(module_dir, "__init__.py")
                    if not os.path.exists(init_file):
                        with open(init_file, 'w', encoding='utf-8') as f:
                            f.write(f'# {module_parts[0]} package\n')
                    
                    if not os.path.exists(module_file):
                        if display_name == "eyesai":
                            content = '''# eyes/aidashboard.py - Placeholder
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PySide6.QtCore import Qt

class TeacherDashboard(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        label = QLabel("🤖 AI Dashboard (Coming Soon)")
        label.setStyleSheet("font-size: 24px; color: white;")
        layout.addWidget(label)
    
    def toggle_language(self):
        pass
'''
                        elif display_name == "feedback":
                            content = '''# feedback/feedback.py - Placeholder
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PySide6.QtCore import Qt, Signal

class FeedbackForm(QWidget):
    feedback_submitted = Signal(object)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        label = QLabel("💬 Feedback (Coming Soon)")
        label.setStyleSheet("font-size: 24px; color: white;")
        layout.addWidget(label)

class RecentFeedbackPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        label = QLabel("Recent Feedback")
        label.setStyleSheet("font-size: 16px; color: white;")
        layout.addWidget(label)
    
    def add_feedback(self, feedback):
        pass

class OrbBackground(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background: transparent;")
'''
                        with open(module_file, 'w', encoding='utf-8') as f:
                            f.write(content)
                        debug_log(f"  ✅ Created placeholder: {module_file}")
        
        exec(f"from {import_path} import *")
        debug_log(f"  ✅ {display_name} مستورد بنجاح")
        debug_log_import(display_name, success=True)
    except ImportError as e:
        error_msg = str(e)
        debug_log(f"  ❌ فشل استيراد {display_name}: {error_msg}")
        debug_log_import(display_name, success=False, error=error_msg)
    except Exception as e:
        error_msg = str(e)
        debug_log(f"  ❌ خطأ غير متوقع في {display_name}: {error_msg}")
        debug_log_import(display_name, success=False, error=error_msg)

# ============================================================
# PySide6 imports – MUST BE FIRST (after SSL patch)
# ============================================================

debug_log("\n" + "=" * 60)
debug_log("🔍 مرحلة 5: استيراد PySide6")
debug_log("=" * 60)

# Patch requests to use verify=False globally
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

from requests.adapters import HTTPAdapter
from urllib3.poolmanager import PoolManager

class InsecureHTTPAdapter(HTTPAdapter):
    """Custom adapter that ignores SSL verification"""
    def init_poolmanager(self, *args, **kwargs):
        kwargs['cert_reqs'] = ssl.CERT_NONE
        kwargs['assert_hostname'] = False
        return super().init_poolmanager(*args, **kwargs)

    def proxy_manager_for(self, *args, **kwargs):
        kwargs['cert_reqs'] = ssl.CERT_NONE
        kwargs['assert_hostname'] = False
        return super().proxy_manager_for(*args, **kwargs)

# Save original methods
_original_get = requests.get
_original_post = requests.post
_original_put = requests.put
_original_delete = requests.delete

# Patch all methods
def _patch_request(original, *args, **kwargs):
    kwargs['verify'] = False
    return original(*args, **kwargs)

requests.get = lambda *args, **kwargs: _patch_request(_original_get, *args, **kwargs)
requests.post = lambda *args, **kwargs: _patch_request(_original_post, *args, **kwargs)
requests.put = lambda *args, **kwargs: _patch_request(_original_put, *args, **kwargs)
requests.delete = lambda *args, **kwargs: _patch_request(_original_delete, *args, **kwargs)

print("🔓 SSL verification globally disabled for development")
print(f"📡 API Base URL: {getattr(sys.modules.get('config'), 'API_BASE_URL', 'Not loaded yet')}")

# PySide6 imports
debug_log("\n📦 محاولة استيراد PySide6...")
try:
    from PySide6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget,
        QPushButton, QLabel, QFrame, QScrollArea, QSizePolicy, QMessageBox,
        QGraphicsOpacityEffect, QGraphicsDropShadowEffect, QProgressBar, QDialog, QToolTip,
        QLineEdit, QComboBox, QDialogButtonBox, QTextEdit, QListWidget, QSpinBox,
        QCheckBox, QGroupBox, QTableWidget, QTableWidgetItem, QHeaderView, QStatusBar,
        QSystemTrayIcon, QMenu, QSlider, QFileDialog
    )
    from PySide6.QtCore import (
        Qt, QPropertyAnimation, QEasingCurve, QThreadPool, QTimer,
        QSize, QPoint, QPointF, QRect, QThread, Signal, QObject, QByteArray,
        QRectF, Property, QEventLoop, QMetaObject, Q_ARG
    )
    from PySide6.QtGui import (
        QPalette, QColor, QFont, QPainter, QPen, QBrush, QLinearGradient,
        QPainterPath, QPixmap, QImageReader, QIcon, QFontDatabase, QShortcut, QKeySequence,
        QAction
    )
    from PySide6.QtSvgWidgets import QSvgWidget
    from PySide6.QtSvg import QSvgRenderer
    from PySide6.QtNetwork import QTcpSocket
    from PySide6.QtCore import QProcess
    debug_log("  ✅ PySide6 مستورد بنجاح")
    debug_log_import("PySide6", success=True)
except ImportError as e:
    error_msg = str(e)
    debug_log(f"  ❌ فشل استيراد PySide6: {error_msg}")
    debug_log_import("PySide6", success=False, error=error_msg)
    sys.exit(1)
except Exception as e:
    error_msg = str(e)
    debug_log(f"  ❌ خطأ غير متوقع في PySide6: {error_msg}")
    debug_log_import("PySide6", success=False, error=error_msg)
    sys.exit(1)

# Central config
import config

# Import the Dashboard UI from ui.py
from ui import Dashboard, DockCircle, IconButton, CloseButton, LogoutButton, FirstDockContainer

# ============================================================
# Global shutdown and cleanup system
# ============================================================

debug_log("\n" + "=" * 60)
debug_log("✅ التشخيص مكتمل - بدء تهيئة التطبيق")
debug_log("=" * 60)

class CleanupManager:
    _instance = None
    _shutdown_requested = False
    _cleanup_handlers = []
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    @classmethod
    def register_cleanup_handler(cls, handler, name=""):
        cls._cleanup_handlers.append((name, handler))
    
    @classmethod
    def request_shutdown(cls):
        cls._shutdown_requested = True
    
    @classmethod
    def is_shutdown_requested(cls):
        return cls._shutdown_requested
    
    @classmethod
    def run_all_cleanups(cls):
        print("\n🧹 Running all cleanup handlers...")
        for name, handler in cls._cleanup_handlers:
            try:
                handler()
                if name:
                    print(f"   {name} cleaned")
            except Exception as e:
                print(f"  ❌ Error in {name}: {e}")
        cls._cleanup_handlers.clear()


class ThreadCleanup:
    @staticmethod
    def safe_stop_thread(thread, timeout=3000):
        if not thread:
            return
        try:
            if hasattr(thread, 'isRunning') and thread.isRunning():
                thread.quit()
                if not thread.wait(timeout):
                    thread.terminate()
                    thread.wait(1000)
            if hasattr(thread, 'deleteLater'):
                thread.deleteLater()
        except Exception as e:
            print(f"Thread cleanup error: {e}")


class TimerCleanup:
    @staticmethod
    def cleanup_all_timers(widget):
        for timer in widget.findChildren(QTimer):
            if timer.isActive():
                timer.stop()
            timer.deleteLater()


class AnimationCleanup:
    @staticmethod
    def cleanup_animations(widget):
        effect = widget.graphicsEffect()
        if effect:
            widget.setGraphicsEffect(None)
            effect.deleteLater()
        for animation in widget.findChildren(QPropertyAnimation):
            animation.stop()
            animation.deleteLater()


class ModuleCleanupManager:
    _registered_modules = {}
    _module_instances = weakref.WeakSet()
    
    @classmethod
    def register_module(cls, name, module, cleanup_func=None):
        cls._registered_modules[name] = {
            'module': module,
            'cleanup': cleanup_func,
            'instances': []
        }
    
    @classmethod
    def register_instance(cls, module_name, instance):
        if module_name in cls._registered_modules:
            cls._registered_modules[module_name]['instances'].append(weakref.ref(instance))
        cls._module_instances.add(instance)
    
    @classmethod
    def cleanup_module(cls, module_name):
        if module_name not in cls._registered_modules:
            return False
        info = cls._registered_modules[module_name]
        if info['cleanup']:
            try:
                info['cleanup']()
            except Exception as e:
                print(f"Cleanup error for {module_name}: {e}")
        for instance_ref in info['instances']:
            instance = instance_ref()
            if instance:
                if hasattr(instance, 'shutdown'):
                    instance.shutdown()
                elif hasattr(instance, 'close'):
                    instance.close()
                if hasattr(instance, 'deleteLater'):
                    instance.deleteLater()
        info['instances'].clear()
        return True
    
    @classmethod
    def cleanup_all(cls):
        for module_name in list(cls._registered_modules.keys()):
            cls.cleanup_module(module_name)
        cls._module_instances.clear()


class ForceCleanup:
    @staticmethod
    def cleanup_websockets(obj):
        for attr_name in dir(obj):
            if 'websocket' in attr_name.lower() or 'ws' in attr_name.lower():
                attr = getattr(obj, attr_name)
                if hasattr(attr, 'close'):
                    try:
                        if asyncio.iscoroutinefunction(attr.close):
                            loop = asyncio.new_event_loop()
                            asyncio.set_event_loop(loop)
                            loop.run_until_complete(attr.close())
                            loop.close()
                        else:
                            attr.close()
                    except Exception:
                        pass
    
    @staticmethod
    def cleanup_sockets(obj):
        for attr_name in dir(obj):
            if 'socket' in attr_name.lower():
                attr = getattr(obj, attr_name)
                try:
                    if hasattr(attr, 'shutdown'):
                        attr.shutdown(socket.SHUT_RDWR)
                    if hasattr(attr, 'close'):
                        attr.close()
                except Exception:
                    pass
    
    @staticmethod
    def cleanup_threads(obj):
        for attr_name in dir(obj):
            if 'thread' in attr_name.lower():
                attr = getattr(obj, attr_name)
                ThreadCleanup.safe_stop_thread(attr)


def force_close_all_websockets():
    try:
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                for task in asyncio.all_tasks(loop):
                    if not task.done():
                        task.cancel()
        except:
            pass
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        for task in asyncio.all_tasks(loop):
            if not task.done():
                task.cancel()
        try:
            loop.run_until_complete(asyncio.sleep(0.1))
        except:
            pass
        loop.close()
        print(" Asyncio cleanup attempted")
    except Exception as e:
        print(f"Asyncio cleanup error (ignored): {e}")


def restart_application():
    program = sys.executable
    args = sys.argv[:]
    CleanupManager.run_all_cleanups()
    ModuleCleanupManager.cleanup_all()
    gc.collect()
    gc.collect()
    QProcess.startDetached(program, args)
    os._exit(0)


def close_application_securely(message=None):
    if message:
        print(f"🔒 Secure exit: {message}")
    else:
        print("🔒 Secure exit requested")
    CleanupManager.request_shutdown()
    CleanupManager.run_all_cleanups()
    app = QApplication.instance()
    if app is not None:
        try:
            app.closeAllWindows()
        except Exception as e:
            print(f"⚠️ closeAllWindows failed: {e}")
        try:
            app.quit()
        except Exception as e:
            print(f"⚠️ app.quit() failed: {e}")
    sys.exit(0)


# ============================================================
# Custom progress bar for splash screen
# ============================================================
class ProgressFill(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedHeight(12)
        self.setMinimumWidth(350)
        self._progress = 0
        self._animation = None

    def get_progress(self):
        return self._progress

    def set_progress(self, value):
        self._progress = max(0, min(100, value))
        self.update()

    progress = Property(float, get_progress, set_progress)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        rect = self.rect()
        path.addRoundedRect(rect, 6, 6)
        painter.fillPath(path, QColor(0, 0, 0, 20))
        if self._progress > 0:
            progress_width = int(self.width() * self._progress / 100)
            progress_path = QPainterPath()
            progress_rect = (0, 0, progress_width, self.height())
            progress_path.addRoundedRect(*progress_rect, 6, 6)
            gradient = QLinearGradient(0, 0, progress_width, 0)
            gradient.setColorAt(0, QColor(255, 215, 0))
            gradient.setColorAt(1, QColor(255, 200, 0))
            painter.fillPath(progress_path, QBrush(gradient))
    
    def cleanup(self):
        if self._animation:
            self._animation.stop()
            self._animation.deleteLater()
            self._animation = None


class SplashWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(800, 480)
        self._timers = []
        self._effects = []

        screen = QApplication.primaryScreen().geometry()
        self.move((screen.width() - self.width()) // 2,
                  (screen.height() - self.height()) // 2)

        container = QFrame(self)
        container.setGeometry(0, 0, self.width(), self.height())
        container.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 40px;
            }
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(50)
        shadow.setColor(QColor(0, 20, 50, 80))
        shadow.setOffset(0, 15)
        container.setGraphicsEffect(shadow)
        self._effects.append(shadow)

        layout = QVBoxLayout(container)
        layout.setAlignment(Qt.AlignCenter)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignCenter)
        logo_path = os.path.join(os.path.dirname(__file__), "latigo.png")
        if os.path.exists(logo_path):
            reader = QImageReader(logo_path)
            reader.setAutoTransform(True)
            reader.setQuality(100)
            image = reader.read()
            if not image.isNull():
                pixmap = QPixmap.fromImage(image)
                pixmap.setDevicePixelRatio(self.devicePixelRatio())
                scaled_pixmap = pixmap.scaled(
                    1000, 400,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                logo_label.setPixmap(scaled_pixmap)
            else:
                logo_label.setText("📱 Latigo Teacher")
                logo_label.setStyleSheet("font-size: 48px; color: #1e2f48; font-weight: bold;")
        else:
            logo_label.setText("📱 Latigo Teacher")
            logo_label.setStyleSheet("font-size: 48px; color: #1e2f48; font-weight: bold;")
        layout.addWidget(logo_label)

        self.loading_text = QLabel("Loading Latigo Teacher Platform...")
        self.loading_text.setAlignment(Qt.AlignCenter)
        self.loading_text.setStyleSheet("font-size: 16px; color: #4285F4; margin-top: 10px;")
        layout.addWidget(self.loading_text)

        self.progress_bar = ProgressFill()
        self.progress_bar.setMinimumWidth(800)
        layout.addWidget(self.progress_bar, alignment=Qt.AlignCenter)

    def set_progress(self, value):
        self.progress_bar.set_progress(value)

    def set_loading_text(self, text):
        self.loading_text.setText(text)

    def cleanup(self):
        TimerCleanup.cleanup_all_timers(self)
        for effect in self._effects:
            effect.deleteLater()
        self._effects.clear()
        self.progress_bar.cleanup()


# ============================================================
# Global Message Box Styling
# ============================================================
class MessageBoxInterceptor:
    @staticmethod
    def install():
        original_critical = QMessageBox.critical
        original_information = QMessageBox.information
        original_warning = QMessageBox.warning
        original_question = QMessageBox.question
        original_about = QMessageBox.about

        @staticmethod
        def patched_critical(parent, title, text, buttons=QMessageBox.Ok, defaultButton=QMessageBox.NoButton):
            msg_box = QMessageBox(parent)
            msg_box.setIcon(QMessageBox.Critical)
            msg_box.setWindowTitle(title)
            msg_box.setText(text)
            msg_box.setStandardButtons(buttons)
            msg_box.setDefaultButton(defaultButton)
            MessageInterceptorStyler.apply_style(msg_box)
            return msg_box.exec()

        @staticmethod
        def patched_information(parent, title, text, buttons=QMessageBox.Ok, defaultButton=QMessageBox.NoButton):
            msg_box = QMessageBox(parent)
            msg_box.setIcon(QMessageBox.Information)
            msg_box.setWindowTitle(title)
            msg_box.setText(text)
            msg_box.setStandardButtons(buttons)
            msg_box.setDefaultButton(defaultButton)
            MessageInterceptorStyler.apply_style(msg_box)
            return msg_box.exec()

        @staticmethod
        def patched_warning(parent, title, text, buttons=QMessageBox.Ok, defaultButton=QMessageBox.NoButton):
            msg_box = QMessageBox(parent)
            msg_box.setIcon(QMessageBox.Warning)
            msg_box.setWindowTitle(title)
            msg_box.setText(text)
            msg_box.setStandardButtons(buttons)
            msg_box.setDefaultButton(defaultButton)
            MessageInterceptorStyler.apply_style(msg_box)
            return msg_box.exec()

        @staticmethod
        def patched_question(parent, title, text, buttons=QMessageBox.Yes | QMessageBox.No, defaultButton=QMessageBox.NoButton):
            msg_box = QMessageBox(parent)
            msg_box.setIcon(QMessageBox.Question)
            msg_box.setWindowTitle(title)
            msg_box.setText(text)
            msg_box.setStandardButtons(buttons)
            msg_box.setDefaultButton(defaultButton)
            MessageInterceptorStyler.apply_style(msg_box)
            return msg_box.exec()

        @staticmethod
        def patched_about(parent, title, text):
            msg_box = QMessageBox(parent)
            msg_box.setWindowTitle(title)
            msg_box.setText(text)
            msg_box.setStandardButtons(QMessageBox.Ok)
            MessageInterceptorStyler.apply_style(msg_box)
            msg_box.exec()

        QMessageBox.critical = patched_critical
        QMessageBox.information = patched_information
        QMessageBox.warning = patched_warning
        QMessageBox.question = patched_question
        QMessageBox.about = patched_about


class MessageInterceptorStyler:
    @staticmethod
    def apply_style(msg_box):
        msg_box.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        msg_box.setAttribute(Qt.WA_TranslucentBackground)
        msg_box.setStyleSheet("""
            QMessageBox { background-color: transparent; }
            QMessageBox QFrame {
                background-color: rgba(255, 255, 255, 0.95);
                border-radius: 20px;
                border: 0.5px solid rgba(0, 0, 0, 0.1);
            }
            QLabel#qt_msgbox_label {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial;
                font-size: 13px;
                color: #1d1d1f;
                padding: 20px 20px 10px 20px;
                min-width: 300px;
                max-width: 400px;
            }
            QLabel#qt_msgboxex_icon_label { padding-left: 20px; }
            QPushButton {
                background-color: #0071e3;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 18px;
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial;
                font-size: 13px;
                font-weight: 500;
                min-width: 70px;
                min-height: 30px;
            }
            QPushButton:hover { background-color: #0077ed; }
            QPushButton:pressed { background-color: #0068c9; }
            QPushButton[text="Cancel"], QPushButton[text="No"] {
                background-color: #e9e9ed;
                color: #1d1d1f;
            }
            QPushButton[text="Cancel"]:hover, QPushButton[text="No"]:hover {
                background-color: #d9d9e0;
            }
            QPushButton[text="Yes"], QPushButton[text="OK"] {
                background-color: #0071e3;
            }
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setColor(QColor(0, 0, 0, 40))
        shadow.setOffset(0, 8)
        msg_box.setGraphicsEffect(shadow)

        icon = msg_box.icon()
        if icon == QMessageBox.Critical:
            msg_box.setStyleSheet(msg_box.styleSheet() + """
                QPushButton { background-color: #ff3b30; }
                QPushButton:hover { background-color: #ff5f57; }
                QPushButton:pressed { background-color: #e6352b; }
            """)
        elif icon == QMessageBox.Warning:
            msg_box.setStyleSheet(msg_box.styleSheet() + """
                QPushButton { background-color: #ffcc00; color: #1d1d1f; }
                QPushButton:hover { background-color: #ffd633; }
                QPushButton:pressed { background-color: #e6b800; }
            """)
        elif icon == QMessageBox.Information:
            msg_box.setStyleSheet(msg_box.styleSheet() + """
                QPushButton { background-color: #34c759; }
                QPushButton:hover { background-color: #3dda6a; }
                QPushButton:pressed { background-color: #2fb350; }
            """)


# ============================================================
# Startup Worker – loads only existing modules
# ============================================================
class StartupWorker(QObject):
    progress = Signal(int)
    status = Signal(str)
    finished = Signal(dict)

    def run(self):
        result = {}

        def step(percent, status_text=None, key=None, value=None):
            self.progress.emit(percent)
            if status_text:
                self.status.emit(status_text)
            if key is not None:
                result[key] = value

        step(5, "Setting up directories...")
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        if BASE_DIR not in sys.path:
            sys.path.insert(0, BASE_DIR)
        result['BASE_DIR'] = BASE_DIR

        ACCOUNT_DIR = os.path.join(BASE_DIR, "account")
        if os.path.exists(ACCOUNT_DIR):
            if ACCOUNT_DIR not in sys.path:
                sys.path.insert(0, ACCOUNT_DIR)
            init_file = os.path.join(ACCOUNT_DIR, "__init__.py")
            if not os.path.exists(init_file):
                try:
                    with open(init_file, 'w') as f:
                        f.write('# Account package\n')
                except Exception as e:
                    print(f"⚠️ Could not create __init__.py: {e}")
        result['ACCOUNT_DIR'] = ACCOUNT_DIR

        ICONS_DIR = os.path.join(BASE_DIR, "icons")
        result['ICONS_DIR'] = ICONS_DIR

        step(7, "Loading chat module...")
        CHAT_DIR = os.path.join(BASE_DIR, "chat")
        if os.path.exists(CHAT_DIR) and CHAT_DIR not in sys.path:
            sys.path.insert(0, CHAT_DIR)
            print("📁 Chat directory added to path")

        step(10, "Loading token manager...")
        try:
            from token_manager import token_manager, get_current_room, get_available_rooms, set_token, clear_token, get_auth_headers, sync_token_with_server, sync_if_needed
            result['TOKEN_MANAGER_AVAILABLE'] = True
            result['token_manager'] = token_manager
            result['get_current_room'] = get_current_room
            result['get_available_rooms'] = get_available_rooms
            result['set_token'] = set_token
            result['clear_token'] = clear_token
            result['get_auth_headers'] = get_auth_headers
            result['sync_token_with_server'] = sync_token_with_server
            result['sync_if_needed'] = sync_if_needed
            print(" Central TokenManager imported")
        except ImportError as e:
            print(f"⚠️ TokenManager not available: {e}")
            result['TOKEN_MANAGER_AVAILABLE'] = False
            def dummy(*args, **kwargs): return None
            result['get_current_room'] = lambda: "room1"
            result['get_available_rooms'] = lambda: ["room1"]
            result['set_token'] = dummy
            result['clear_token'] = dummy
            result['get_auth_headers'] = lambda: {}
            result['sync_token_with_server'] = lambda *a, **kw: False
            result['sync_if_needed'] = lambda *a, **kw: False

        step(15, "Loading account modules...")
        # ✅ استخدام المتغيرات العامة التي تم استيرادها في أعلى الملف
        result['ACCOUNT_AVAILABLE'] = ACCOUNT_AVAILABLE
        result['AccountTokenManager'] = AccountTokenManager
        result['ApiWorker'] = ApiWorker
        result['LoginWindow'] = LoginWindow
        result['MultiStepFormWindow'] = MultiStepFormWindow
        result['ModernAccountPage'] = ModernAccountPage
        result['account_config'] = account_config
        result['sound_manager'] = sound_manager
        if ACCOUNT_AVAILABLE:
            print("✅ Account modules already imported (using global variables)")
        else:
            print("⚠️ Account modules not available (check top-level imports)")

        step(20, "Loading StudentManager module...")
        STUDENT_MANAGER_AVAILABLE = False
        StudentManagerWidget = None
        try:
            student_dir = os.path.join(BASE_DIR, "StudentManager")
            if os.path.exists(student_dir) and student_dir not in sys.path:
                sys.path.insert(0, student_dir)
            
            from StudentManager.StudentManager import TeacherDashboard as StudentManagerWidget
            STUDENT_MANAGER_AVAILABLE = True
            print(" StudentManager module imported successfully from StudentManager.StudentManager")
        except ImportError as e:
            print(f"⚠️ StudentManager.StudentManager import failed: {e}")
            try:
                student_path = os.path.join(student_dir, "StudentManager.py")
                if os.path.exists(student_path):
                    spec = importlib.util.spec_from_file_location("StudentManager", student_path)
                    student_module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(student_module)
                    if hasattr(student_module, 'TeacherDashboard'):
                        StudentManagerWidget = student_module.TeacherDashboard
                        STUDENT_MANAGER_AVAILABLE = True
                        print(" StudentManager module imported from file path")
            except Exception as e2:
                print(f"⚠️ StudentManager module not available: {e2}")
        
        result['STUDENT_MANAGER_AVAILABLE'] = STUDENT_MANAGER_AVAILABLE
        result['StudentManagerWidget'] = StudentManagerWidget
        print(f"📊 StudentManager AVAILABLE: {STUDENT_MANAGER_AVAILABLE}")

        step(25, "Loading quiz module...")
        QUIZ_AVAILABLE = False
        QuizApp = None
        try:
            from quiz.quiz import TeacherWindow as QuizApp
            QUIZ_AVAILABLE = True
            print("Quiz module imported successfully")
        except ImportError as e:
            print(f"Direct quiz import failed: {e}")
            try:
                quiz_dir = os.path.join(BASE_DIR, "quiz")
                if os.path.exists(quiz_dir) and quiz_dir not in sys.path:
                    sys.path.insert(0, quiz_dir)
                quiz_path = os.path.join(quiz_dir, "quiz.py")
                if os.path.exists(quiz_path):
                    spec = importlib.util.spec_from_file_location("quiz_module", quiz_path)
                    quiz_module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(quiz_module)
                    QuizApp = quiz_module.TeacherWindow
                    QUIZ_AVAILABLE = True
                    print("Quiz module imported from quiz/quiz.py")
            except Exception as e:
                print(f"Quiz module not available: {e}")
        result['QUIZ_AVAILABLE'] = QUIZ_AVAILABLE
        result['QuizApp'] = QuizApp

        step(30, "Loading poll module...")
        POLL_AVAILABLE = False
        PollApp = None
        try:
            from poll.poll import TeacherWindow as PollApp
            POLL_AVAILABLE = True
            print("Poll module imported")
        except ImportError as e:
            print(f"Poll module not available: {e}")
        result['POLL_AVAILABLE'] = POLL_AVAILABLE
        result['PollApp'] = PollApp

        # ============================================================
        # WHITEBOARD LOADING - UPDATED to use main.py.py
        # ============================================================
        step(40, "Loading whiteboard module...")
        WHITEBOARD_AVAILABLE = False
        WhiteboardApp = None
        try:
            # First try: use the new combined whiteboard file
            from Whiteboard.main import WhiteboardAppWrapper
            WHITEBOARD_AVAILABLE = True
            WhiteboardApp = WhiteboardAppWrapper
            print("✅ Whiteboard module imported from main.py")
        except ImportError as e:
            print(f"⚠️ main not found: {e}")
            # Fallback: try the original Whiteboard module
            try:
                whiteboard_dir = os.path.join(BASE_DIR, "Whiteboard")
                if os.path.exists(whiteboard_dir) and whiteboard_dir not in sys.path:
                    sys.path.insert(0, whiteboard_dir)
                from Whiteboard.main import WhiteboardAppWrapper
                WHITEBOARD_AVAILABLE = True
                WhiteboardApp = WhiteboardAppWrapper
                print("✅ Whiteboard module imported from Whiteboard.main (fallback)")
            except ImportError as e2:
                print(f"❌ Whiteboard module not available: {e2}")
        result['WHITEBOARD_AVAILABLE'] = WHITEBOARD_AVAILABLE
        result['WhiteboardApp'] = WhiteboardApp
        print(f"📊 WHITEBOARD_AVAILABLE: {WHITEBOARD_AVAILABLE}")


        step(50, "Loading video stream module...")
        VIDEO_STREAM_AVAILABLE = False
        VideoWindow = None
        try:
            streamer_path = os.path.join(BASE_DIR, "stream1", "streamer.py")
            print(f"🔍 Looking for streamer.py at: {streamer_path}")
            if os.path.exists(streamer_path):
                print(f" Found streamer.py, loading...")
                spec = importlib.util.spec_from_file_location("streamer", streamer_path)
                streamer_module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(streamer_module)
                if hasattr(streamer_module, 'VideoWindow'):
                    VideoWindow = streamer_module.VideoWindow
                    VIDEO_STREAM_AVAILABLE = True
                    print(" VideoWindow imported successfully")
                else:
                    print("⚠️ VideoWindow class not found in streamer.py")
                    print(f"   Available attributes: {[a for a in dir(streamer_module) if not a.startswith('_')]}")
            else:
                print(f"❌ streamer.py not found at: {streamer_path}")
        except Exception as e:
            print(f"❌ Error loading stream module: {e}")
            import traceback
            traceback.print_exc()
        result['VIDEO_STREAM_AVAILABLE'] = VIDEO_STREAM_AVAILABLE
        result['VideoWindow'] = VideoWindow
        print(f"📊 VIDEO_STREAM_AVAILABLE: {VIDEO_STREAM_AVAILABLE}")

        # ============ NEW: Load QuizViewer module ============
        step(52, "Loading QuizViewer module...")
        QUIZVIEWER_AVAILABLE = False
        QuizViewerMainWindow = None
        try:
            # Try direct import first
            from quizviewer.quizviewer import MainWindow as QuizViewerMainWindow
            QUIZVIEWER_AVAILABLE = True
            print("✅ QuizViewer module imported successfully")
        except ImportError as e:
            print(f"⚠️ Direct quizviewer import failed: {e}")
            try:
                # Try loading from file path
                quizviewer_dir = os.path.join(BASE_DIR, "quizviewer")
                if os.path.exists(quizviewer_dir) and quizviewer_dir not in sys.path:
                    sys.path.insert(0, quizviewer_dir)
                quizviewer_path = os.path.join(quizviewer_dir, "quizviewer.py")
                if os.path.exists(quizviewer_path):
                    print(f"   Found quizviewer.py at: {quizviewer_path}")
                    spec = importlib.util.spec_from_file_location("quizviewer_module", quizviewer_path)
                    quizviewer_module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(quizviewer_module)
                    if hasattr(quizviewer_module, 'MainWindow'):
                        QuizViewerMainWindow = quizviewer_module.MainWindow
                        QUIZVIEWER_AVAILABLE = True
                        print("✅ QuizViewer module imported from file path")
                    else:
                        print("⚠️ MainWindow class not found in quizviewer.py")
                        print(f"   Available attributes: {[a for a in dir(quizviewer_module) if not a.startswith('_')]}")
            except Exception as e2:
                print(f"❌ QuizViewer file import failed: {e2}")
                import traceback
                traceback.print_exc()
        result['QUIZVIEWER_AVAILABLE'] = QUIZVIEWER_AVAILABLE
        result['QuizViewerMainWindow'] = QuizViewerMainWindow
        print(f"📊 QUIZVIEWER_AVAILABLE: {QUIZVIEWER_AVAILABLE}")
        # ============ END NEW ============

        step(55, "Checking for existing token...")
        token = None
        from_txt = False
        if ACCOUNT_AVAILABLE:
            token_txt_path = os.path.join(ACCOUNT_DIR, "token.txt")
            if os.path.exists(token_txt_path):
                try:
                    with open(token_txt_path, 'r', encoding='utf-8') as f:
                        token = f.read().strip()
                    if token:
                        from_txt = True
                        print("📄 token.txt found")
                except Exception as e:
                    print(f"Failed to read token.txt: {e}")
            if not token and AccountTokenManager:
                token_data = AccountTokenManager.load_tokens()
                if token_data:
                    token = token_data.get("access_token")
                    print("📁 Saved tokens found")
        result['token'] = token
        result['from_txt'] = from_txt

        step(60, "Loading token...")
        token = result.get('token')
        result['token_valid'] = False  # سيتم تحديثه في main()
        result['user_data'] = None
        print("ℹ️ Token validation will be done in main()")

        print("\n" + "=" * 50)
        print("MODULE AVAILABILITY SUMMARY:")
        print(f"  ACCOUNT_AVAILABLE: {ACCOUNT_AVAILABLE}")
        print(f"  AI_DASHBOARD_AVAILABLE: {result.get('AI_DASHBOARD_AVAILABLE', False)}")
        print(f"  FEEDBACK_AVAILABLE: {result.get('FEEDBACK_AVAILABLE', False)}")
        print(f"  WHITEBOARD_AVAILABLE: {result.get('WHITEBOARD_AVAILABLE', False)}")
        print(f"  QUIZ_AVAILABLE: {result.get('QUIZ_AVAILABLE', False)}")
        print(f"  POLL_AVAILABLE: {result.get('POLL_AVAILABLE', False)}")
        print(f"  STUDENT_MANAGER_AVAILABLE: {result.get('STUDENT_MANAGER_AVAILABLE', False)}")
        print(f"  VIDEO_STREAM_AVAILABLE: {result.get('VIDEO_STREAM_AVAILABLE', False)}")
        print(f"  QUIZVIEWER_AVAILABLE: {result.get('QUIZVIEWER_AVAILABLE', False)}")
        print("=" * 50 + "\n")

        step(100, "Loading complete!", key=None)
        self.finished.emit(result)


# ============================================================
# Floating Widgets
# ============================================================
class FloatingWidget(QWidget):
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.config = config
        self.pinned = False
        self.drag_position = None
        self._effects = []

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Popup)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.container = QFrame(self)
        self.container.setObjectName("container")
        self.container.setStyleSheet("""
            QFrame#container {
                background: rgba(255,255,255,0.95);
                border: 0.5px solid rgba(0,0,0,0.1);
                border-radius: 14px;
                backdrop-filter: blur(20px);
            }
        """)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setColor(QColor(0, 0, 0, 20))
        shadow.setOffset(0, 8)
        self.container.setGraphicsEffect(shadow)
        self._effects.append(shadow)

        self.container_layout = QVBoxLayout(self.container)
        self.container_layout.setContentsMargins(8, 8, 8, 8)
        self.container_layout.setSpacing(0)

        self.title_bar = QFrame()
        self.title_bar.setObjectName("floatingTitleBar")
        self.title_bar.setFixedHeight(32)
        self.title_bar.setStyleSheet("""
            QFrame#floatingTitleBar {
                background-color: transparent;
                border-bottom: 1px solid rgba(0,0,0,0.1);
            }
        """)
        title_layout = QHBoxLayout(self.title_bar)
        title_layout.setContentsMargins(8, 0, 8, 0)
        self.title_label = QLabel()
        self.title_label.setStyleSheet("font-weight: 500; font-size: 13px; color: #1d1d1f;")
        self.title_label.setAttribute(Qt.WA_TransparentForMouseEvents)
        title_layout.addWidget(self.title_label)
        title_layout.addStretch()
        self.pin_button = QPushButton()
        self.pin_button.setFixedSize(24, 24)
        self.pin_button.setCursor(Qt.PointingHandCursor)
        self.pin_button.setCheckable(True)
        self.pin_button.setStyleSheet("""
            QPushButton { background: transparent; border: none; border-radius: 4px; }
            QPushButton:hover { background: rgba(0,0,0,0.05); }
        """)
        self.pin_button.toggled.connect(self.on_pin_toggled)
        title_layout.addWidget(self.pin_button)
        self.title_bar.hide()
        self.container_layout.addWidget(self.title_bar)

        self.content_layout = QVBoxLayout()
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.container_layout.addLayout(self.content_layout)

        self.content_widget = None
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(300)
        self.animation.setEasingCurve(QEasingCurve.OutCubic)
        self.hide()

    def enable_title_bar(self, title):
        self.title_bar.show()
        self.title_label.setText(title)
        self.update_pin_icon(False)
        self.title_bar.mousePressEvent = self.title_bar_mouse_press
        self.title_bar.mouseMoveEvent = self.title_bar_mouse_move
        self.title_bar.mouseReleaseEvent = self.title_bar_mouse_release
        self.update_size()

    def update_pin_icon(self, pinned):
        icon_name = "pin.svg" if pinned else "unpin.svg"
        icon_path = os.path.join(self.config.get('ICONS_DIR', ''), icon_name)
        if os.path.exists(icon_path):
            self.pin_button.setIcon(QIcon(icon_path))
            self.pin_button.setIconSize(QSize(16, 16))
        else:
            self.pin_button.setText("📌" if pinned else "📍")

    def on_pin_toggled(self, checked):
        self.pinned = checked
        self.update_pin_icon(checked)
        self.set_pinned_mode(checked)

    def set_pinned_mode(self, pinned):
        self.hide()
        geo = self.geometry()
        if pinned:
            self.setWindowFlags(Qt.Tool | Qt.FramelessWindowHint)
        else:
            self.setWindowFlags(Qt.Popup | Qt.FramelessWindowHint)
        self.setGeometry(geo)
        self.show()

    def is_pinned(self):
        return self.pinned

    def title_bar_mouse_press(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def title_bar_mouse_move(self, event):
        if event.buttons() == Qt.LeftButton and self.drag_position is not None:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def title_bar_mouse_release(self, event):
        self.drag_position = None

    def set_content(self, widget):
        if self.content_widget:
            self.content_layout.removeWidget(self.content_widget)
            self.content_widget.deleteLater()
        self.content_widget = widget
        self.content_layout.addWidget(widget)
        self.update_size()

    def update_size(self):
        self.container.adjustSize()
        self.setFixedSize(self.container.size())

    def show_at_position(self, global_pos):
        screen = QApplication.primaryScreen().geometry()
        x = global_pos.x() - self.width()
        y = global_pos.y()
        if y + self.height() > screen.height():
            y = screen.height() - self.height() - 20
        target_rect = QRect(x, y, self.width(), self.height())
        start_rect = QRect(global_pos.x(), global_pos.y(), 0, self.height())
        self.setGeometry(start_rect)
        self.show()
        self.animation.setStartValue(start_rect)
        self.animation.setEndValue(target_rect)
        self.animation.start()

    def hide_animated(self):
        current = self.geometry()
        end_rect = QRect(current.right(), current.y(), 0, current.height())
        self.animation.setStartValue(current)
        self.animation.setEndValue(end_rect)
        def finish_hide():
            if not self.animation or self.animation.state() != QPropertyAnimation.Running:
                self.hide()
        try:
            self.animation.finished.disconnect()
        except Exception:
            pass
        self.animation.finished.connect(finish_hide)
        self.animation.start()

    def cleanup(self):
        if hasattr(self, 'animation') and self.animation:
            self.animation.stop()
            self.animation.deleteLater()
        for effect in self._effects:
            effect.deleteLater()
        self._effects.clear()
        TimerCleanup.cleanup_all_timers(self)
        if self.content_widget:
            if hasattr(self.content_widget, 'shutdown'):
                self.content_widget.shutdown()
            elif hasattr(self.content_widget, 'close'):
                self.content_widget.close()
            self.content_widget.deleteLater()
        self.hide()
        self.deleteLater()


class StreamFloatingWidget(FloatingWidget):
    def __init__(self, config, parent=None):
        super().__init__(config, parent)
        print("📺 Creating StreamFloatingWidget...")
        if config.get('VIDEO_STREAM_AVAILABLE'):
            VideoWindow = config['VideoWindow']
            try:
                print("   Creating VideoWindow instance...")
                self.video_window = VideoWindow()
                self.video_window.setWindowFlags(Qt.Widget)
                self.video_window.setParent(self.container)
                self.video_window.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
                self.set_content(self.video_window)
                self.setFixedSize(420, 200)
                print(" StreamFloatingWidget created successfully")
            except Exception as e:
                print(f"❌ Stream error: {e}")
                import traceback
                traceback.print_exc()
                label = QLabel(f"Stream error: {e}")
                label.setAlignment(Qt.AlignCenter)
                label.setStyleSheet("color: #ff3b30; padding:20px;")
                self.set_content(label)
        else:
            print("❌ VIDEO_STREAM_AVAILABLE is False")
            label = QLabel("Stream module not available\nMake sure stream1/streamer.py exists")
            label.setAlignment(Qt.AlignCenter)
            label.setStyleSheet("color: #86868b; padding:20px;")
            self.set_content(label)

    def shutdown(self):
        if hasattr(self, 'video_window'):
            if hasattr(self.video_window, 'shutdown'):
                self.video_window.shutdown()
            elif hasattr(self.video_window, 'close'):
                self.video_window.close()
        self.cleanup()


class NotificationFloatingWidget(FloatingWidget):
    def __init__(self, config, parent=None):
        super().__init__(config, parent)
        self.panel = NotificationPanel()
        self.panel.setParent(self.container)
        self.set_content(self.panel)

    def shutdown(self):
        if self.panel:
            self.panel.cleanup()
        self.cleanup()

class NotificationPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("QFrame { background: white; border: none; border-radius: 14px; }")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 20, 16, 16)
        layout.setSpacing(12)
        
        header = QLabel("Notifications")
        header.setStyleSheet("font-size: 16px; font-weight: 600; color: #1d1d1f; padding-bottom: 8px; border-bottom: 0.5px solid rgba(255,255,255,0.3);")
        layout.addWidget(header)
        
        # Create placeholder widget for "coming soon" message
        placeholder_widget = QWidget()
        placeholder_widget.setFixedHeight(200)
        placeholder_widget.setStyleSheet("QWidget { background-color: white; border-radius: 10px; }")
        
        placeholder_layout = QVBoxLayout(placeholder_widget)
        placeholder_layout.setAlignment(Qt.AlignCenter)
        placeholder_layout.setSpacing(10)
        
        # Icon
        icon_label = QLabel("🔜")
        icon_label.setStyleSheet("font-size: 48px;")
        icon_label.setAlignment(Qt.AlignCenter)
        placeholder_layout.addWidget(icon_label)
        
        # Main "coming soon" text
        coming_soon_label = QLabel("This feature coming soon")
        coming_soon_label.setStyleSheet("font-size: 16px; font-weight: 600; color: #1d1d1f;")
        coming_soon_label.setAlignment(Qt.AlignCenter)
        placeholder_layout.addWidget(coming_soon_label)
        
        # Subtext
        subtext_label = QLabel("We're working on something amazing!")
        subtext_label.setStyleSheet("font-size: 12px; color: #86868b;")
        subtext_label.setAlignment(Qt.AlignCenter)
        placeholder_layout.addWidget(subtext_label)
        
        layout.addWidget(placeholder_widget)
        self.notification_widgets = [placeholder_widget]
        
        footer = QPushButton("Clear All")
        footer.setCursor(Qt.PointingHandCursor)
        footer.setStyleSheet("QPushButton { background: transparent; border: none; color: #0071e3; font-weight: 500; font-size: 13px; padding: 10px; margin-top: 4px; border-top: 0.5px solid rgba(255,255,255,0.3); } QPushButton:hover { color: #0077ed; background-color: rgba(0,113,227,0.05); }")
        
        # Make Clear All button show coming soon message too
        footer.clicked.connect(self.show_coming_soon)
        
        layout.addWidget(footer)
        self.setFixedSize(340, 380)
    
    def show_coming_soon(self):
        """Show a coming soon message when user interacts"""
        from PySide6.QtWidgets import QMessageBox
        msg = QMessageBox()
        msg.setWindowTitle("Coming Soon")
        msg.setText("🔜 This feature coming soon!")
        msg.setInformativeText("We're working hard to bring you this feature. Stay tuned!")
        msg.setIcon(QMessageBox.Information)
        msg.exec()

    def cleanup(self):
        for widget in self.notification_widgets:
            widget.deleteLater()
        self.notification_widgets.clear()

# ============================================================
# Tab content widgets (module pages) – WITH TRANSPARENT BACKGROUNDS
# ============================================================
class PlaceholderPage(QWidget):
    def __init__(self, title, message="This module is not available yet.", icon="📄", parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(24)
        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 80px; color: rgba(255,255,255,0.8); background: transparent;")
        layout.addWidget(icon_label)
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 28px; font-weight: 600; color: white; letter-spacing: -0.5px; background: transparent;")
        layout.addWidget(title_label)
        message_label = QLabel(message)
        message_label.setStyleSheet("font-size: 15px; color: rgba(255,255,255,0.7); padding: 10px 30px; background: transparent;")
        message_label.setWordWrap(True)
        message_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(message_label)
        badge = QFrame()
        badge.setFixedSize(120, 32)
        badge.setStyleSheet("QFrame { background: rgba(255,255,255,0.2); border-radius: 16px; }")
        badge_layout = QHBoxLayout(badge)
        badge_label = QLabel("🚧 Coming Soon")
        badge_label.setStyleSheet("color: rgba(255,255,255,0.8); font-size: 13px; font-weight: 500; background: transparent;")
        badge_layout.addWidget(badge_label)
        layout.addWidget(badge)


class WhiteboardPage(QWidget):
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        if config.get('WHITEBOARD_AVAILABLE'):
            try:
                WhiteboardApp = config['WhiteboardApp']
                self.whiteboard_app = WhiteboardApp(self)
                self.whiteboard_app.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
                if hasattr(self.whiteboard_app, 'setStyleSheet'):
                    self.whiteboard_app.setStyleSheet("background: transparent;")
                layout.addWidget(self.whiteboard_app)
            except Exception as e:
                layout.addWidget(QLabel(f"Whiteboard error: {e}"))
        else:
            layout.addWidget(PlaceholderPage("Whiteboard", "Collaborative whiteboard.", "🎨"))

    def shutdown(self):
        if hasattr(self, 'whiteboard_app') and self.whiteboard_app:
            if hasattr(self.whiteboard_app, 'shutdown'):
                self.whiteboard_app.shutdown()
            elif hasattr(self.whiteboard_app, 'close'):
                self.whiteboard_app.close()
            self.whiteboard_app = None

    def toggle_language(self):
        # Whiteboard has its own language handling if needed; currently no toggle needed.
        pass

class QuizPage(QWidget):
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")
        
        # Wrap in a scroll area to handle scrolling
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background: rgba(255,255,255,0.1);
                width: 10px;
                border-radius: 5px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255,255,255,0.3);
                border-radius: 5px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background: rgba(255,255,255,0.5);
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
                background: transparent;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.scroll_area)
        
        # Container widget inside scroll area
        self.container = QWidget()
        self.container.setStyleSheet("background: transparent;")
        container_layout = QVBoxLayout(self.container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        
        if config.get('QUIZ_AVAILABLE'):
            try:
                QuizApp = config['QuizApp']
                self.quiz_app = QuizApp()
                self.quiz_app.setParent(self.container)
                self.quiz_app.setWindowFlags(Qt.Widget)  # Make it a widget, not a window
                self.quiz_app.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
                if hasattr(self.quiz_app, 'setStyleSheet'):
                    self.quiz_app.setStyleSheet("""
                        background: transparent;
                        QMainWindow { background: transparent; }
                        QWidget { background: transparent; }
                    """)
                
                # --- FIX: Make overlay widgets transparent for mouse events ---
                # This allows scroll events to reach the underlying scroll areas.
                if hasattr(self.quiz_app, 'menu_container'):
                    self.quiz_app.menu_container.setAttribute(Qt.WA_TransparentForMouseEvents, True)
                    # Also, if there are any child widgets that might block, we can set them too.
                    # But the menu_container is the main blocker.
                
                container_layout.addWidget(self.quiz_app)
            except Exception as e:
                container_layout.addWidget(QLabel(f"Quiz error: {e}"))
        else:
            container_layout.addWidget(PlaceholderPage("Quiz", "Create and manage quizzes.", "📝"))
        
        self.scroll_area.setWidget(self.container)

    def shutdown(self):
        if hasattr(self, 'quiz_app'):
            if hasattr(self.quiz_app, 'shutdown'):
                self.quiz_app.shutdown()
            elif hasattr(self.quiz_app, 'close'):
                self.quiz_app.close()
            self.quiz_app = None

    def toggle_language(self):
        if hasattr(self, 'quiz_app') and self.quiz_app:
            if hasattr(self.quiz_app, 'toggle_language'):
                self.quiz_app.toggle_language()

class PollPage(QWidget):
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        if config.get('POLL_AVAILABLE'):
            try:
                PollApp = config['PollApp']
                self.poll_app = PollApp()
                self.poll_app.setParent(self)
                self.poll_app.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
                if hasattr(self.poll_app, 'setStyleSheet'):
                    self.poll_app.setStyleSheet("background: transparent;")
                layout.addWidget(self.poll_app)
            except Exception as e:
                layout.addWidget(QLabel(f"Poll error: {e}"))
        else:
            layout.addWidget(PlaceholderPage("Poll", "Real‑time student understanding.", "📊"))

    def shutdown(self):
        if self.poll_app:
            if hasattr(self.poll_app, 'close'):
                self.poll_app.close()
            self.poll_app = None

    def toggle_language(self):
        if hasattr(self, 'poll_app') and self.poll_app:
            if hasattr(self.poll_app, 'toggle_language'):
                self.poll_app.toggle_language()


class AiDashboardPage(QWidget):
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        ai_available = config.get('AI_DASHBOARD_AVAILABLE', False)
        print(f"🔍 AiDashboardPage - AI_DASHBOARD_AVAILABLE: {ai_available}")
        
        if ai_available:
            try:
                AiDashboard = config['AiDashboard']
                print(f" Creating AiDashboard widget")
                self.aidash = AiDashboard()
                self.aidash.setParent(self)
                self.aidash.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
                if hasattr(self.aidash, 'setStyleSheet'):
                    self.aidash.setStyleSheet("background: transparent;")
                layout.addWidget(self.aidash)
                print(" AiDashboardPage loaded successfully")
            except Exception as e:
                print(f"❌ AiDashboardPage error: {e}")
                import traceback
                traceback.print_exc()
                layout.addWidget(QLabel(f"AI Dashboard error: {e}"))
        else:
            print("⚠️ AI_DASHBOARD_AVAILABLE is False, showing placeholder")
            layout.addWidget(PlaceholderPage("AI Dashboard", "Attention & noise monitoring.", "🤖"))

    def shutdown(self):
        if hasattr(self, 'aidash') and self.aidash:
            if hasattr(self.aidash, 'close'):
                self.aidash.close()
            self.aidash = None

    def toggle_language(self):
        if hasattr(self, 'aidash') and self.aidash:
            if hasattr(self.aidash, 'toggle_language'):
                self.aidash.toggle_language()


class FeedbackPage(QWidget):
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        if config.get('FEEDBACK_AVAILABLE'):
            try:
                from feedback.feedback import FeedbackForm, RecentFeedbackPanel, OrbBackground
                container = QWidget()
                container.setAttribute(Qt.WA_StyledBackground, True)
                container.setStyleSheet("background: transparent;")
                container_layout = QVBoxLayout(container)
                bg = OrbBackground(container)
                container_layout.addWidget(bg)
                feedback_form = FeedbackForm(bg)
                recent_panel = RecentFeedbackPanel(bg)
                feedback_form.feedback_submitted.connect(recent_panel.add_feedback)
                container.feedback_form = feedback_form
                container.recent_panel = recent_panel
                def resize_event(event):
                    QWidget.resizeEvent(container, event)
                    w = container.width()
                    h = container.height()
                    panel_width = recent_panel.width()
                    form_width = feedback_form.width()
                    recent_panel.setGeometry(w - panel_width, 0, panel_width, h)
                    remaining_width = w - panel_width
                    x = (remaining_width - form_width) // 2
                    y = (h - feedback_form.height()) // 2
                    feedback_form.move(x, max(20, y))
                container.resizeEvent = resize_event
                layout.addWidget(container)
                self.feedback_container = container  # store for language updates
                print(" FeedbackPage loaded successfully")
            except Exception as e:
                print(f"❌ FeedbackPage error: {e}")
                layout.addWidget(QLabel(f"Feedback error: {e}"))
        else:
            layout.addWidget(PlaceholderPage("Feedback", "Collect student feedback.", "💬"))

    def shutdown(self):
        pass

    def toggle_language(self):
        if hasattr(self, 'feedback_container') and self.feedback_container:
            if hasattr(self.feedback_container, 'update_ui_texts'):
                self.feedback_container.update_ui_texts()


class StudentManagerPage(QWidget):
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        print(f"🔍 StudentManagerPage - STUDENT_MANAGER_AVAILABLE: {config.get('STUDENT_MANAGER_AVAILABLE', False)}")
        
        if config.get('STUDENT_MANAGER_AVAILABLE') and config.get('StudentManagerWidget'):
            try:
                StudentManagerClass = config['StudentManagerWidget']
                print(f" Creating StudentManager widget")
                self.student_manager = StudentManagerClass()
                self.student_manager.setParent(self)
                self.student_manager.setWindowFlags(Qt.Widget)
                self.student_manager.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
                
                self.student_manager.setAttribute(Qt.WA_StyledBackground, True)
                self.student_manager.setStyleSheet("background: transparent;")
                
                layout.addWidget(self.student_manager)
                print(" StudentManager widget embedded successfully")
            except Exception as e:
                print(f"❌ Error embedding StudentManager: {e}")
                import traceback
                traceback.print_exc()
                layout.addWidget(QLabel(f"StudentManager error: {str(e)}"))
        else:
            print("❌ StudentManager not available, showing placeholder")
            layout.addWidget(PlaceholderPage("Student Manager", "Manage students in your classroom.", "👥"))

    def shutdown(self):
        if hasattr(self, 'student_manager') and self.student_manager:
            if hasattr(self.student_manager, 'close'):
                self.student_manager.close()
            self.student_manager = None

    def toggle_language(self):
        if hasattr(self, 'student_manager') and self.student_manager:
            if hasattr(self.student_manager, 'toggle_language'):
                self.student_manager.toggle_language()


# ============ NEW: QuizViewer Page ============
class QuizViewerPage(QWidget):
    """Page that embeds the QuizViewer MainWindow as a widget."""
    
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        quizviewer_available = config.get('QUIZVIEWER_AVAILABLE', False)
        print(f"🔍 QuizViewerPage - QUIZVIEWER_AVAILABLE: {quizviewer_available}")
        
        if quizviewer_available and config.get('QuizViewerMainWindow'):
            try:
                MainWindowClass = config['QuizViewerMainWindow']
                print(f" Creating QuizViewer widget")
                
                # Create the main window as a widget
                self.quizviewer = MainWindowClass()
                self.quizviewer.setParent(self)
                self.quizviewer.setWindowFlags(Qt.Widget)  # Make it a widget, not a window
                self.quizviewer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
                
                # Set transparent background
                self.quizviewer.setAttribute(Qt.WA_StyledBackground, True)
                self.quizviewer.setStyleSheet("background: transparent;")
                
                layout.addWidget(self.quizviewer)
                print("✅ QuizViewer embedded successfully")
            except Exception as e:
                print(f"❌ Error embedding QuizViewer: {e}")
                import traceback
                traceback.print_exc()
                layout.addWidget(QLabel(f"QuizViewer error: {str(e)}"))
        else:
            print("❌ QuizViewer not available, showing placeholder")
            layout.addWidget(PlaceholderPage(
                "Quiz Viewer", 
                "3D student behavior visualization.\nRequires quizviewer/quizviewer.py",
                "👁️"
            ))
    
    def shutdown(self):
        """Shutdown the QuizViewer and clean up resources."""
        if hasattr(self, 'quizviewer') and self.quizviewer:
            if hasattr(self.quizviewer, 'close'):
                self.quizviewer.close()
            elif hasattr(self.quizviewer, 'cleanup'):
                self.quizviewer.cleanup()
            self.quizviewer = None

    def toggle_language(self):
        if hasattr(self, 'quizviewer') and self.quizviewer:
            if hasattr(self.quizviewer, 'toggle_language'):
                self.quizviewer.toggle_language()
# ============ END NEW ============


class AccountIntegrationWidget(QWidget):
    login_successful = Signal()
    logout_requested = Signal()
    
    # Add a language tracking attribute
    current_language = 'en'

    def __init__(self, parent=None, config=None):
        super().__init__(parent)
        debug_log("🔧 AccountIntegrationWidget.__init__() called")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")
        self.config = config or {}
        self.thread_pool = QThreadPool()
        self.thread_pool.setMaxThreadCount(2)
        self.stacked_widget = QStackedWidget()
        self.login_window = None
        self.registration_form = None
        self.dashboard_window = None

        self.stacked_widget.setStyleSheet("background: transparent;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.stacked_widget)

        debug_log(f"  ACCOUNT_AVAILABLE from config: {self.config.get('ACCOUNT_AVAILABLE', False)}")
        if self.config.get('ACCOUNT_AVAILABLE'):
            debug_log("  Account available, scheduling auto-login check")
            QTimer.singleShot(100, self.check_auto_login)
        else:
            debug_log("  Account NOT available, showing error")
            self.show_error("Account system not available")
        
        # Store the current language from parent if available
        if parent and hasattr(parent, 'current_language'):
            self.current_language = parent.current_language

    def show_error(self, message):
        debug_log(f"  show_error: {message}")
        error_widget = QWidget()
        error_widget.setAttribute(Qt.WA_StyledBackground, True)
        error_widget.setStyleSheet("background: transparent;")
        error_layout = QVBoxLayout(error_widget)
        error_layout.setAlignment(Qt.AlignCenter)
        error_label = QLabel(f"⚠️ {message}")
        error_label.setStyleSheet("font-size: 16px; color: #ff3b30; background-color: rgba(255, 242, 240, 0.9); border: 0.5px solid #ffcdc9; border-radius: 12px; padding: 20px;")
        error_layout.addWidget(error_label)
        self.stacked_widget.addWidget(error_widget)
        self.stacked_widget.setCurrentWidget(error_widget)

    def check_auto_login(self):
        debug_log("🔍 check_auto_login() called")
        if not self.config.get('ACCOUNT_AVAILABLE'):
            debug_log("  ACCOUNT_AVAILABLE is False, showing login")
            self.show_login()
            return
        AccountTokenManager = self.config.get('AccountTokenManager')
        account_config = self.config.get('account_config')
        ACCOUNT_DIR = self.config.get('ACCOUNT_DIR')
        debug_log(f"  ACCOUNT_DIR = {ACCOUNT_DIR}")
        token_txt_path = os.path.join(ACCOUNT_DIR, "token.txt") if ACCOUNT_DIR else None
        debug_log(f"  token_txt_path = {token_txt_path}")
        if token_txt_path and os.path.exists(token_txt_path):
            try:
                with open(token_txt_path, 'r', encoding='utf-8') as f:
                    access_token = f.read().strip()
                if access_token:
                    debug_log("  token.txt found, validating...")
                    self.show_loading_screen()
                    if account_config:
                        account_config.CURRENT_TOKEN = access_token
                        debug_log("  Set account_config.CURRENT_TOKEN")
                    self.validate_token_and_login(access_token, from_txt=True)
                    return
            except Exception as e:
                debug_log(f"  Failed to read token.txt: {e}")
        if AccountTokenManager:
            token_data = AccountTokenManager.load_tokens()
            debug_log(f"  TokenManager.load_tokens() returned {bool(token_data)}")
            if token_data:
                debug_log("  Found saved tokens, attempting auto-login...")
                self.show_loading_screen()
                user_id = token_data.get("user_id")
                access_token = token_data.get("access_token")
                refresh_token = token_data.get("refresh_token")
                user_data = token_data.get("user_data")
                if account_config:
                    account_config.CURRENT_USER_ID = user_id
                    account_config.CURRENT_TOKEN = access_token
                    account_config.CURRENT_REFRESH_TOKEN = refresh_token
                    account_config.CURRENT_USER_DATA = user_data
                    debug_log("  Updated account_config with saved tokens")
                self.validate_token_and_login(access_token)
                return
        debug_log("  No saved tokens, showing login")
        self.show_login()

    def show_loading_screen(self):
        debug_log("  show_loading_screen()")
        loading_widget = QWidget()
        loading_widget.setAttribute(Qt.WA_StyledBackground, True)
        loading_widget.setStyleSheet("background: transparent;")
        loading_layout = QVBoxLayout(loading_widget)
        loading_layout.setAlignment(Qt.AlignCenter)
        loading_label = QLabel("🔐 Checking authentication...")
        loading_label.setStyleSheet("font-size: 18px; font-weight: 500; color: #0071e3; margin-bottom: 20px; background: transparent;")
        progress = QProgressBar()
        progress.setRange(0, 0)
        progress.setFixedWidth(300)
        progress.setStyleSheet("QProgressBar { border: 0.5px solid #e9e9ed; border-radius: 4px; height: 4px; background: rgba(0,0,0,0.1); } QProgressBar::chunk { background-color: #0071e3; border-radius: 4px; }")
        loading_layout.addWidget(loading_label)
        loading_layout.addWidget(progress)
        self.stacked_widget.addWidget(loading_widget)
        self.stacked_widget.setCurrentWidget(loading_widget)

    def validate_token_and_login(self, token, from_txt=False):
        debug_log(f"🔍 validate_token_and_login() called, from_txt={from_txt}")
        account_config = self.config.get('account_config')
        ApiWorker = self.config.get('ApiWorker')
        AccountTokenManager = self.config.get('AccountTokenManager')
        api_base_url = getattr(account_config, 'API_BASE_URL', None) or config.API_BASE_URL
        debug_log(f"  api_base_url = {api_base_url}")

        def validate():
            try:
                headers = {"Authorization": f"Bearer {token}"}
                response = requests.get(f"{api_base_url}/api/token/validate", headers=headers, timeout=5)
                debug_log(f"  Token validation response status: {response.status_code}")
                return response
            except Exception as e:
                debug_log(f"  Token validation error: {e}")
                return None

        def on_response(response):
            debug_log("  on_response called")
            # Remove loading screen
            for i in range(self.stacked_widget.count()):
                w = self.stacked_widget.widget(i)
                if w and hasattr(w, 'layout') and w.layout():
                    item = w.layout().itemAt(0)
                    if item and item.widget() and isinstance(item.widget(), QLabel) and "Checking authentication" in item.widget().text():
                        self.stacked_widget.removeWidget(w)
                        w.deleteLater()
                        break
            if response and response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    debug_log("  Token validated successfully")
                    user_data = data.get("data", {})
                    if from_txt:
                        user_id = user_data.get("id")
                        if account_config:
                            account_config.CURRENT_USER_ID = user_id
                            debug_log(f"  Set CURRENT_USER_ID = {user_id}")
                        if AccountTokenManager:
                            AccountTokenManager.save_tokens(user_id=user_id, access_token=token, refresh_token=None, expires_in=86400, user_data=user_data)
                            debug_log("  Saved tokens from txt")
                    if self.config.get('TOKEN_MANAGER_AVAILABLE'):
                        username = user_data.get("username") or user_data.get("display_name") or user_data.get("email", "").split('@')[0]
                        set_token = self.config['set_token']
                        set_token(token=token, user_data=user_data, username=username)
                        debug_log(f"  Set token manager with username {username}")
                        try:
                            sync_token_with_server = self.config['sync_token_with_server']
                            sync_token_with_server(api_base_url)
                            debug_log("  Synced token with server")
                        except Exception as e:
                            debug_log(f"  Could not sync token: {e}")
                    self.show_dashboard()
                    return
            debug_log("  Token validation failed")
            if AccountTokenManager:
                AccountTokenManager.clear_tokens()
                debug_log("  Cleared tokens")
            if account_config:
                account_config.CURRENT_USER_ID = None
                account_config.CURRENT_TOKEN = None
                account_config.CURRENT_REFRESH_TOKEN = None
                account_config.CURRENT_USER_DATA = None
                debug_log("  Cleared account_config")
            if self.config.get('TOKEN_MANAGER_AVAILABLE'):
                clear_token = self.config['clear_token']
                clear_token()
                debug_log("  Cleared token manager")
            self.show_login()

        if not ApiWorker:
            debug_log("  ApiWorker is None, showing login")
            self.show_login()
            return
        worker = ApiWorker(validate)
        worker.signals.result.connect(on_response)
        worker.signals.error.connect(lambda e: on_response(None))
        self.thread_pool.start(worker)
        debug_log("  Started validation worker")

    def show_login(self):
        debug_log("  show_login() called")
        if not self.config.get('ACCOUNT_AVAILABLE') or not self.config.get('LoginWindow'):
            debug_log("  Account or LoginWindow not available, showing error")
            self.show_error("Login not available")
            return
        if self.login_window is None:
            LoginWindow = self.config['LoginWindow']
            self.login_window = LoginWindow(self)
            # Set language on login window if it has the attribute
            if hasattr(self.login_window, 'current_language'):
                self.login_window.current_language = self.current_language
                if hasattr(self.login_window, 'update_all_texts'):
                    self.login_window.update_all_texts()
            self.stacked_widget.addWidget(self.login_window)
            debug_log("  Created LoginWindow instance")
        self.stacked_widget.setCurrentWidget(self.login_window)
        debug_log("  Switched to login widget")

    def show_registration(self):
        debug_log("  show_registration() called")
        if not self.config.get('ACCOUNT_AVAILABLE') or not self.config.get('MultiStepFormWindow'):
            return
        sound_manager = self.config.get('sound_manager')
        if sound_manager:
            sound_manager.play_click()
        if self.registration_form is None:
            MultiStepFormWindow = self.config['MultiStepFormWindow']
            self.registration_form = MultiStepFormWindow(self)
            # Set language on registration form if it has the attribute
            if hasattr(self.registration_form, 'current_language'):
                self.registration_form.current_language = self.current_language
                if hasattr(self.registration_form, 'update_all_texts'):
                    self.registration_form.update_all_texts()
            self.stacked_widget.addWidget(self.registration_form)
            debug_log("  Created MultiStepFormWindow instance")
        self.stacked_widget.setCurrentWidget(self.registration_form)
        if hasattr(self.registration_form, 'reset_form'):
            self.registration_form.reset_form()
            debug_log("  Reset registration form")

    def show_dashboard(self):
        debug_log("  show_dashboard() called")
        if not self.config.get('ACCOUNT_AVAILABLE') or not self.config.get('ModernAccountPage'):
            debug_log("  Account or ModernAccountPage not available, showing error")
            self.show_error("Dashboard not available")
            return
        sound_manager = self.config.get('sound_manager')
        if sound_manager:
            sound_manager.play_success()
        try:
            from config import config as page_config
            account_cfg = self.config.get('account_config')
            if account_cfg:
                page_config.CURRENT_USER_ID = account_cfg.CURRENT_USER_ID
                page_config.CURRENT_TOKEN = account_cfg.CURRENT_TOKEN
                page_config.CURRENT_USER_DATA = account_cfg.CURRENT_USER_DATA
                debug_log("  Updated page config")
        except Exception as e:
            debug_log(f"  Could not import page config: {e}")
        if self.dashboard_window is None:
            ModernAccountPage = self.config['ModernAccountPage']
            self.dashboard_window = ModernAccountPage(self)
            
            # 🔧 CRITICAL FIX: Set the language on the dashboard window
            if hasattr(self.dashboard_window, 'current_language'):
                self.dashboard_window.current_language = self.current_language
                if hasattr(self.dashboard_window, 'update_all_texts'):
                    self.dashboard_window.update_all_texts()
                    debug_log(f"  Synced language to dashboard: {self.current_language}")
            
            self.dashboard_window.setAttribute(Qt.WA_StyledBackground, True)
            self.dashboard_window.setStyleSheet("background: transparent;")
            
            if hasattr(self.dashboard_window, 'logoutRequested'):
                self.dashboard_window.logoutRequested.connect(self.on_logout)
            self.stacked_widget.addWidget(self.dashboard_window)
            debug_log("  Created ModernAccountPage instance")
        self.stacked_widget.setCurrentWidget(self.dashboard_window)
        debug_log("  Switched to dashboard")

    def on_login_success(self, user_data, tokens):
        debug_log("  on_login_success() called")
        if not self.config.get('ACCOUNT_AVAILABLE'):
            return
        
        AccountTokenManager = self.config.get('AccountTokenManager')
        account_config = self.config.get('account_config')
        ACCOUNT_DIR = self.config.get('ACCOUNT_DIR')
        
        user_id = user_data.get("id")
        access_token = tokens.get("access_token")
        refresh_token = tokens.get("refresh_token")
        expires_in = tokens.get("expires_in", 86400)
        
        if AccountTokenManager:
            AccountTokenManager.save_tokens(user_id, access_token, refresh_token, expires_in, user_data)
            debug_log("  Saved tokens via AccountTokenManager")
        if ACCOUNT_DIR:
            token_txt_path = os.path.join(ACCOUNT_DIR, "token.txt")
            try:
                with open(token_txt_path, 'w', encoding='utf-8') as f:
                    f.write(access_token)
                debug_log(f"  Saved token to {token_txt_path}")
            except Exception as e:
                debug_log(f"  Failed to write token.txt: {e}")
        if account_config:
            account_config.CURRENT_USER_ID = user_id
            account_config.CURRENT_TOKEN = access_token
            account_config.CURRENT_REFRESH_TOKEN = refresh_token
            account_config.CURRENT_USER_DATA = user_data
            debug_log("  Updated account_config")
        if self.config.get('TOKEN_MANAGER_AVAILABLE'):
            username = user_data.get("username") or user_data.get("display_name") or user_data.get("email", "").split('@')[0]
            set_token = self.config['set_token']
            set_token(token=access_token, user_data=user_data, username=username)
            debug_log("  Set token manager")
        self.show_dashboard()
        self.login_successful.emit()
        debug_log("  Login successful, emitted signal")

    def on_registration_success(self, user_data, tokens):
        debug_log("  on_registration_success() called")
        self.on_login_success(user_data, tokens)

    def on_logout(self):
        debug_log("  on_logout() called")
        AccountTokenManager = self.config.get('AccountTokenManager')
        account_config = self.config.get('account_config')
        ACCOUNT_DIR = self.config.get('ACCOUNT_DIR')
        if AccountTokenManager:
            AccountTokenManager.clear_tokens()
            debug_log("  Cleared AccountTokenManager")
        if ACCOUNT_DIR:
            token_txt_path = os.path.join(ACCOUNT_DIR, "token.txt")
            try:
                if os.path.exists(token_txt_path):
                    os.remove(token_txt_path)
                    debug_log(f"  Removed {token_txt_path}")
            except Exception as e:
                debug_log(f"  Failed to remove token.txt: {e}")
        if account_config:
            account_config.CURRENT_USER_ID = None
            account_config.CURRENT_TOKEN = None
            account_config.CURRENT_REFRESH_TOKEN = None
            account_config.CURRENT_USER_DATA = None
            debug_log("  Cleared account_config")
        if self.config.get('TOKEN_MANAGER_AVAILABLE'):
            clear_token = self.config['clear_token']
            clear_token()
            debug_log("  Cleared token manager")
        if self.dashboard_window:
            self.stacked_widget.removeWidget(self.dashboard_window)
            self.dashboard_window.deleteLater()
            self.dashboard_window = None
            debug_log("  Removed dashboard window")
        self.logout_requested.emit()
        self.show_login()
        debug_log("  Logout complete, showing login")

    def shutdown(self):
        debug_log("  AccountIntegrationWidget.shutdown()")
        if self.thread_pool:
            self.thread_pool.clear()
            self.thread_pool.waitForDone(3000)
        if self.dashboard_window and hasattr(self.dashboard_window, 'close'):
            self.dashboard_window.close()
        if self.registration_form and hasattr(self.registration_form, 'close'):
            self.registration_form.close()
        if self.login_window and hasattr(self.login_window, 'close'):
            self.login_window.close()
        self.dashboard_window = None
        self.registration_form = None
        self.login_window = None
        debug_log("  AccountIntegrationWidget shut down")

    def toggle_language(self):
        """Propagate language toggle to all child widgets (login, registration, dashboard)."""
        debug_log("  AccountIntegrationWidget.toggle_language() called")
        print("🔤 AccountIntegrationWidget.toggle_language() called!")
        
        # Toggle the language
        self.current_language = 'ko' if self.current_language == 'en' else 'en'
        
        # 1. Update the currently visible stacked widget
        current = self.stacked_widget.currentWidget()
        if current and hasattr(current, 'toggle_language'):
            try:
                current.toggle_language()
                debug_log("  Toggled language on current stacked widget")
            except Exception as e:
                debug_log(f"  Error toggling current widget: {e}")
        
        # 2. 🔧 FIX: Update the dashboard window if it exists (even if not visible)
        if hasattr(self, 'dashboard_window') and self.dashboard_window:
            if hasattr(self.dashboard_window, 'toggle_language'):
                try:
                    self.dashboard_window.toggle_language()
                    debug_log("  Toggled language on dashboard window")
                    print("✅ Dashboard language toggled via AccountIntegrationWidget")
                except Exception as e:
                    debug_log(f"  Error toggling dashboard: {e}")
            else:
                # Fallback: directly set language and update
                if hasattr(self.dashboard_window, 'current_language'):
                    self.dashboard_window.current_language = self.current_language
                    if hasattr(self.dashboard_window, 'update_all_texts'):
                        try:
                            self.dashboard_window.update_all_texts()
                            debug_log("  Updated dashboard texts directly")
                            print("✅ Dashboard texts updated directly via AccountIntegrationWidget")
                        except Exception as e:
                            debug_log(f"  Error updating dashboard texts: {e}")
        
        # 3. Also update login and registration windows if they exist
        for widget_name, widget in [("login", self.login_window), 
                                    ("registration", self.registration_form)]:
            if widget and hasattr(widget, 'toggle_language'):
                try:
                    widget.toggle_language()
                    debug_log(f"  Toggled language on {widget_name} window")
                except Exception as e:
                    debug_log(f"  Error toggling {widget_name}: {e}")
            elif widget and hasattr(widget, 'current_language'):
                widget.current_language = self.current_language
                if hasattr(widget, 'update_all_texts'):
                    try:
                        widget.update_all_texts()
                        debug_log(f"  Updated {widget_name} texts directly")
                    except Exception as e:
                        debug_log(f"  Error updating {widget_name} texts: {e}")


# ============================================================
# Mini EyesAI Widget for Bottom Dock
# ============================================================
class MiniGraphWidget(QWidget):
    """Mini graph for the compact EyesAI widget."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.data = []
        self.setStyleSheet("background: transparent;")
        self.setMinimumHeight(35)
    
    def set_data(self, data):
        self.data = data[-30:] if data else []
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        if len(self.data) < 2:
            painter.setPen(QPen(QColor(94, 103, 118, 100), 1))
            painter.setFont(QFont("Segoe UI", 8))
            painter.drawText(self.rect(), Qt.AlignCenter, "Waiting for data...")
            return
        
        # Draw the graph
        min_val = min(self.data)
        max_val = max(self.data)
        val_range = max_val - min_val if max_val > min_val else 1
        
        padding = 4
        height = self.height() - padding * 2
        width = self.width() - padding * 2
        
        points = []
        for i, val in enumerate(self.data):
            x = padding + (i / max(1, len(self.data) - 1)) * width
            y = padding + height - ((val - min_val) / val_range) * height
            points.append((x, y))
        
        # Draw line
        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i + 1]
            
            # Color based on value
            val = self.data[i]
            if val < 40:
                color = QColor(255, 51, 51)
            elif val < 60:
                color = QColor(255, 153, 51)
            else:
                color = QColor(51, 204, 51)
            
            painter.setPen(QPen(color, 2))
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))
        
        # Draw glow at the end
        if points:
            last_x, last_y = points[-1]
            painter.setBrush(QColor(255, 255, 255, 20))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(QPointF(last_x, last_y), 4, 4)


class MiniEyesAIWidget(QWidget):
    """A compact version of the EyesAI dashboard for the bottom dock."""
    
    def __init__(self, parent=None, config=None):
        super().__init__(parent)
        self.config = config or {}
        self.setFixedSize(180, 80)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: transparent;")
        
        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(2)
        
        # Top row: status icon + percentage
        top_row = QHBoxLayout()
        top_row.setSpacing(6)
        
        self.status_icon = QLabel("👁️")
        self.status_icon.setStyleSheet("font-size: 16px; background: transparent;")
        top_row.addWidget(self.status_icon)
        
        self.percentage_label = QLabel("--%")
        self.percentage_label.setStyleSheet("""
            font-size: 14px; 
            font-weight: 700; 
            color: #00d4ff;
            background: transparent;
        """)
        top_row.addWidget(self.percentage_label)
        
        top_row.addStretch()
        
        # Anomaly badge
        self.badge = QLabel("")
        self.badge.setStyleSheet("""
            background: rgba(255, 153, 51, 0.2);
            border-radius: 8px;
            padding: 2px 6px;
            font-size: 9px;
            font-weight: 600;
            color: #ff9933;
        """)
        self.badge.hide()
        top_row.addWidget(self.badge)
        
        layout.addLayout(top_row)
        
        # Mini graph
        self.graph = MiniGraphWidget()
        self.graph.setFixedHeight(35)
        layout.addWidget(self.graph)
        
        # Bottom row: student stats
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(8)
        
        self.student_count = QLabel("👥 0")
        self.student_count.setStyleSheet("font-size: 9px; color: #94a3b8; background: transparent;")
        bottom_row.addWidget(self.student_count)
        
        bottom_row.addStretch()
        
        self.absent_count = QLabel("🧠 0")
        self.absent_count.setStyleSheet("font-size: 9px; color: #ff9933; background: transparent;")
        bottom_row.addWidget(self.absent_count)
        
        self.low_count = QLabel("⬇️ 0")
        self.low_count.setStyleSheet("font-size: 9px; color: #ff3333; background: transparent;")
        bottom_row.addWidget(self.low_count)
        
        layout.addLayout(bottom_row)
        
        # Make the whole widget clickable to open full dashboard
        self.setCursor(Qt.PointingHandCursor)
        
        # Store connection thread reference
        self.connection_thread = None
        self.ssl_socket = None
        self.has_data = False
        self.data_points = []
        self.absent_count_val = 0
        self.low_count_val = 0
        self.student_count_val = 0
        self.current_percentage = 0.0
        
        # Auto-connect
        QTimer.singleShot(300, self.connect_to_server)
    
    def connect_to_server(self):
        """Connect to the EyesAI server using TCP/SSL."""
        try:
            # Try to import from eyesai.py
            try:
                from eyesai.eyesai import ConnectionThread, get_token, get_current_room, get_username           
            except ImportError:
                # Try importing from eyes folder
                sys.path.insert(0, os.path.join(os.path.dirname(__file__),'eyesai', 'eyesai'))
                from eyesai import ConnectionThread, get_token, get_current_room, get_username
            
            token = get_token()
            username = get_username()
            room = get_current_room()
            
            if not token or not room:
                self.set_error_state("No auth")
                return
            
            # Create connection thread
            self.connection_thread = ConnectionThread(token, room, username, "localhost", 5012)
            self.connection_thread.connected.connect(self.on_connected)
            self.connection_thread.error.connect(self.on_connection_error)
            self.connection_thread.data_processed.connect(self.update_data)
            self.connection_thread.start()
            
            self.status_icon.setText("🔄")
            self.percentage_label.setText("Connecting...")
            self.percentage_label.setStyleSheet("font-size: 11px; font-weight: 400; color: #94a3b8;")
            
        except ImportError as e:
            print(f"⚠️ MiniEyesAI import error: {e}")
            self.set_error_state("Module not found")
        except Exception as e:
            print(f"⚠️ MiniEyesAI error: {e}")
            self.set_error_state(f"Error: {str(e)[:15]}")
    
    def on_connected(self, ssl_socket):
        """Handle successful connection."""
        self.ssl_socket = ssl_socket
        self.status_icon.setText("👁️")
        self.percentage_label.setText("--%")
        self.percentage_label.setStyleSheet("font-size: 14px; font-weight: 700; color: #00d4ff;")
    
    def on_connection_error(self, error_msg):
        """Handle connection errors."""
        print(f"⚠️ MiniEyesAI connection error: {error_msg}")
        self.set_error_state("No connection")
    
    def set_error_state(self, message):
        """Show error state."""
        self.status_icon.setText("⚠️")
        self.percentage_label.setText(message)
        self.percentage_label.setStyleSheet("font-size: 9px; font-weight: 400; color: #ff3333;")
        self.has_data = False
        self.graph.set_data([])
    
    def update_data(self, data):
        """Update the mini dashboard with new data."""
        try:
            student_names = data.get("students", [])
            attention = data.get("attention_values", [])
            avg = data.get("avg_percentage", 0.0)
            absent = data.get("absent_minded", {})
            low = data.get("low_attention", {})
            
            self.student_count_val = len(student_names)
            self.absent_count_val = len(absent)
            self.low_count_val = len(low)
            self.current_percentage = avg
            
            # Update graph
            if attention:
                self.data_points.extend(attention)
                if len(self.data_points) > 30:
                    self.data_points = self.data_points[-30:]
                self.graph.set_data(self.data_points)
                self.has_data = True
            elif self.has_data:
                # Keep showing last data
                pass
            else:
                self.graph.set_data([])
            
            # Update percentage
            if avg > 0:
                self.percentage_label.setText(f"{avg:.0f}%")
                if avg < 40:
                    color = "#ff3333"
                elif avg < 60:
                    color = "#ff9933"
                else:
                    color = "#33cc33"
                self.percentage_label.setStyleSheet(f"font-size: 14px; font-weight: 700; color: {color};")
            
            # Update stats
            self.student_count.setText(f"👥 {self.student_count_val}")
            self.absent_count.setText(f"🧠 {self.absent_count_val}")
            self.low_count.setText(f"⬇️ {self.low_count_val}")
            
            # Update badge
            total = self.absent_count_val + self.low_count_val
            if total > 0:
                self.badge.setText(f"⚠️ {total}")
                self.badge.show()
            else:
                self.badge.hide()
            
            # Update status icon
            if self.absent_count_val > 0 or self.low_count_val > 0:
                self.status_icon.setText("🔴")
            else:
                self.status_icon.setText("🟢")
                
        except Exception as e:
            print(f"Error updating mini eyesai: {e}")
    
    def mousePressEvent(self, event):
        """Open the full EyesAI dashboard when clicked."""
        if event.button() == Qt.LeftButton:
            # Find the parent IntegratedDashboard
            parent = self.parent()
            while parent:
                if hasattr(parent, '_switch_to_page'):
                    # Switch to the AI Dashboard page
                    parent._switch_to_page("aidashboard")
                    break
                parent = parent.parent()
        super().mousePressEvent(event)
    
    def shutdown(self):
        """Clean up resources."""
        if self.connection_thread:
            self.connection_thread.stop()
            self.connection_thread = None
        if self.ssl_socket:
            try:
                self.ssl_socket.close()
            except:
                pass

    def toggle_language(self):
        # MiniEyesAI does not have translatable UI; no action needed.
        pass


# ============================================================
# Integrated Dashboard - Main Teacher Window using UI from Dashboard
# ============================================================
class IntegratedDashboard(Dashboard):
    """Dashboard subclass that hosts all teacher modules in a stacked widget."""
    logoutRequested = Signal()
    
    def __init__(self, config: dict):
        self.config = config
        self._module_pages = {}
        self._page_index_map = {}
        self._floating_widgets = {}
        self._current_page = None
        self.logout_requested = False
        self._is_shutting_down = False

        # Call base constructor
        super().__init__()
        
        # Disconnect the base tab handler
        try:
            self.tab_widget.tab_changed.disconnect(self.switch_tab)
        except (TypeError, RuntimeError):
            pass
        
        # Connect our custom tab handler
        self.tab_widget.tab_changed.connect(self._on_tab_changed)
        
        # CRITICAL FIX: Override the first_dock_container with our custom one
        # Save the feedback container from the base Dashboard
        self._saved_feedback = self.feedback_container
        
        # Create our custom first dock container (using the one from ui.py which has 3 tabs)
        self.custom_first_dock = FirstDockContainer()
        self.custom_first_dock.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )
        self.custom_first_dock.setStyleSheet("background: transparent;")
        
        # Replace the base container with our custom one
        # Remove the old container from the hero stack
        old_index = self.hero_stack.indexOf(self.first_dock_container)
        if old_index >= 0:
            self.hero_stack.removeWidget(self.first_dock_container)
            self.first_dock_container.deleteLater()
        
        # Add our custom container
        self.hero_stack.insertWidget(0, self.custom_first_dock)
        self.first_dock_container = self.custom_first_dock
        
        # Save references
        self._saved_first_dock = self.custom_first_dock

        # Now override the layout: we'll rebuild the hero area with our own module_stack
        self._setup_module_stack()
        self._connect_teacher_actions()
        self._override_close_button()
        self._setup_cleanup()

        # Set initial mode to company
        if hasattr(self, 'first_dock_container'):
            self.first_dock_container.set_mode("company")
            self.module_stack.setCurrentWidget(self.first_dock_container)

        print("\n" + "=" * 50)
        print("INTEGRATED DASHBOARD INITIALIZED")
        print(f"AI_DASHBOARD_AVAILABLE: {self.config.get('AI_DASHBOARD_AVAILABLE', False)}")
        print(f"FEEDBACK_AVAILABLE: {self.config.get('FEEDBACK_AVAILABLE', False)}")
        print(f"QUIZVIEWER_AVAILABLE: {self.config.get('QUIZVIEWER_AVAILABLE', False)}")
        print(f"Available pages: {list(self._page_index_map.keys())}")
        print("=" * 50 + "\n")

    def _on_tab_changed(self, mode):
        """Handle the Company/Personal/Browser tab switch."""
        print(f"🔄 Tab changed to: {mode}")
        # Update the first dock container mode
        if hasattr(self, 'first_dock_container'):
            self.first_dock_container.set_mode(mode)
        
        # Switch to the first dock page if not already there
        if self.current_dock_index != 0:
            self.switch_dock_button(0)
        else:
            # If already on the first dock, just update the view
            if hasattr(self, 'first_dock_container'):
                self.module_stack.setCurrentWidget(self.first_dock_container)

    def _setup_module_stack(self):
        # 1. Detach the containers from the base layout (so they aren't deleted)
        if hasattr(self, '_saved_first_dock') and self._saved_first_dock:
            self._saved_first_dock.setParent(None)
        if hasattr(self, '_saved_feedback') and self._saved_feedback:
            self._saved_feedback.setParent(None)

        # 2. Clear the hero layout
        for i in reversed(range(self.hero_layout.count())):
            item = self.hero_layout.itemAt(i)
            if item.widget():
                item.widget().deleteLater()

        # 3. Create our own module stack
        self.module_stack = QStackedWidget()
        self.module_stack.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.module_stack.setStyleSheet("background: transparent; border: none;")

        # 4. Add pages to the module stack
        #    Page 0: First dock container (whiteboard/PDF/Browser)
        if hasattr(self, '_saved_first_dock') and self._saved_first_dock:
            self.module_stack.addWidget(self._saved_first_dock)
            self._module_pages["first_dock"] = self._saved_first_dock
            self._page_index_map["first_dock"] = 0
            self.first_dock_container = self._saved_first_dock
            print("✅ Added first_dock container to module_stack")

        # Page 1: Quiz
        if self.config.get('QUIZ_AVAILABLE'):
            try:
                quiz_widget = QuizPage(self.config)
                quiz_widget.setAttribute(Qt.WA_StyledBackground, True)
                quiz_widget.setStyleSheet("background: transparent;")
                idx = self.module_stack.addWidget(quiz_widget)
                self._module_pages["quiz"] = quiz_widget
                self._page_index_map["quiz"] = idx
                print("✅ Added quiz page")
            except Exception as e:
                print(f"❌ Failed to add quiz: {e}")

        # Page 2: StudentManager
        if self.config.get('STUDENT_MANAGER_AVAILABLE'):
            try:
                sm_widget = StudentManagerPage(self.config)
                sm_widget.setAttribute(Qt.WA_StyledBackground, True)
                sm_widget.setStyleSheet("background: transparent;")
                idx = self.module_stack.addWidget(sm_widget)
                self._module_pages["studentmanager"] = sm_widget
                self._page_index_map["studentmanager"] = idx
                print("✅ Added studentmanager page")
            except Exception as e:
                print(f"❌ Failed to add studentmanager: {e}")

        # Page 3: Poll
        if self.config.get('POLL_AVAILABLE'):
            try:
                poll_widget = PollPage(self.config)
                poll_widget.setAttribute(Qt.WA_StyledBackground, True)
                poll_widget.setStyleSheet("background: transparent;")
                idx = self.module_stack.addWidget(poll_widget)
                self._module_pages["poll"] = poll_widget
                self._page_index_map["poll"] = idx
                print("✅ Added poll page")
            except Exception as e:
                print(f"❌ Failed to add poll: {e}")

        # Page 4: Feedback (use the saved feedback container)
        if hasattr(self, '_saved_feedback') and self._saved_feedback:
            self.module_stack.addWidget(self._saved_feedback)
            self._module_pages["feedback"] = self._saved_feedback
            self._page_index_map["feedback"] = len(self._module_pages) - 1
            self.feedback_container = self._saved_feedback
            print("✅ Added feedback container to module_stack")

        # Page 5: Account
        if self.config.get('ACCOUNT_AVAILABLE'):
            try:
                account_widget = AccountIntegrationWidget(self, self.config)
                account_widget.setAttribute(Qt.WA_StyledBackground, True)
                account_widget.setStyleSheet("background: transparent;")
                idx = self.module_stack.addWidget(account_widget)
                self._module_pages["account"] = account_widget
                self._page_index_map["account"] = idx
                print("✅ Added account page")
            except Exception as e:
                print(f"❌ Failed to add account: {e}")

        # Page 6: QuizViewer
        if self.config.get('QUIZVIEWER_AVAILABLE'):
            try:
                quizviewer_widget = QuizViewerPage(self.config)
                quizviewer_widget.setAttribute(Qt.WA_StyledBackground, True)
                quizviewer_widget.setStyleSheet("background: transparent;")
                idx = self.module_stack.addWidget(quizviewer_widget)
                self._module_pages["quizviewer"] = quizviewer_widget
                self._page_index_map["quizviewer"] = idx
                print("✅ Added quizviewer page")
            except Exception as e:
                print(f"❌ Failed to add quizviewer: {e}")

        # If no pages, add a placeholder
        if self.module_stack.count() == 0:
            placeholder = PlaceholderPage("No Modules", "No teacher modules could be loaded.")
            self.module_stack.addWidget(placeholder)

        # 5. Add the module_stack to the hero layout
        self.hero_layout.addWidget(self.module_stack)

    def switch_tab(self, tab_name):
        """Override to handle company/personal/browser switching - called from dock buttons."""
        # This is now handled by _on_tab_changed which is connected to the tab widget
        pass

    def _switch_to_page(self, page_id: str):
        """Switch to a page in the module_stack."""
        if self._is_shutting_down:
            return
        if page_id not in self._page_index_map:
            print(f"⚠️ Page '{page_id}' not found. Available: {list(self._page_index_map.keys())}")
            return
        try:
            print(f" Switching to page: {page_id}")
            self.module_stack.setCurrentIndex(self._page_index_map[page_id])
            self._current_page = page_id
            self._update_ui_for_page(page_id)
        except RuntimeError as e:
            print(f"RuntimeError in _switch_to_page: {e}")

    def _update_ui_for_page(self, page_id: str):
        """Update dock button highlights and other UI elements."""
        if self._is_shutting_down:
            return
        try:
            # Map page_id to dock index - include quizviewer
            dock_mapping = {
                "first_dock": 0,
                "quiz": 1,
                "studentmanager": 2,
                "poll": 3,
                "feedback": 4,
                "account": 5,
                "quizviewer": 6
            }
            if page_id in dock_mapping:
                target_idx = dock_mapping[page_id]
                # Make sure we have enough dock buttons
                if target_idx < len(self.dock_buttons):
                    for idx, btn in enumerate(self.dock_buttons):
                        btn.set_active(idx == target_idx)
                    self.current_dock_index = target_idx
                else:
                    # If dock button doesn't exist, just deactivate all
                    for btn in self.dock_buttons:
                        btn.set_active(False)
            else:
                for btn in self.dock_buttons:
                    btn.set_active(False)
        except RuntimeError:
            pass

    def update_dock_content(self, index):
        """
        Override base method to use module_stack instead of hero_stack.
        Aidashboard removed from tabs (kept in bottom dock only).
        """
        if index == 0:
            # First dock
            if hasattr(self, 'first_dock_container'):
                self.module_stack.setCurrentWidget(self.first_dock_container)
        elif index == 4:
            # Feedback (now at index 4 after removing aidashboard)
            if hasattr(self, 'feedback_container'):
                self.module_stack.setCurrentWidget(self.feedback_container)
        else:
            # Other dock buttons map to pages: quiz=1, studentmanager=2, poll=3, account=5, quizviewer=6
            page_map = {
                1: "quiz",
                2: "studentmanager",
                3: "poll",
                5: "account",
                6: "quizviewer"
            }
            if index in page_map:
                self._switch_to_page(page_map[index])
            else:
                # Fallback: show first page
                if self.module_stack.count() > 0:
                    self.module_stack.setCurrentIndex(0)

    def _override_close_button(self):
        close_btn = self.findChild(CloseButton)
        if close_btn:
            try:
                close_btn.clicked.disconnect()
            except (RuntimeError, TypeError):
                pass
            close_btn.clicked.connect(self._secure_close)

    def _secure_close(self):
        close_application_securely("Close button clicked")


    def _connect_teacher_actions(self):
        # Connect dock buttons directly - include quizviewer
        dock_mapping = [
            "first_dock",
            "quiz",
            "studentmanager",
            "poll",
            "feedback",
            "account",
            "quizviewer"
        ]
        if hasattr(self, 'dock_buttons'):
            for idx, btn in enumerate(self.dock_buttons):
                if idx < len(dock_mapping):
                    page_id = dock_mapping[idx]
                    try:
                        btn.clicked.disconnect()
                    except (RuntimeError, TypeError):
                        pass
                    btn.clicked.connect(lambda checked=False, pid=page_id: self._switch_to_page(pid))

        # Handle notification and search buttons
        print("\n" + "=" * 60)
        print("🔍 SEARCHING FOR SEARCH BUTTON")
        print("=" * 60)
        all_icon_buttons = self.findChildren(IconButton)
        print(f"Found {len(all_icon_buttons)} IconButton(s) total")
        search_btn = None
        bell_btn = None
        top_widget = None
        for child in self.findChildren(QWidget):
            if hasattr(child, 'layout') and child.layout():
                if child.height() == 72:
                    top_widget = child
                    break
        if top_widget:
            top_icon_buttons = top_widget.findChildren(IconButton)
            print(f"Found {len(top_icon_buttons)} IconButton(s) in top bar")
            for i, btn in enumerate(top_icon_buttons):
                if i == 0:
                    bell_btn = btn
                elif i == 1:
                    search_btn = btn
        if bell_btn:
            try:
                bell_btn.clicked.disconnect()
            except (RuntimeError, TypeError):
                pass
            bell_btn.clicked.connect(self._toggle_notification_panel)
            print(" Connected bell button to notification panel")
        else:
            print("❌ Bell button not found")
        if search_btn:
            try:
                search_btn.clicked.disconnect()
            except (RuntimeError, TypeError):
                pass
            search_btn.clicked.connect(self._toggle_stream_panel)
            print(" Connected search button to stream panel")
        else:
            print("❌ Search button not found")
            for btn in all_icon_buttons:
                if btn.geometry().x() > 100 and btn.geometry().y() < 50:
                    search_btn = btn
                    try:
                        btn.clicked.disconnect()
                    except (RuntimeError, TypeError):
                        pass
                    btn.clicked.connect(self._toggle_stream_panel)
                    print(" Connected fallback button to stream panel")
                    break
        print("=" * 60 + "\n")
        
        # Connect LogoutButton from ui.py to logout handler
        from ui import LogoutButton
        logout_btn = self.findChild(LogoutButton)
        if logout_btn:
            try:
                logout_btn.clicked.disconnect()
            except (RuntimeError, TypeError):
                pass
            logout_btn.clicked.connect(self._handle_logout)
            print("✅ Connected LogoutButton to logout handler")
        else:
            print("⚠️ LogoutButton not found in UI")
    
    

    def _add_logout_button(self):
        print("\n" + "=" * 60)
        print("🔍 ADDING LOGOUT BUTTON")
        print("=" * 60)
        top_widget = None
        for child in self.findChildren(QWidget):
            if hasattr(child, 'layout') and child.layout():
                if child.height() == 72:
                    top_widget = child
                    break
        if top_widget:
            layout = top_widget.layout()
            if layout:
                logout_btn = QPushButton("🚪 Logout")
                logout_btn.setFixedSize(90, 36)
                logout_btn.setCursor(Qt.PointingHandCursor)
                logout_btn.setStyleSheet("""
                    QPushButton {
                        background-color: rgba(255, 59, 48, 0.85);
                        color: white;
                        border: none;
                        border-radius: 8px;
                        font-size: 13px;
                        font-weight: 500;
                        padding: 0 12px;
                    }
                    QPushButton:hover {
                        background-color: rgba(255, 59, 48, 1);
                    }
                    QPushButton:pressed {
                        background-color: rgba(200, 40, 30, 1);
                    }
                """)
                logout_btn.clicked.connect(self._handle_logout)
                layout.insertWidget(layout.count() - 1, logout_btn)
                print("✅ Logout button added to top bar")
        print("=" * 60 + "\n")

    def _handle_logout(self):
        reply = QMessageBox.question(
            self,
            "Logout",
            "Are you sure you want to logout?\n\nYour session will be cleared and the app will close.",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            try:
                sound_manager = self.config.get('sound_manager')
                if sound_manager:
                    sound_manager.play_logout()
            except:
                pass
            print("🧹 Cleaning up session data...")
            try:
                if self.config.get('TOKEN_MANAGER_AVAILABLE'):
                    clear_token = self.config.get('clear_token')
                    if clear_token:
                        clear_token()
                        print("   ✅ Token manager cleared")
            except Exception as e:
                print(f"   ❌ Token manager cleanup error: {e}")
            try:
                account_config = self.config.get('account_config')
                if account_config:
                    account_config.CURRENT_USER_ID = None
                    account_config.CURRENT_TOKEN = None
                    account_config.CURRENT_USER_DATA = None
                    print("   ✅ Account config cleared")
            except Exception as e:
                print(f"   ❌ Account config cleanup error: {e}")
            try:
                ACCOUNT_DIR = self.config.get('ACCOUNT_DIR')
                if ACCOUNT_DIR:
                    token_txt_path = os.path.join(ACCOUNT_DIR, "token.txt")
                    if os.path.exists(token_txt_path):
                        os.remove(token_txt_path)
                        print("   ✅ token.txt removed")
            except Exception as e:
                print(f"   ❌ token.txt cleanup error: {e}")
            try:
                AccountTokenManager = self.config.get('AccountTokenManager')
                if AccountTokenManager:
                    AccountTokenManager.clear_tokens()
                    print("   ✅ AccountTokenManager cleared")
            except Exception as e:
                print(f"   ❌ AccountTokenManager cleanup error: {e}")
            try:
                if hasattr(self, '_shutdown_modules'):
                    self._shutdown_modules()
                    print("   ✅ Modules cleaned up")
            except Exception as e:
                print(f"   ❌ Module cleanup error: {e}")
            try:
                force_close_all_websockets()
                gc.collect()
                print("   ✅ Forced cleanup completed")
            except Exception as e:
                print(f"   ❌ Forced cleanup error: {e}")
            print("✅ Cleanup complete. Closing app...")
            QTimer.singleShot(500, self._secure_close)

    def _toggle_stream_panel(self):
        print("\n🔴 _toggle_stream_panel called!")
        if self._is_shutting_down:
            return
        if not self.config.get('VIDEO_STREAM_AVAILABLE', False):
            print("❌ VIDEO_STREAM_AVAILABLE is False")
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Warning)
            msg.setWindowTitle("Stream Not Available")
            msg.setText("Video stream module is not available.\nMake sure stream1/streamer.py exists.")
            msg.exec()
            return
        if "stream_panel" not in self._floating_widgets:
            print("📺 Creating new StreamFloatingWidget...")
            self._floating_widgets["stream_panel"] = StreamFloatingWidget(self.config, self)
        panel = self._floating_widgets["stream_panel"]
        if panel and panel.isVisible():
            panel.hide_animated()
        elif panel:
            search_btn = None
            for btn in self.findChildren(IconButton):
                if btn.parent() and btn.parent().layout():
                    if btn.geometry().x() > 100:
                        search_btn = btn
                        break
            if search_btn:
                pos = search_btn.mapToGlobal(QPoint(0, search_btn.height()))
                panel.show_at_position(pos)
            else:
                screen = QApplication.primaryScreen().geometry()
                panel.show_at_position(QPoint(screen.width() - 450, 80))

    def _toggle_notification_panel(self):
        if self._is_shutting_down:
            return
        if "notif_panel" not in self._floating_widgets:
            self._floating_widgets["notif_panel"] = NotificationFloatingWidget(self.config, self)
        panel = self._floating_widgets["notif_panel"]
        if panel and panel.isVisible():
            panel.hide_animated()
        elif panel:
            bell_btn = None
            for btn in self.findChildren(IconButton):
                if btn.parent() and btn.parent().layout():
                    if btn.geometry().x() > 50:
                        bell_btn = btn
                        break
            if bell_btn:
                panel.show_at_position(bell_btn.mapToGlobal(QPoint(0, bell_btn.height())))
            else:
                panel.show()

    def _setup_cleanup(self):
        CleanupManager.register_cleanup_handler(self._shutdown_modules, "IntegratedDashboard modules")
        self.destroyed.connect(self._emergency_cleanup)

    def _shutdown_modules(self):
        if self._is_shutting_down:
            return
        self._is_shutting_down = True
        print("Shutting down all teacher modules...")
        for page_id, widget in self._module_pages.items():
            if widget and hasattr(widget, 'shutdown'):
                try:
                    widget.shutdown()
                except Exception as e:
                    print(f"Error shutting down {page_id}: {e}")
        for panel in self._floating_widgets.values():
            if panel and hasattr(panel, 'shutdown'):
                panel.shutdown()
            elif panel and hasattr(panel, 'cleanup'):
                panel.cleanup()
        TimerCleanup.cleanup_all_timers(self)
        AnimationCleanup.cleanup_animations(self)

    def _emergency_cleanup(self):
        self._shutdown_modules()

    def closeEvent(self, event):
        self._shutdown_modules()
        force_close_all_websockets()
        event.accept()

    # ============================================================
    # OVERRIDE: Create bottom dock with EyesAI embedded directly
    # ============================================================
    def create_bottom_dock(self, parent_layout):
        """Override to embed EyesAI TeacherDashboard directly in the bottom dock."""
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

        # Overview label
        overview = QLabel("Overview")
        overview.setStyleSheet("""
            color: white;
            font-size: 24px;
            font-weight: 500;
            font-family: 'Courier New', monospace;
            letter-spacing: -0.5px;
            background: transparent;
        """)
        layout.addWidget(overview)

        # Center: dock icons
        icons_container = QWidget()
        icons_container.setStyleSheet("background: transparent;")
        icons_layout = QHBoxLayout(icons_container)
        icons_layout.setSpacing(10)
        icon_paths_list = [
            self.create_grid_icon(),
            self.create_wave_icon(),
            self.create_bars_icon(),
            self.create_clock_icon(),
            self.create_star_icon(),
            self.create_email_icon(),
            self.create_chat_icon(),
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

        # Right container: JUST the EyesAI TeacherDashboard
        right_container = QWidget()
        right_container.setStyleSheet("background: transparent;")
        right_container.setFixedHeight(100)
        right_layout = QHBoxLayout(right_container)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(10)

        # 👇 Embed EyesAI TeacherDashboard directly - NO modifications
        try:
            from eyesai.eyesai import TeacherDashboard
            self.eyesai_widget = TeacherDashboard()
            self.eyesai_widget.setParent(right_container)
            self.eyesai_widget.setWindowFlags(Qt.Widget)  # Make it a widget, not a window
            self.eyesai_widget.setStyleSheet("background: transparent;")
            right_layout.addWidget(self.eyesai_widget)
            print("✅ EyesAI embedded directly in bottom dock")
        except ImportError as e:
            print(f"❌ Could not import eyesai: {e}")
            placeholder = QLabel("⚠️ EyesAI not available")
            placeholder.setStyleSheet("color: rgba(255,255,255,0.5); font-size: 12px;")
            right_layout.addWidget(placeholder)
        except Exception as e:
            print(f"❌ Error embedding EyesAI: {e}")
            placeholder = QLabel(f"⚠️ Error: {str(e)[:30]}")
            placeholder.setStyleSheet("color: rgba(255,255,255,0.5); font-size: 12px;")
            right_layout.addWidget(placeholder)

        # Logout button moved to bottom-right for IntegratedDashboard
        right_layout.addStretch()
        self.logout_btn = LogoutButton(self.logout_path)
        right_layout.addWidget(self.logout_btn, alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        layout.addWidget(right_container)

        parent_layout.addWidget(self.bottom_dock)
        self.update_bottom_dock_height()

    # ============================================================
    # OVERRIDE: toggle_language to propagate to all modules
    # ============================================================
    def toggle_language(self):
        """Override to propagate language change to all module pages and embedded widgets."""
        print("🔤 IntegratedDashboard.toggle_language() called!")
        
        # 1. Update dashboard's own UI (base class)
        super().toggle_language()

        # 2. Propagate to all module pages
        for page_id, widget in self._module_pages.items():
            if hasattr(widget, 'toggle_language'):
                try:
                    widget.toggle_language()
                    print(f"✅ Toggled language for {page_id}")
                except Exception as e:
                    print(f"❌ Error toggling language for {page_id}: {e}")
            elif hasattr(widget, 'current_language'):
                # Fallback: directly set language
                try:
                    widget.current_language = 'ko' if widget.current_language == 'en' else 'en'
                    if hasattr(widget, 'update_all_texts'):
                        widget.update_all_texts()
                        print(f"✅ Updated texts directly for {page_id}")
                except Exception as e:
                    print(f"❌ Error updating texts for {page_id}: {e}")

        # 3. Propagate to the EyesAI widget in the bottom dock
        if hasattr(self, 'eyesai_widget') and self.eyesai_widget:
            if hasattr(self.eyesai_widget, 'toggle_language'):
                try:
                    self.eyesai_widget.toggle_language()
                    print("✅ Toggled language for EyesAI")
                except Exception as e:
                    print(f"❌ Error toggling language for EyesAI: {e}")


# ============================================================
# Modern Authentication Window
# ============================================================
class ModernAuthWindow(QMainWindow):
    login_completed = Signal(dict, dict)
    login_cancelled = Signal()

    def __init__(self, config):
        super().__init__()
        self.config = config
        self._auth_successful = False
        self._updating_window = False
        self.is_maximized = False
        self.normal_geometry = None
        self.thread_pool = QThreadPool()
        self.thread_pool.setMaxThreadCount(2)
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setWindowTitle("Latigo Teacher - Authentication")
        self.setFixedSize(500, 600)
        self.center_on_screen()

        central = QWidget()
        central.setObjectName("centralWidget")
        central.setStyleSheet("QWidget#centralWidget { background-color: transparent; }")
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.title_bar = self.create_title_bar()
        layout.addWidget(self.title_bar)
        self.title_bar.hide()
        
        self.stacked = QStackedWidget()
        layout.addWidget(self.stacked)

        self.create_login_page()
        self.create_register_page()
        
        self.stacked.currentChanged.connect(self.on_page_changed)
        self.stacked.setCurrentWidget(self.login_window)

        self.apply_shadow()

    def create_title_bar(self):
        title_bar = QWidget()
        title_bar.setObjectName("titleBar")
        title_bar.setFixedHeight(40)
        title_bar.setStyleSheet("QWidget#titleBar { background-color: #f5f5f7; border-top-left-radius: 12px; border-top-right-radius: 12px; border-bottom: 1px solid #e0e0e0; }")
        layout = QHBoxLayout(title_bar)
        layout.setContentsMargins(10, 0, 10, 0)
        
        title_label = QLabel("Create New Account")
        title_label.setStyleSheet("QLabel { color: #1d1d1f; font-size: 14px; font-weight: 600; }")
        layout.addWidget(title_label)
        layout.addStretch()
        
        self.minimize_btn = QPushButton("—")
        self.minimize_btn.setFixedSize(30, 30)
        self.minimize_btn.setCursor(Qt.PointingHandCursor)
        self.minimize_btn.setStyleSheet("QPushButton { background-color: transparent; border: none; border-radius: 4px; color: #666; font-size: 16px; font-weight: bold; } QPushButton:hover { background-color: #e0e0e0; }")
        self.minimize_btn.clicked.connect(self.showMinimized)
        
        self.maximize_btn = QPushButton("□")
        self.maximize_btn.setFixedSize(30, 30)
        self.maximize_btn.setCursor(Qt.PointingHandCursor)
        self.maximize_btn.setStyleSheet("QPushButton { background-color: transparent; border: none; border-radius: 4px; color: #666; font-size: 16px; font-weight: bold; } QPushButton:hover { background-color: #e0e0e0; }")
        self.maximize_btn.clicked.connect(self.toggle_maximize)
        
        self.close_btn = QPushButton("✕")
        self.close_btn.setFixedSize(30, 30)
        self.close_btn.setCursor(Qt.PointingHandCursor)
        self.close_btn.setStyleSheet("QPushButton { background-color: transparent; border: none; border-radius: 4px; color: #666; font-size: 16px; font-weight: bold; } QPushButton:hover { background-color: #ff3b30; color: white; }")
        self.close_btn.clicked.connect(self.close)
        
        layout.addWidget(self.minimize_btn)
        layout.addWidget(self.maximize_btn)
        layout.addWidget(self.close_btn)
        
        title_bar.mousePressEvent = self.title_bar_mouse_press
        title_bar.mouseMoveEvent = self.title_bar_mouse_move
        title_bar.mouseReleaseEvent = self.title_bar_mouse_release
        return title_bar

    def title_bar_mouse_press(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def title_bar_mouse_move(self, event):
        if event.buttons() == Qt.LeftButton and hasattr(self, 'drag_position'):
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def title_bar_mouse_release(self, event):
        if hasattr(self, 'drag_position'):
            delattr(self, 'drag_position')

    def toggle_maximize(self):
        if self._updating_window:
            return
        self._updating_window = True
        if self.is_maximized:
            self.showNormal()
            if self.normal_geometry:
                self.setGeometry(self.normal_geometry)
            self.maximize_btn.setText("□")
            self.is_maximized = False
        else:
            self.normal_geometry = self.geometry()
            self.showMaximized()
            self.maximize_btn.setText("❐")
            self.is_maximized = True
        self._updating_window = False

    def on_page_changed(self, index):
        if self._updating_window:
            return
        self._updating_window = True
        current = self.stacked.currentWidget()
        if current == self.login_window:
            if self.is_maximized:
                self.showNormal()
                self.is_maximized = False
            self.title_bar.hide()
            self.setWindowFlags(Qt.FramelessWindowHint)
            self.setAttribute(Qt.WA_TranslucentBackground, True)
            self.setMinimumSize(500, 600)
            self.setMaximumSize(500, 600)
            self.resize(500, 600)
            self.apply_shadow()
        elif current == self.register_window:
            self.title_bar.show()
            self.setWindowFlags(Qt.FramelessWindowHint)
            self.setAttribute(Qt.WA_TranslucentBackground, False)
            self.setMinimumSize(800, 600)
            self.setMaximumSize(16777215, 16777215)
            self.resize(1000, 750)
            self.centralWidget().setGraphicsEffect(None)
        self.center_on_screen()
        self.show()
        self.raise_()
        self.activateWindow()
        self._updating_window = False

    def center_on_screen(self):
        screen = QApplication.primaryScreen().geometry()
        self.move((screen.width() - self.width()) // 2, (screen.height() - self.height()) // 2)

    def apply_shadow(self):
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(50)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 10)
        self.centralWidget().setGraphicsEffect(shadow)

    def create_login_page(self):
        LoginWindowClass = self.config.get('LoginWindow')
        if LoginWindowClass:
            self.login_window = LoginWindowClass(self)
            self.stacked.addWidget(self.login_window)
        else:
            self.login_window = self._fallback_page("Login not available")
            self.stacked.addWidget(self.login_window)

    def create_register_page(self):
        RegisterWindowClass = self.config.get('MultiStepFormWindow')
        if RegisterWindowClass:
            self.register_window = RegisterWindowClass(self)
            self.stacked.addWidget(self.register_window)
        else:
            self.register_window = self._fallback_page("Registration not available")
            self.stacked.addWidget(self.register_window)

    def _fallback_page(self, msg):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignCenter)
        label = QLabel(msg)
        label.setStyleSheet("color: #ff3b30; font-size: 16px;")
        layout.addWidget(label)
        return page

    def show_registration(self):
        self.stacked.setCurrentWidget(self.register_window)

    def on_login_success(self, user_data, tokens):
        self._auth_successful = True
        self.login_completed.emit(user_data, tokens)
        self.close()

    def on_registration_success(self, user_data, tokens):
        self._auth_successful = True
        self.login_completed.emit(user_data, tokens)
        self.close()

    def closeEvent(self, event):
        if not self._auth_successful:
            self.login_cancelled.emit()
        event.accept()


# ============================================================
# Main execution
# ============================================================
def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    font = QFont()
    font.setFamily("SF Pro Text, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Helvetica, Arial")
    font.setPointSize(11)
    app.setFont(font)
    QToolTip.setFont(font)

    MessageBoxInterceptor.install()

    splash = SplashWindow()
    splash.show()
    splash.set_progress(0)
    app.processEvents()

    thread = QThread()
    worker = StartupWorker()
    worker.moveToThread(thread)
    thread.started.connect(worker.run)
    worker.progress.connect(splash.set_progress)
    worker.status.connect(splash.set_loading_text)

    loading_complete = False
    loading_result = None

    def on_finished(result):
        nonlocal loading_complete, loading_result
        loading_complete = True
        loading_result = result

    worker.finished.connect(on_finished)
    thread.start()

    while not loading_complete:
        app.processEvents()
        thread.wait(100)

    thread.quit()
    thread.wait()
    result = loading_result
    splash.cleanup()
    splash.close()

    print("\n" + "=" * 50)
    print("STARTUP COMPLETE - AVAILABLE MODULES:")
    print(f"ACCOUNT_AVAILABLE: {ACCOUNT_AVAILABLE}")
    print(f"AI_DASHBOARD_AVAILABLE: {result.get('AI_DASHBOARD_AVAILABLE', False)}")
    print(f"FEEDBACK_AVAILABLE: {result.get('FEEDBACK_AVAILABLE', False)}")
    print(f"WHITEBOARD_AVAILABLE: {result.get('WHITEBOARD_AVAILABLE', False)}")
    print(f"QUIZ_AVAILABLE: {result.get('QUIZ_AVAILABLE', False)}")
    print(f"POLL_AVAILABLE: {result.get('POLL_AVAILABLE', False)}")
    print(f"STUDENT_MANAGER_AVAILABLE: {result.get('STUDENT_MANAGER_AVAILABLE', False)}")
    print(f"VIDEO_STREAM_AVAILABLE: {result.get('VIDEO_STREAM_AVAILABLE', False)}")
    print(f"QUIZVIEWER_AVAILABLE: {result.get('QUIZVIEWER_AVAILABLE', False)}")
    print("=" * 50 + "\n")

    # ============================================================
    # 👇 TOKEN VALIDATION - DIRECT REQUEST TO SERVER
    # ============================================================

    # Get token from result (loaded by StartupWorker)
    token = result.get('token')
    token_valid = False
    user_data = None

    if token:
        print(f"🔐 Validating token with server: {config.API_BASE_URL}/api/token/validate")
        
        try:
            headers = {"Authorization": f"Bearer {token}"}
            response = requests.get(
                f"{config.API_BASE_URL}/api/token/validate",
                headers=headers,
                timeout=5,
                verify=False
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    token_valid = True
                    print("✅ Token is valid")
                    
                    # Get user data from server
                    try:
                        user_response = requests.get(
                            f"{config.API_BASE_URL}/api/account",
                            headers=headers,
                            timeout=5,
                            verify=False
                        )
                        if user_response.status_code == 200:
                            user_data = user_response.json().get("data", {})
                            if user_data:
                                print(f"✅ User data loaded: {user_data.get('username')}")
                            else:
                                print("⚠️ User data not available, using default")
                    except Exception as e:
                        print(f"⚠️ Error getting user data: {e}")
                else:
                    print("❌ Token is invalid (server returned false)")
                    # Clear invalid token
                    AccountTokenManager = result.get('AccountTokenManager')
                    if AccountTokenManager:
                        AccountTokenManager.clear_tokens()
                    ACCOUNT_DIR = result.get('ACCOUNT_DIR')
                    if ACCOUNT_DIR:
                        token_txt_path = os.path.join(ACCOUNT_DIR, "token.txt")
                        if os.path.exists(token_txt_path):
                            try:
                                os.remove(token_txt_path)
                                print("✅ Removed invalid token.txt")
                            except:
                                pass
            else:
                print(f"❌ Token validation failed with status: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print("⚠️ Cannot connect to server for token validation")
        except requests.exceptions.Timeout:
            print("⚠️ Token validation timeout")
        except Exception as e:
            print(f"⚠️ Token validation error: {e}")

    # Update result with validation status
    result['token_valid'] = token_valid
    if user_data:
        result['user_data'] = user_data

    # ============================================================
    # 👇 APPLICATION FLOW BASED ON TOKEN VALIDATION
    # ============================================================

    while True:
        if result.get('token_valid'):
            print("✅ Token validated - Creating Integrated Dashboard...")
            main_window = IntegratedDashboard(result)
            loop = QEventLoop()
            
            def on_logout():
                result['token_valid'] = False
                main_window._is_shutting_down = True
                main_window.close()
                loop.quit()
                
            account_page = main_window._module_pages.get("account")
            if account_page and hasattr(account_page, 'logoutRequested'):
                account_page.logoutRequested.connect(on_logout)
            main_window.destroyed.connect(loop.quit)
            main_window.showMaximized()
            loop.exec()
            
            if not result.get('token_valid'):
                print("🔄 Token invalid after logout, restarting authentication flow...")
                continue
            else:
                print("👋 Dashboard closed normally, exiting...")
                break
        else:
            print("❌ No valid token - Showing login window...")
            auth_window = ModernAuthWindow(result)
            auth_loop = QEventLoop()
            login_success = False
            user_data = None
            tokens = None
            
            def on_success(ud, tk):
                nonlocal login_success, user_data, tokens
                login_success = True
                user_data = ud
                tokens = tk
                auth_loop.quit()
                
            def on_cancelled():
                auth_loop.quit()
                close_application_securely("Login cancelled")
                
            auth_window.login_completed.connect(on_success)
            auth_window.login_cancelled.connect(on_cancelled)
            auth_window.show()
            auth_loop.exec()
            
            if login_success:
                print("✅ Login/Registration successful!")
                result['token_valid'] = True
                result['user_data'] = user_data
                result['token'] = tokens.get('access_token')
                
                if result.get('account_config'):
                    result['account_config'].CURRENT_TOKEN = result['token']
                    result['account_config'].CURRENT_USER_ID = user_data.get('id')
                    result['account_config'].CURRENT_USER_DATA = user_data
                    
                if result.get('TOKEN_MANAGER_AVAILABLE') and result.get('set_token'):
                    try:
                        username = user_data.get("username") or user_data.get("display_name") or user_data.get("email", "").split('@')[0]
                        result['set_token'](token=result['token'], user_data=user_data, username=username)
                        # ✅ Save token to file
                        if result.get('ACCOUNT_DIR'):
                            token_path = os.path.join(result['ACCOUNT_DIR'], "token.txt")
                            with open(token_path, 'w', encoding='utf-8') as f:
                                f.write(result['token'])
                            print(f"✅ Token saved to {token_path}")
                    except Exception as e:
                        print(f"Error saving token: {e}")
                        
                # Restart application to apply new token
                restart_application()
            else:
                break

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
