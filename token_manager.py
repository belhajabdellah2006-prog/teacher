# token_manager.py
"""مدير مركزي للتوكن وبيانات المستخدم - جميع الكودات الخارجية تستخدم هذا الملف"""
import os
import json
import time
import shutil
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
import requests  # لإرسال طلبات HTTP إلى الخادم

# ==================== Encryption Utilities ====================
import base64
import hashlib
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

SECRET = b"latigo_platform_secure_key_2024"
SALT = b"latigo_salt_2024"

def _get_cipher():
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=SALT,
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(SECRET))
    return Fernet(key)

def encrypt_data(data):
    if data is None:
        return None
    try:
        cipher = _get_cipher()
        encrypted = cipher.encrypt(str(data).encode('utf-8'))
        return base64.urlsafe_b64encode(encrypted).decode('utf-8')
    except Exception as e:
        print(f"⚠️ Encryption error: {e}")
        return data

def decrypt_data(encrypted_data):
    if encrypted_data is None:
        return None
    try:
        cipher = _get_cipher()
        encrypted_bytes = base64.urlsafe_b64decode(encrypted_data.encode('utf-8'))
        decrypted = cipher.decrypt(encrypted_bytes)
        return decrypted.decode('utf-8')
    except Exception as e:
        print(f"⚠️ Decryption error: {e}")
        return encrypted_data

# ==================== File Path Helpers ====================
def get_account_dir():
    """Get the account directory path (creates if not exists)"""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    account_dir = os.path.join(base_dir, "account")
    os.makedirs(account_dir, exist_ok=True)
    return account_dir

def get_token_data_path():
    """Path to token_data.json (primary storage)"""
    return os.path.join(get_account_dir(), "token_data.json")

def get_user_data_path():
    """Path to user_data.json (secondary storage for backward compatibility)"""
    return os.path.join(get_account_dir(), "user_data.json")

def get_token_txt_path():
    """Path to token.txt (plain text token - legacy, may be removed)"""
    return os.path.join(get_account_dir(), "token.txt")

# ==================== Save/Load Functions ====================
def load_tokens_from_json():
    """Load token data from token_data.json (encrypted)"""
    try:
        path = get_token_data_path()
        if not os.path.exists(path):
            return None
        with open(path, 'r', encoding='utf-8') as f:
            encrypted_data = json.load(f)
        # Decrypt fields
        token_data = {
            "user_id": decrypt_data(encrypted_data.get("user_id")),
            "access_token": decrypt_data(encrypted_data.get("access_token")),
            "refresh_token": decrypt_data(encrypted_data.get("refresh_token")),
            "expires_at": encrypted_data.get("expires_at"),  # numeric, not encrypted
            "saved_at": encrypted_data.get("saved_at"),      # numeric, not encrypted
            "user_data": json.loads(decrypt_data(encrypted_data.get("user_data"))) if encrypted_data.get("user_data") else None
        }
        return token_data
    except Exception as e:
        print(f"⚠️ Failed to load token_data.json: {e}")
        return None

def save_tokens_to_json(user_id, access_token, refresh_token, expires_in, user_data=None):
    """Save token data to token_data.json (encrypted)"""
    try:
        expires_at = time.time() + expires_in
        encrypted_data = {
            "user_id": encrypt_data(str(user_id)) if user_id else None,
            "access_token": encrypt_data(access_token) if access_token else None,
            "refresh_token": encrypt_data(refresh_token) if refresh_token else None,
            "expires_at": expires_at,
            "saved_at": time.time(),
            "user_data": encrypt_data(json.dumps(user_data)) if user_data else None
        }
        path = get_token_data_path()
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(encrypted_data, f, ensure_ascii=False, indent=2)
        print(f"✅ Saved tokens to {path}")
        return True
    except Exception as e:
        print(f"❌ Failed to save tokens: {e}")
        return False

