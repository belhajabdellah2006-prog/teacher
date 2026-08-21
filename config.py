# config.py – Updated for HTTPS with toggle support
import os
import sys

SERVER_IP = "localhost"          # ← change this once
BACKUP_SERVER_IP = "localhost"

API_PORT = 8443
STREAM_PORT = 8766
WEBSOCKET_PORT = 8765
WEBSOCKET_SECURE_PORT = 5023
QUIZ_WEBSOCKET_PORT = 5002

# ============ PROTOCOL SETTINGS ============
# Set USE_HTTPS = True for production with SSL
# Set USE_HTTPS = False for local development without SSL
USE_HTTPS = True  # ← Set to True for HTTPS, False for HTTP

# ============ URL CONSTRUCTION ============
def get_protocol():
    """Return 'https' if USE_HTTPS is True, else 'http'"""
    return "https" if USE_HTTPS else "http"

def get_ws_protocol():
    """Return 'wss' if USE_HTTPS is True, else 'ws'"""
    return "wss" if USE_HTTPS else "ws"

# API URLs
API_BASE_URL = f"{get_protocol()}://{SERVER_IP}:{API_PORT}"
API_BASE_URL_BACKUP = f"{get_protocol()}://{BACKUP_SERVER_IP}:{API_PORT}"

# Stream URLs
STREAM_BASE_URL = f"{get_protocol()}://{SERVER_IP}:{STREAM_PORT}"

# WebSocket URLs
WEBSOCKET_URL = f"{get_ws_protocol()}://{SERVER_IP}:{WEBSOCKET_PORT}"
WEBSOCKET_SECURE_URL = f"{get_ws_protocol()}://{SERVER_IP}:{WEBSOCKET_SECURE_PORT}"
QUIZ_WEBSOCKET_URL = f"{get_ws_protocol()}://{SERVER_IP}:{QUIZ_WEBSOCKET_PORT}"
UPLOAD_WEBSOCKET_URL = f"{get_ws_protocol()}://{SERVER_IP}:{WEBSOCKET_PORT}"

def get_base_dir():
    """Get the base directory of the project"""
    return os.path.dirname(os.path.abspath(__file__))

def get_account_dir():
    """Get the account directory"""
    return os.path.join(get_base_dir(), "account")

def get_icons_dir():
    """Get the icons directory"""
    return os.path.join(get_base_dir(), "icons")

def get_quiz_dir():
    """Get the quiz directory"""
    return os.path.join(get_base_dir(), "quiz")

def get_whiteboard_dir():
    """Get the whiteboard directory"""
    return os.path.join(get_base_dir(), "Whiteboard")

def get_stream1_dir():
    """Get the stream1 directory"""
    return os.path.join(get_base_dir(), "stream1")

def update_server_ip(new_ip):
    """
    Update the server IP address and rebuild all URLs.
    
    Args:
        new_ip (str): New IP address (e.g., "192.168.1.100")
    """
    global SERVER_IP, API_BASE_URL, STREAM_BASE_URL, WEBSOCKET_URL, WEBSOCKET_SECURE_URL, QUIZ_WEBSOCKET_URL, UPLOAD_WEBSOCKET_URL
    SERVER_IP = new_ip
    API_BASE_URL = f"{get_protocol()}://{SERVER_IP}:{API_PORT}"
    STREAM_BASE_URL = f"{get_protocol()}://{SERVER_IP}:{STREAM_PORT}"
    WEBSOCKET_URL = f"{get_ws_protocol()}://{SERVER_IP}:{WEBSOCKET_PORT}"
    WEBSOCKET_SECURE_URL = f"{get_ws_protocol()}://{SERVER_IP}:{WEBSOCKET_SECURE_PORT}"
    QUIZ_WEBSOCKET_URL = f"{get_ws_protocol()}://{SERVER_IP}:{QUIZ_WEBSOCKET_PORT}"
    UPLOAD_WEBSOCKET_URL = f"{get_ws_protocol()}://{SERVER_IP}:{WEBSOCKET_PORT}"

