# token_manager.py
"""مدير مركزي للتوكن وبيانات المستخدم - جميع الكودات الخارجية تستخدم هذا الملف"""
import os
import json
import time
import shutil
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
import requests  # لإرسال طلبات HTTP إلى الخادم

class TokenManager:
    """
    مدير مركزي للتوكن وبيانات المستخدم - يعمل كـ Singleton
    جميع أجزاء النظام تحصل على التوكن وبيانات المستخدم من هنا
    """
    _instance = None
    _token: Optional[str] = None
    _user_data: Optional[Dict[str, Any]] = None
    _username: Optional[str] = None
    _user_id: Optional[str] = None
    _current_room: Optional[str] = None
    _available_rooms: List[str] = []
    _token_file: Optional[str] = None
    _user_data_file: Optional[str] = None
    _account_dir: Optional[str] = None
    _token_expiry: Optional[datetime] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            # تحديد مسارات الملفات
            base_dir = os.path.dirname(os.path.abspath(__file__))
            cls._account_dir = os.path.join(base_dir, "account")
            cls._token_file = os.path.join(cls._account_dir, "token.txt")
            cls._user_data_file = os.path.join(cls._account_dir, "user_data.json")
            cls._load_from_files()
            cls._set_default_room()
        return cls._instance
    
    @classmethod
    def _load_from_files(cls):
        """تحميل التوكن وبيانات المستخدم من الملفات"""
        try:
            # أولاً: تحميل user_data.json (المصدر الرئيسي)
            if cls._user_data_file and os.path.exists(cls._user_data_file):
                with open(cls._user_data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    cls._user_data = data.get('user_data')
                    cls._username = data.get('username')
                    cls._user_id = data.get('user_id')
                    cls._current_room = data.get('current_room', 'room1')
                    cls._available_rooms = data.get('available_rooms', ['room1'])
                    expiry_str = data.get('token_expiry')
                    if expiry_str:
                        try:
                            cls._token_expiry = datetime.fromisoformat(expiry_str)
                        except:
                            cls._token_expiry = None
                    print(f"📄 TokenManager: Loaded user data from {cls._user_data_file}")
                    if cls._username:
                        print(f"   - Username: {cls._username}")
                    print(f"   - Current room: {cls._current_room}")
                    print(f"   - Available rooms: {cls._available_rooms}")
            
            # ثانياً: تحميل التوكن من token.txt (إذا وجد)
            if cls._token_file and os.path.exists(cls._token_file):
                with open(cls._token_file, 'r', encoding='utf-8') as f:
                    cls._token = f.read().strip()
                    print(f"📄 TokenManager: Loaded token from {cls._token_file}")
            
            # إذا وجد token.txt ولكن لا يوجد user_data.json، نحتاج لإنشاء user_data.json افتراضي
            elif cls._token and not cls._user_data:
                print("⚠️ TokenManager: Token found but no user data, creating default")
                cls._create_default_user_data()
                    
        except Exception as e:
            print(f"⚠️ TokenManager: Could not load data: {e}")
    
    @classmethod
    def _create_default_user_data(cls):
        """إنشاء بيانات مستخدم افتراضية عندما يكون هناك توكن فقط"""
        cls._username = "user"
        cls._user_id = None
        cls._current_room = 'room1'
        cls._available_rooms = ['room1']
        cls._token_expiry = datetime.now() + timedelta(hours=24)
        cls._save_to_files()
        print(" TokenManager: Created default user data with room1")
    
    @classmethod
    def _save_to_files(cls):
        """حفظ التوكن وبيانات المستخدم في الملفات"""
        try:
            # إنشاء مجلد account إذا لم يكن موجوداً
            if cls._account_dir:
                os.makedirs(cls._account_dir, exist_ok=True)
            
            # حفظ التوكن
            if cls._token_file and cls._token:
                with open(cls._token_file, 'w', encoding='utf-8') as f:
                    f.write(cls._token)
                print(f" TokenManager: Saved token to {cls._token_file}")
            
            # حفظ بيانات المستخدم (المصدر الرئيسي)
            if cls._user_data_file:
                data = {
                    'user_data': cls._user_data,
                    'username': cls._username,
                    'user_id': cls._user_id,
                    'current_room': cls._current_room,
                    'available_rooms': cls._available_rooms,
                    'token_expiry': cls._token_expiry.isoformat() if cls._token_expiry else None,
                    'saved_at': datetime.now().isoformat()
                }
                with open(cls._user_data_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                print(f" TokenManager: Saved user data to {cls._user_data_file}")
                
        except Exception as e:
            print(f"⚠️ TokenManager: Could not save data: {e}")
    
    @classmethod
    def _set_default_room(cls):
        """تعيين الغرفة الافتراضية إذا لم تكن محددة"""
        if not cls._current_room:
            cls._current_room = 'room1'
        if not cls._available_rooms:
            cls._available_rooms = ['room1']
    
    @classmethod
    def _delete_old_files(cls, keep_backup: bool = False):
        """
        حذف الملفات القديمة (يستخدم عند تغيير التوكن)
        إذا كان keep_backup = True، يتم إنشاء نسخة احتياطية قبل الحذف
        """
        try:
            backup_dir = None
            if keep_backup and cls._account_dir:
                backup_dir = os.path.join(cls._account_dir, "backups")
                os.makedirs(backup_dir, exist_ok=True)
            
            # حذف أو نقل الملفات القديمة
            for file_path in [cls._token_file, cls._user_data_file]:
                if file_path and os.path.exists(file_path):
                    if keep_backup and backup_dir:
                        # إنشاء نسخة احتياطية
                        backup_name = f"backup_{os.path.basename(file_path)}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                        backup_path = os.path.join(backup_dir, backup_name)
                        shutil.copy2(file_path, backup_path)
                        print(f" TokenManager: Created backup at {backup_path}")
                    
                    # حذف الملف الأصلي
                    os.remove(file_path)
                    print(f" TokenManager: Deleted old file {file_path}")
        except Exception as e:
            print(f"⚠️ TokenManager: Error deleting old files: {e}")
    
    @classmethod
    def set_token(cls, token: str, user_data: Dict[str, Any] = None, username: str = None):
        """
        تعيين التوكن وبيانات المستخدم - يستدعى من main9.py بعد تسجيل الدخول
        
        Args:
            token: التوكن الخاص بالمستخدم
            user_data: بيانات المستخدم كاملة (اختياري)
            username: اسم المستخدم (اختياري - يستخرج من user_data إذا لم يُمرر)
        """
        # التحقق مما إذا كان التوكن قد تغير
        old_token = cls._token
        old_user_data = cls._user_data
        
        # إذا كان هناك توكن قديم مختلف عن الجديد، نقوم بحذف الملفات القديمة (مع الاحتفاظ بنسخة احتياطية)
        if old_token and old_token != token:
            print(f"🔄 TokenManager: Token changed from {old_token[:10]}... to {token[:10]}...")
            cls._delete_old_files(keep_backup=True)
        
        cls._token = token
        cls._user_data = user_data
        
        # استخراج اسم المستخدم من البيانات إذا لم يتم تمريره
        if username:
            cls._username = username
        elif user_data:
            # محاولة استخراج اسم المستخدم من مصادر مختلفة
            cls._username = (
                user_data.get('username') or 
                user_data.get('display_name') or 
                user_data.get('first_name') or
                user_data.get('email', '').split('@')[0] or
                'user'
            )
        
        # استخراج معرف المستخدم
        if user_data:
            cls._user_id = user_data.get('id')
        
        # استخراج الغرف المنضم إليها من user_data (المصدر الرئيسي للغرف)
        if user_data and 'joined_rooms' in user_data:
            joined_rooms = user_data.get('joined_rooms', [])
            if joined_rooms and isinstance(joined_rooms, list):
                cls._available_rooms = joined_rooms
                # تعيين الغرفة الحالية كأول غرفة في القائمة
                cls._current_room = joined_rooms[0] if joined_rooms else 'room1'
                print(f" TokenManager: Set rooms from user_data: {joined_rooms}")
        
        # تعيين وقت انتهاء التوكن (افتراضي 24 ساعة)
        cls._token_expiry = datetime.now() + timedelta(hours=24)
        
        # حفظ في الملفات
        cls._save_to_files()
        print(f" TokenManager: Token set successfully for user {cls._username}")
        print(f" TokenManager: Current room: {cls._current_room}")
        print(f" TokenManager: Available rooms: {cls._available_rooms}")
    
    @classmethod
    def get_token(cls) -> Optional[str]:
        """
        الحصول على التوكن - الكودات الخارجية تستدعي هذه الدالة
        
        Returns:
            التوكن إذا كان موجوداً وصالحاً، None خلاف ذلك
        """
        # التحقق من صلاحية التوكن
        if cls._token_expiry and datetime.now() > cls._token_expiry:
            print("⚠️ TokenManager: Token expired")
            return None
        return cls._token
    
    @classmethod
    def get_user_data(cls) -> Optional[Dict[str, Any]]:
        """الحصول على بيانات المستخدم كاملة"""
        return cls._user_data
    
    @classmethod
    def get_user_id(cls) -> Optional[str]:
        """الحصول على معرف المستخدم"""
        return cls._user_id
    
    @classmethod
    def get_username(cls) -> Optional[str]:
        """الحصول على اسم المستخدم"""
        return cls._username
    
    @classmethod
    def get_current_room(cls) -> str:
        """
        الحصول على الغرفة الحالية
        
        Returns:
            اسم الغرفة الحالية (room1 افتراضياً)
        """
        # التأكد من وجود قيمة افتراضية
        if not cls._current_room:
            cls._current_room = 'room1'
        return cls._current_room
    
    @classmethod
    def set_current_room(cls, room: str):
        """
        تعيين الغرفة الحالية
        
        Args:
            room: اسم الغرفة الجديدة
        """
        if room in cls._available_rooms:
            cls._current_room = room
            cls._save_to_files()
            print(f" TokenManager: Current room set to {room}")
        else:
            print(f"⚠️ TokenManager: Room {room} not in available rooms")
            # إضافة الغرفة تلقائياً إذا لم تكن موجودة
            cls.add_room(room)
            cls._current_room = room
    
    @classmethod
    def get_available_rooms(cls) -> List[str]:
        """الحصول على قائمة الغرف المتاحة"""
        if not cls._available_rooms:
            cls._available_rooms = ['room1']
        return cls._available_rooms
    
    @classmethod
    def set_available_rooms(cls, rooms: List[str]):
        """
        تعيين قائمة الغرف المتاحة
        
        Args:
            rooms: قائمة بأسماء الغرف المتاحة
        """
        cls._available_rooms = rooms
        # التأكد من أن الغرفة الحالية موجودة في القائمة
        if cls._current_room not in rooms and rooms:
            cls._current_room = rooms[0]
        cls._save_to_files()
        print(f" TokenManager: Available rooms set to {rooms}")
    
    @classmethod
    def add_room(cls, room: str):
        """
        إضافة غرفة جديدة للقائمة
        
        Args:
            room: اسم الغرفة الجديدة
        """
        if room not in cls._available_rooms:
            cls._available_rooms.append(room)
            cls._save_to_files()
            print(f" TokenManager: Room {room} added")
    
    @classmethod
    def remove_room(cls, room: str):
        """
        إزالة غرفة من القائمة
        
        Args:
            room: اسم الغرفة المراد إزالتها
        """
        if room in cls._available_rooms and len(cls._available_rooms) > 1:
            cls._available_rooms.remove(room)
            if cls._current_room == room:
                cls._current_room = cls._available_rooms[0] if cls._available_rooms else 'room1'
            cls._save_to_files()
            print(f" TokenManager: Room {room} removed")
    
    @classmethod
    def get_auth_headers(cls) -> Dict[str, str]:
        """
        الحصول على headers المصادقة للـ API requests
        
        Returns:
            قاموس يحتوي على headers المصادقة
        """
        token = cls.get_token()
        headers = {
            'Content-Type': 'application/json'
        }
        if token:
            headers['Authorization'] = f'Bearer {token}'
        if cls.get_user_id():
            headers['X-User-ID'] = cls.get_user_id()
        if cls.get_username():
            headers['X-Username'] = cls.get_username()
        if cls.get_current_room():
            headers['X-Room'] = cls.get_current_room()
        return headers
    
    @classmethod
    def clear(cls):
        """مسح جميع البيانات - عند تسجيل الخروج"""
        cls._token = None
        cls._user_data = None
        cls._username = None
        cls._user_id = None
        cls._current_room = 'room1'
        cls._available_rooms = ['room1']
        cls._token_expiry = None
        # حذف الملفات
        try:
            if cls._token_file and os.path.exists(cls._token_file):
                os.remove(cls._token_file)
                print(f" TokenManager: Deleted {cls._token_file}")
            if cls._user_data_file and os.path.exists(cls._user_data_file):
                os.remove(cls._user_data_file)
                print(f" TokenManager: Deleted {cls._user_data_file}")
        except Exception as e:
            print(f"⚠️ TokenManager: Could not delete files: {e}")
        print(" TokenManager: All data cleared")
    
    @classmethod
    def is_authenticated(cls) -> bool:
        """
        التحقق من وجود توكن صالح
        
        Returns:
            True إذا كان هناك توكن صالح، False خلاف ذلك
        """
        token = cls.get_token()
        return token is not None and (cls._token_expiry is None or datetime.now() <= cls._token_expiry)
    
    @classmethod
    def get_token_info(cls) -> Dict[str, Any]:
        """
        الحصول على معلومات التوكن
        
        Returns:
            قاموس يحتوي على معلومات التوكن
        """
        return {
            'has_token': cls._token is not None,
            'username': cls._username,
            'user_id': cls._user_id,
            'current_room': cls._current_room,
            'available_rooms': cls._available_rooms,
            'token_expiry': cls._token_expiry.isoformat() if cls._token_expiry else None,
            'is_valid': cls.is_authenticated()
        }
    
    @classmethod
    def refresh_token(cls, new_token: str, new_expiry: datetime = None):
        """
        تحديث التوكن
        
        Args:
            new_token: التوكن الجديد
            new_expiry: وقت انتهاء التوكن الجديد (اختياري)
        """
        old_token = cls._token
        if old_token and old_token != new_token:
            cls._delete_old_files(keep_backup=True)
        
        cls._token = new_token
        if new_expiry:
            cls._token_expiry = new_expiry
        else:
            cls._token_expiry = datetime.now() + timedelta(hours=24)
        cls._save_to_files()
        print(" TokenManager: Token refreshed")
    
    @classmethod
    def update_user_data(cls, user_data: Dict[str, Any]):
        """
        تحديث بيانات المستخدم
        
        Args:
            user_data: بيانات المستخدم الجديدة
        """
        cls._user_data = user_data
        # تحديث اسم المستخدم إذا كان موجوداً في البيانات الجديدة
        if user_data:
            new_username = (
                user_data.get('username') or 
                user_data.get('display_name') or 
                user_data.get('first_name')
            )
            if new_username:
                cls._username = new_username
            
            # تحديث معرف المستخدم
            if 'id' in user_data:
                cls._user_id = user_data.get('id')
            
            # تحديث الغرف المتاحة (المصدر الرئيسي)
            if 'joined_rooms' in user_data:
                joined_rooms = user_data.get('joined_rooms', [])
                if joined_rooms and isinstance(joined_rooms, list):
                    cls._available_rooms = joined_rooms
                    # التأكد من أن الغرفة الحالية موجودة
                    if cls._current_room not in joined_rooms and joined_rooms:
                        cls._current_room = joined_rooms[0]
                    print(f" TokenManager: Updated rooms from user_data: {joined_rooms}")
        
        cls._save_to_files()
        print(" TokenManager: User data updated")
    
    @classmethod
    def get_user_setting(cls, key: str, default=None):
        """
        الحصول على إعداد محدد للمستخدم
        
        Args:
            key: مفتاح الإعداد
            default: القيمة الافتراضية إذا لم يكن الإعداد موجوداً
            
        Returns:
            قيمة الإعداد أو default
        """
        if cls._user_data:
            return cls._user_data.get(key, default)
        return default
    
    @classmethod
    def to_dict(cls) -> Dict[str, Any]:
        """
        تحويل جميع البيانات إلى قاموس
        
        Returns:
            قاموس بجميع البيانات
        """
        return {
            'token': cls._token,
            'username': cls._username,
            'user_id': cls._user_id,
            'current_room': cls._current_room,
            'available_rooms': cls._available_rooms,
            'token_expiry': cls._token_expiry.isoformat() if cls._token_expiry else None,
            'is_authenticated': cls.is_authenticated(),
            'user_data': cls._user_data
        }
    
    # ==================== دوال جديدة للمزامنة مع الخادم ====================
    
    @classmethod
    def sync_with_server(cls, api_base_url: str = "https://localhost:8443") -> bool:
        """
        مزامنة التوكن مع الخادم - تحديث قاعدة البيانات بالتوكن الحالي
        
        Args:
            api_base_url: عنوان الخادم الأساسي
            
        Returns:
            bool: نجاح العملية أم لا
        """
        if not cls._token or not cls._user_id:
            print("⚠️ TokenManager: Cannot sync - no token or user ID")
            return False
        
        try:
            # إرسال طلب تحديث التوكن إلى الخادم
            response = requests.post(
                f"{api_base_url}/api/token/update",
                json={
                    "user_id": cls._user_id,
                    "token": cls._token
                },
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    print(f" TokenManager: Successfully synced token with server for user {cls._user_id}")
                    
                    # تحديث وقت انتهاء التوكن من استجابة الخادم
                    if data.get("data") and data["data"].get("expires_at"):
                        try:
                            expires_str = data["data"]["expires_at"]
                            # معالجة تنسيق ISO مع إزاحة المنطقة الزمنية
                            if '+' in expires_str:
                                expires_str = expires_str.split('+')[0]
                            cls._token_expiry = datetime.fromisoformat(expires_str)
                        except Exception as e:
                            print(f"⚠️ TokenManager: Could not parse expiry from server: {e}")
                    
                    return True
                else:
                    print(f"❌ TokenManager: Server returned error: {data.get('error')}")
                    return False
            else:
                print(f"❌ TokenManager: Failed to sync with server. Status: {response.status_code}")
                return False
                
        except requests.exceptions.ConnectionError:
            print("⚠️ TokenManager: Cannot connect to server for token sync")
            return False
        except Exception as e:
            print(f"⚠️ TokenManager: Error syncing with server: {e}")
            return False
    
    @classmethod
    def sync_if_needed(cls, api_base_url: str = "https://localhost:8443") -> bool:
        """
        مزامنة التوكن فقط إذا كان مختلفاً عما هو في قاعدة البيانات أو غير صالح
        
        Args:
            api_base_url: عنوان الخادم الأساسي
            
        Returns:
            bool: نجاح العملية أم لا
        """
        if not cls._token or not cls._user_id:
            return False
        
        # التحقق من التوكن الحالي في الخادم
        try:
            headers = {"Authorization": f"Bearer {cls._token}"}
            response = requests.get(
                f"{api_base_url}/api/token/validate",
                headers=headers,
                timeout=3
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    print(" TokenManager: Token is already valid on server")
                    return True
                else:
                    # التوكن غير صالح، نقوم بتحديثه
                    print("⚠️ TokenManager: Token invalid on server, syncing...")
                    return cls.sync_with_server(api_base_url)
            else:
                # فشل التحقق، نقوم بالتحديث
                print("⚠️ TokenManager: Token validation failed (status {response.status_code}), syncing...")
                return cls.sync_with_server(api_base_url)
                
        except requests.exceptions.ConnectionError:
            print("⚠️ TokenManager: Cannot connect to server for token validation")
            # لا نقوم بالمزامنة إذا كان الاتصال غير متاح
            return False
        except Exception as e:
            print(f"⚠️ TokenManager: Error checking token on server: {e}")
            # نحاول المزامنة على أي حال
            return cls.sync_with_server(api_base_url)

# إنشاء instance وحيد للاستخدام في جميع أنحاء التطبيق
token_manager = TokenManager()

# ==============================
# دوال مساعدة للاستخدام السريع
# ==============================

def get_token() -> Optional[str]:
    """دالة مساعدة للحصول على التوكن"""
    return token_manager.get_token()

def get_username() -> Optional[str]:
    """دالة مساعدة للحصول على اسم المستخدم"""
    return token_manager.get_username()

def get_user_id() -> Optional[str]:
    """دالة مساعدة للحصول على معرف المستخدم"""
    return token_manager.get_user_id()

def get_current_room() -> str:
    """دالة مساعدة للحصول على الغرفة الحالية"""
    return token_manager.get_current_room()

def get_auth_headers() -> Dict[str, str]:
    """دالة مساعدة للحصول على headers المصادقة"""
    return token_manager.get_auth_headers()

def is_authenticated() -> bool:
    """دالة مساعدة للتحقق من المصادقة"""
    return token_manager.is_authenticated()

def set_token(token: str, user_data: Dict[str, Any] = None, username: str = None):
    """دالة مساعدة لتعيين التوكن"""
    return token_manager.set_token(token, user_data, username)

def clear_token():
    """دالة مساعدة لمسح التوكن"""
    return token_manager.clear()

def update_user_data(user_data: Dict[str, Any]):
    """دالة مساعدة لتحديث بيانات المستخدم"""
    return token_manager.update_user_data(user_data)

def set_current_room(room: str):
    """دالة مساعدة لتعيين الغرفة الحالية"""
    return token_manager.set_current_room(room)

def get_available_rooms() -> List[str]:
    """دالة مساعدة للحصول على الغرف المتاحة"""
    return token_manager.get_available_rooms()

def get_user_data() -> Optional[Dict[str, Any]]:
    """دالة مساعدة للحصول على بيانات المستخدم"""
    return token_manager.get_user_data()

def get_token_info() -> Dict[str, Any]:
    """دالة مساعدة للحصول على معلومات التوكن"""
    return token_manager.get_token_info()

# ===== دوال جديدة للمزامنة =====
def sync_token_with_server(api_base_url: str = "https://localhost:8443") -> bool:
    """دالة مساعدة لمزامنة التوكن مع الخادم"""
    return token_manager.sync_with_server(api_base_url)

def sync_if_needed(api_base_url: str = "https://localhost:8443") -> bool:
    """دالة مساعدة للتحقق والمزامنة إذا لزم الأمر"""
    return token_manager.sync_if_needed(api_base_url)

# اختبار بسيط عند تشغيل الملف مباشرة
if __name__ == "__main__":
    print("🔧 Token Manager Test")
    print("=" * 50)
    print(f"Token Manager instance created")
    print(f"Is authenticated: {is_authenticated()}")
    print(f"Current room: {get_current_room()}")
    print(f"Available rooms: {token_manager.get_available_rooms()}")
    print("=" * 50)
    
    # اختبار تعيين توكن وهمي مع بيانات تحتوي على joined_rooms
    print("\n📝 Testing set_token with joined_rooms...")
    test_user_data = {
        'id': '12345',
        'username': 'test_user',
        'display_name': 'Test User',
        'email': 'test@example.com',
        'first_name': 'Test',
        'last_name': 'User',
        'joined_rooms': ['room1', 'room2', 'room3']  # مهم: يجب أن يحتوي على joined_rooms
    }
    token_manager.set_token('test_token_12345', test_user_data, 'test_user')
    
    print(f"Is authenticated: {is_authenticated()}")
    print(f"Username: {get_username()}")
    print(f"User ID: {get_user_id()}")
    print(f"Current room: {get_current_room()}")
    print(f"Available rooms: {get_available_rooms()}")
    print(f"Auth headers: {get_auth_headers()}")
    
    # اختبار إضافة غرف
    print("\n🏠 Testing room management...")
    token_manager.set_available_rooms(['room1', 'room2', 'room3', 'admin_room'])
    token_manager.set_current_room('admin_room')
    print(f"Current room: {get_current_room()}")
    print(f"Available rooms: {token_manager.get_available_rooms()}")
    
    # عرض جميع البيانات
    print("\n📊 Token info:")
    info = token_manager.get_token_info()
    for key, value in info.items():
        print(f"  {key}: {value}")
    
    # اختبار تحديث بيانات المستخدم
    print("\n🔄 Testing update_user_data...")
    updated_user_data = {
        'id': '12345',
        'username': 'updated_user',
        'display_name': 'Updated User',
        'joined_rooms': ['room1', 'room2', 'room3', 'room4']
    }
    token_manager.update_user_data(updated_user_data)
    print(f"New username: {get_username()}")
    print(f"New available rooms: {get_available_rooms()}")
    
    # اختبار المسح
    print("\n🧹 Testing clear...")
    token_manager.clear()
    print(f"Is authenticated after clear: {is_authenticated()}")
    print("=" * 50)