# ==================== Singleton TokenManager ====================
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
    _token_expiry: Optional[datetime] = None
    _token_file: Optional[str] = None
    _user_data_file: Optional[str] = None
    _account_dir: Optional[str] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            # تحديد مسارات الملفات
            cls._account_dir = get_account_dir()
            cls._token_file = get_token_data_path()      # primary
            cls._user_data_file = get_user_data_path()   # secondary
            cls._load_from_files()
            cls._set_default_room()
        return cls._instance
    
    @classmethod
    def _load_from_files(cls):
        """Load tokens from primary storage (token_data.json)"""
        print("\n📄 TokenManager: Loading data from files...")
        token_data = load_tokens_from_json()
        if token_data:
            cls._user_id = token_data.get("user_id")
            cls._token = token_data.get("access_token")
            cls._user_data = token_data.get("user_data")
            # Refresh token is stored but not used here
            # Expiry
            expires_at = token_data.get("expires_at")
            if expires_at:
                cls._token_expiry = datetime.fromtimestamp(expires_at)
            
            # Extract username from user_data
            if cls._user_data:
                cls._username = (
                    cls._user_data.get('username') or
                    cls._user_data.get('display_name') or
                    cls._user_data.get('first_name') or
                    'user'
                )
                # Extract rooms
                if 'joined_rooms' in cls._user_data:
                    joined = cls._user_data.get('joined_rooms', [])
                    if joined and isinstance(joined, list):
                        cls._available_rooms = joined
                        cls._current_room = joined[0] if joined else 'room1'
            
            print(f"📄 TokenManager: Loaded token from {cls._token_file}")
            if cls._username:
                print(f"   - Username: {cls._username}")
            print(f"   - Current room: {cls._current_room}")
            print(f"   - Available rooms: {cls._available_rooms}")
        else:
            # Fallback: try to load from token.txt (legacy)
            txt_path = get_token_txt_path()
            if os.path.exists(txt_path):
                try:
                    with open(txt_path, 'r', encoding='utf-8') as f:
                        encrypted_token = f.read().strip()
                    if encrypted_token:
                        cls._token = decrypt_data(encrypted_token)
                        print(f"📄 TokenManager: Loaded token from {txt_path} (legacy)")
                except Exception as e:
                    print(f"⚠️ Failed to load token.txt: {e}")
            
            # Also try user_data.json for room info
            if os.path.exists(get_user_data_path()):
                try:
                    with open(get_user_data_path(), 'r', encoding='utf-8') as f:
                        enc_data = json.load(f)
                        cls._username = decrypt_data(enc_data.get('username'))
                        cls._user_id = decrypt_data(enc_data.get('user_id'))
                        cls._current_room = decrypt_data(enc_data.get('current_room', 'room1'))
                        rooms = decrypt_data(enc_data.get('available_rooms'))
                        if rooms:
                            cls._available_rooms = json.loads(rooms)
                        else:
                            cls._available_rooms = ['room1']
                except Exception as e:
                    print(f"⚠️ Failed to load user_data.json: {e}")
        
        # If we have token but no user data, create default
        if cls._token and not cls._user_data:
            print("⚠️ TokenManager: Token found but no user data, creating default")
            cls._create_default_user_data()
        
        # Debug status
        print(f"\n📊 TokenManager Status:")
        print(f"   Token: {'✅ Present' if cls._token else '❌ Missing'}")
        print(f"   Username: {cls._username or '❌ Missing'}")
        print(f"   User ID: {cls._user_id or '❌ Missing'}")
        print(f"   Current room: {cls._current_room or 'room1'}")
        print(f"   Available rooms: {cls._available_rooms or ['room1']}")
        print(f"   Authenticated: {cls.is_authenticated()}")
        print()
    
    @classmethod
    def _create_default_user_data(cls):
        """Create default user data when only token exists"""
        cls._username = "user"
        cls._user_id = None
        cls._current_room = 'room1'
        cls._available_rooms = ['room1']
        cls._token_expiry = datetime.now() + timedelta(hours=24)
        cls._save_to_files()
        print(" TokenManager: Created default user data with room1")
    
    @classmethod
    def _save_to_files(cls):
        """Save current state to token_data.json and user_data.json"""
        try:
            # Save primary token_data.json
            if cls._token:
                # Calculate expires_in (approx)
                if cls._token_expiry:
                    expires_in = int((cls._token_expiry - datetime.now()).total_seconds())
                    if expires_in < 0:
                        expires_in = 86400  # default 24h
                else:
                    expires_in = 86400
                
                save_tokens_to_json(
                    user_id=cls._user_id,
                    access_token=cls._token,
                    refresh_token=None,  # not stored in this manager
                    expires_in=expires_in,
                    user_data=cls._user_data
                )
            
            # Also save user_data.json for compatibility
            if cls._user_data_file:
                enc_data = {
                    'user_data': encrypt_data(json.dumps(cls._user_data)) if cls._user_data else None,
                    'username': encrypt_data(cls._username) if cls._username else None,
                    'user_id': encrypt_data(cls._user_id) if cls._user_id else None,
                    'current_room': encrypt_data(cls._current_room) if cls._current_room else None,
                    'available_rooms': encrypt_data(json.dumps(cls._available_rooms)) if cls._available_rooms else None,
                    'token_expiry': encrypt_data(cls._token_expiry.isoformat()) if cls._token_expiry else None,
                    'saved_at': datetime.now().isoformat()
                }
                with open(cls._user_data_file, 'w', encoding='utf-8') as f:
                    json.dump(enc_data, f, ensure_ascii=False, indent=2)
                print(f" TokenManager: Saved user data to {cls._user_data_file}")
                
        except Exception as e:
            print(f"⚠️ TokenManager: Could not save data: {e}")
    
    @classmethod
    def _set_default_room(cls):
        if not cls._current_room:
            cls._current_room = 'room1'
        if not cls._available_rooms:
            cls._available_rooms = ['room1']
    
    @classmethod
    def set_token(cls, token: str, user_data: Dict[str, Any] = None, username: str = None):
        """
        Set the token and user data (called after login)
        """
        old_token = cls._token
        if old_token and old_token != token:
            print(f"🔄 TokenManager: Token updated")
        
        cls._token = token
        cls._user_data = user_data
        
        if username:
            cls._username = username
        elif user_data:
            cls._username = (
                user_data.get('username') or
                user_data.get('display_name') or
                user_data.get('first_name') or
                user_data.get('email', '').split('@')[0] or
                'user'
            )
        
        if user_data:
            cls._user_id = user_data.get('id')
            if 'joined_rooms' in user_data:
                joined = user_data.get('joined_rooms', [])
                if joined and isinstance(joined, list):
                    cls._available_rooms = joined
                    cls._current_room = joined[0] if joined else 'room1'
        
        cls._token_expiry = datetime.now() + timedelta(hours=24)
        cls._save_to_files()
        print(f" TokenManager: Token set for user {cls._username}")
        print(f"   Room: {cls._current_room}")
        print(f"   Available rooms: {cls._available_rooms}")
    
    # ========== Public API ==========
    @classmethod
    def get_token(cls) -> Optional[str]:
        if cls._token_expiry and datetime.now() > cls._token_expiry:
            print("⚠️ TokenManager: Token expired")
            return None
        return cls._token
    
    @classmethod
    def get_user_data(cls) -> Optional[Dict[str, Any]]:
        return cls._user_data
    
    @classmethod
    def get_user_id(cls) -> Optional[str]:
        return cls._user_id
    
    @classmethod
    def get_username(cls) -> Optional[str]:
        return cls._username
    
    @classmethod
    def get_current_room(cls) -> str:
        return cls._current_room or 'room1'
    
    @classmethod
    def get_available_rooms(cls) -> List[str]:
        return cls._available_rooms or ['room1']
    
    @classmethod
    def set_current_room(cls, room: str):
        if room in cls._available_rooms:
            cls._current_room = room
            cls._save_to_files()
            print(f" TokenManager: Current room set to {room}")
        else:
            print(f"⚠️ TokenManager: Room {room} not in available rooms")
            cls.add_room(room)
            cls._current_room = room
    
    @classmethod
    def add_room(cls, room: str):
        if room not in cls._available_rooms:
            cls._available_rooms.append(room)
            cls._save_to_files()
            print(f" TokenManager: Room {room} added")
    
    @classmethod
    def remove_room(cls, room: str):
        if room in cls._available_rooms and len(cls._available_rooms) > 1:
            cls._available_rooms.remove(room)
            if cls._current_room == room:
                cls._current_room = cls._available_rooms[0] if cls._available_rooms else 'room1'
            cls._save_to_files()
            print(f" TokenManager: Room {room} removed")
    
    @classmethod
    def get_auth_headers(cls) -> Dict[str, str]:
        token = cls.get_token()
        headers = {'Content-Type': 'application/json'}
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
        cls._token = None
        cls._user_data = None
        cls._username = None
        cls._user_id = None
        cls._current_room = 'room1'
        cls._available_rooms = ['room1']
        cls._token_expiry = None
        # Delete files
        for path in [get_token_data_path(), get_user_data_path(), get_token_txt_path()]:
            if os.path.exists(path):
                try:
                    os.remove(path)
                    print(f" TokenManager: Deleted {path}")
                except Exception as e:
                    print(f"⚠️ Could not delete {path}: {e}")
        print(" TokenManager: All data cleared")
    
    @classmethod
    def is_authenticated(cls) -> bool:
        token = cls.get_token()
        return token is not None and (cls._token_expiry is None or datetime.now() <= cls._token_expiry)
    
    @classmethod
    def get_token_info(cls) -> Dict[str, Any]:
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
        cls._token = new_token
        if new_expiry:
            cls._token_expiry = new_expiry
        else:
            cls._token_expiry = datetime.now() + timedelta(hours=24)
        cls._save_to_files()
        print(" TokenManager: Token refreshed")
    
    @classmethod
    def update_user_data(cls, user_data: Dict[str, Any]):
        cls._user_data = user_data
        if user_data:
            if 'username' in user_data:
                cls._username = user_data.get('username')
            if 'id' in user_data:
                cls._user_id = user_data.get('id')
            if 'joined_rooms' in user_data:
                joined = user_data.get('joined_rooms', [])
                if joined and isinstance(joined, list):
                    cls._available_rooms = joined
                    if cls._current_room not in joined and joined:
                        cls._current_room = joined[0]
        cls._save_to_files()
        print(" TokenManager: User data updated")
    
    @classmethod
    def sync_with_server(cls, api_base_url: str = "https://localhost:8443") -> bool:
        # This function is intentionally disabled
        print("ℹ️ TokenManager: sync_with_server is disabled")
        return True
    
    @classmethod
    def sync_if_needed(cls, api_base_url: str = "https://localhost:8443") -> bool:
        print("ℹ️ TokenManager: sync_if_needed is disabled")
        return True