def toggle_https(enabled=True):
    """
    Toggle between HTTP and HTTPS protocols.
    
    Args:
        enabled (bool): True for HTTPS, False for HTTP
    """
    global USE_HTTPS, API_BASE_URL, API_BASE_URL_BACKUP, STREAM_BASE_URL, WEBSOCKET_URL, WEBSOCKET_SECURE_URL, QUIZ_WEBSOCKET_URL, UPLOAD_WEBSOCKET_URL
    USE_HTTPS = enabled
    # Rebuild all URLs
    API_BASE_URL = f"{get_protocol()}://{SERVER_IP}:{API_PORT}"
    API_BASE_URL_BACKUP = f"{get_protocol()}://{BACKUP_SERVER_IP}:{API_PORT}"
    STREAM_BASE_URL = f"{get_protocol()}://{SERVER_IP}:{STREAM_PORT}"
    WEBSOCKET_URL = f"{get_ws_protocol()}://{SERVER_IP}:{WEBSOCKET_PORT}"
    WEBSOCKET_SECURE_URL = f"{get_ws_protocol()}://{SERVER_IP}:{WEBSOCKET_SECURE_PORT}"
    QUIZ_WEBSOCKET_URL = f"{get_ws_protocol()}://{SERVER_IP}:{QUIZ_WEBSOCKET_PORT}"
    UPLOAD_WEBSOCKET_URL = f"{get_ws_protocol()}://{SERVER_IP}:{WEBSOCKET_PORT}"
    print(f"[Config] HTTPS {'enabled' if enabled else 'disabled'}")

def get_config_info():
    """
    Get all configuration information as a dictionary.
    
    Returns:
        dict: Configuration information
    """
    return {
        "server_ip": SERVER_IP,
        "backup_server_ip": BACKUP_SERVER_IP,
        "protocol": get_protocol(),
        "ws_protocol": get_ws_protocol(),
        "https_enabled": USE_HTTPS,
        "api_port": API_PORT,
        "api_base_url": API_BASE_URL,
        "api_base_url_backup": API_BASE_URL_BACKUP,
        "stream_base_url": STREAM_BASE_URL,
        "websocket_url": WEBSOCKET_URL,
        "websocket_secure_url": WEBSOCKET_SECURE_URL,
        "quiz_websocket_url": QUIZ_WEBSOCKET_URL,
        "upload_websocket_url": UPLOAD_WEBSOCKET_URL,
        "base_dir": get_base_dir(),
        "account_dir": get_account_dir(),
        "icons_dir": get_icons_dir(),
        "quiz_dir": get_quiz_dir(),
        "whiteboard_dir": get_whiteboard_dir(),
        "stream1_dir": get_stream1_dir(),
    }

def load_config_from_args():
    """
    Load configuration from command line arguments.
    
    Usage: python script.py <ip_address>
    Example: python script.py 192.168.1.100
    
    Returns:
        bool: True if IP was updated, False otherwise
    """
    if len(sys.argv) > 1:
        new_ip = sys.argv[1]
        parts = new_ip.split('.')
        if len(parts) == 4 and all(p.isdigit() and 0 <= int(p) <= 255 for p in parts):
            update_server_ip(new_ip)
            print(f"[Config] Server IP updated from command line: {new_ip}")
            return True
        else:
            print(f"[Config] Warning: Invalid IP format '{new_ip}', using default {SERVER_IP}")
    return False

# Load configuration from command line arguments
_loaded = load_config_from_args()
print(f"[Config] Initialized: Protocol={get_protocol()}, API={API_BASE_URL}, Stream={STREAM_BASE_URL}")

# Export all public functions and variables
__all__ = [
    # Variables
    "SERVER_IP",
    "BACKUP_SERVER_IP",
    "API_PORT",
    "STREAM_PORT",
    "WEBSOCKET_PORT",
    "WEBSOCKET_SECURE_PORT",
    "QUIZ_WEBSOCKET_PORT",
    "USE_HTTPS",
    
    # URLs
    "API_BASE_URL",
    "API_BASE_URL_BACKUP",
    "STREAM_BASE_URL",
    "WEBSOCKET_URL",
    "WEBSOCKET_SECURE_URL",
    "QUIZ_WEBSOCKET_URL",
    "UPLOAD_WEBSOCKET_URL",
    
    # Directory functions
    "get_base_dir",
    "get_account_dir",
    "get_icons_dir",
    "get_quiz_dir",
    "get_whiteboard_dir",
    "get_stream1_dir",
    
    # Utility functions
    "get_protocol",
    "get_ws_protocol",
    "update_server_ip",
    "toggle_https",
    "get_config_info",
    "load_config_from_args",
]