# ==============================
# Singleton instance and helper functions
# ==============================
token_manager = TokenManager()

def get_token() -> Optional[str]:
    return token_manager.get_token()

def get_username() -> Optional[str]:
    return token_manager.get_username()

def get_user_id() -> Optional[str]:
    return token_manager.get_user_id()

def get_current_room() -> str:
    return token_manager.get_current_room()

def get_auth_headers() -> Dict[str, str]:
    return token_manager.get_auth_headers()

def is_authenticated() -> bool:
    return token_manager.is_authenticated()

def set_token(token: str, user_data: Dict[str, Any] = None, username: str = None):
    return token_manager.set_token(token, user_data, username)

def clear_token():
    return token_manager.clear()

def update_user_data(user_data: Dict[str, Any]):
    return token_manager.update_user_data(user_data)

def set_current_room(room: str):
    return token_manager.set_current_room(room)

def get_available_rooms() -> List[str]:
    return token_manager.get_available_rooms()

def get_user_data() -> Optional[Dict[str, Any]]:
    return token_manager.get_user_data()

def get_token_info() -> Dict[str, Any]:
    return token_manager.get_token_info()

def sync_token_with_server(api_base_url: str = "https://localhost:8443") -> bool:
    return token_manager.sync_with_server(api_base_url)

def sync_if_needed(api_base_url: str = "https://localhost:8443") -> bool:
    return token_manager.sync_if_needed(api_base_url)


if __name__ == "__main__":
    print("🔧 Token Manager Test")
    print("=" * 50)
    print(f"Is authenticated: {is_authenticated()}")
    print(f"Username: {get_username()}")
    print(f"User ID: {get_user_id()}")
    print(f"Current room: {get_current_room()}")
    print(f"Available rooms: {get_available_rooms()}")
    print("=" * 50)