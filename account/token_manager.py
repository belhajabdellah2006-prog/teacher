# account/token_manager.py
# Adapter to provide a stable token-manager API inside the account package.
# This file re-exports the preferred root-level token_manager functions when available,
# and falls back to account.client2.TokenManager or safe stubs otherwise.
#
# Purpose:
# - Ensure modules inside `account` can do `from .token_manager import get_token, ...`
#   and get a stable, single source of truth regardless of packaging/import order.
# - Prevent duplicate-singleton issues when root `token_manager` and `account.client2`
#   both exist in the project.

from typing import Optional, Dict, Any, List

# Try to import the root-level token_manager first (preferred)
try:
    from token_manager import (
        get_token,
        get_username,
        is_authenticated,
        get_current_room,
        get_auth_headers,
        get_user_data,
        set_token,
        clear_token,
        get_token_info,
        set_current_room,
        get_available_rooms,
        update_user_data,
        sync_if_needed,
    )

    __all__ = [
        "get_token",
        "get_username",
        "is_authenticated",
        "get_current_room",
        "get_auth_headers",
        "get_user_data",
        "set_token",
        "clear_token",
        "get_token_info",
        "set_current_room",
        "get_available_rooms",
        "update_user_data",
        "sync_if_needed",
    ]

except Exception:
    # Root token_manager not available: try to adapt account.client2.TokenManager
    try:
        from .client2 import TokenManager as _TM  # class with classmethods in many code versions

        def _load_td() -> Optional[Dict[str, Any]]:
            """Helper: attempt to load token data using client2's API if available."""
            try:
                # client2.TokenManager may expose load_tokens or similar
                if hasattr(_TM, "load_tokens"):
                    return _TM.load_tokens()
                # Some variants may store TOKEN_FILE etc.; fall back to None
                return None
            except Exception:
                return None

        def get_token() -> Optional[str]:
            td = _load_td()
            if td:
                return td.get("access_token") or td.get("token") or None
            return None

        def get_username() -> Optional[str]:
            td = _load_td()
            if td:
                ud = td.get("user_data") or td.get("user")
                if isinstance(ud, dict):
                    return ud.get("username") or ud.get("display_name") or ud.get("first_name")
            return None

        def is_authenticated() -> bool:
            t = get_token()
            return bool(t)

        def get_current_room() -> str:
            td = _load_td()
            if td:
                ud = td.get("user_data")
                if isinstance(ud, dict):
                    joined = ud.get("joined_rooms") or ud.get("available_rooms")
                    if isinstance(joined, list) and joined:
                        return joined[0]
            return "room1"

        def get_auth_headers() -> Dict[str, str]:
            t = get_token()
            headers = {"Content-Type": "application/json"}
            if t:
                headers["Authorization"] = f"Bearer {t}"
            uid = None
            td = _load_td()
            if td:
                ud = td.get("user_data")
                if isinstance(ud, dict):
                    uid = ud.get("id")
            if uid:
                headers["X-User-ID"] = str(uid)
            return headers

        def get_user_data() -> Optional[Dict[str, Any]]:
            td = _load_td()
            if td:
                return td.get("user_data")
            return None

        def set_token(user_id, access_token, refresh_token=None, expires_in=86400, user_data=None):
            """Try to save using client2 API if available."""
            try:
                if hasattr(_TM, "save_tokens"):
                    return _TM.save_tokens(user_id, access_token, refresh_token, expires_in, user_data)
            except Exception:
                pass
            return False

        def clear_token():
            try:
                if hasattr(_TM, "clear_tokens"):
                    return _TM.clear_tokens()
            except Exception:
                pass
            return None

        def get_token_info() -> Dict[str, Any]:
            td = _load_td()
            if not td:
                return {"has_token": False}
            return {
                "has_token": bool(td.get("access_token")),
                "username": (td.get("user_data") or {}).get("username") if isinstance(td.get("user_data"), dict) else None,
                "user_id": td.get("user_id"),
                "current_room": (td.get("user_data") or {}).get("joined_rooms", [None])[0] if isinstance(td.get("user_data"), dict) else None,
            }

        def set_current_room(room: str):
            # client2.TokenManager may not support room setting; fallback: no-op
            try:
                if hasattr(_TM, "set_current_room"):
                    return _TM.set_current_room(room)
            except Exception:
                pass
            return None

        def get_available_rooms() -> List[str]:
            td = _load_td()
            if td:
                ud = td.get("user_data")
                if isinstance(ud, dict):
                    joined = ud.get("joined_rooms") or ud.get("available_rooms")
                    if isinstance(joined, list):
                        return joined
            return ["room1"]

        def update_user_data(user_data: Dict[str, Any]):
            try:
                if hasattr(_TM, "update_user_data"):
                    return _TM.update_user_data(user_data)
            except Exception:
                pass
            return None

        def sync_if_needed(api_base_url: str = "https://localhost:8443") -> bool:
            # client2 may not implement this; return False (no sync) or True (assume ok)
            return False

        __all__ = [
            "get_token",
            "get_username",
            "is_authenticated",
            "get_current_room",
            "get_auth_headers",
            "get_user_data",
            "set_token",
            "clear_token",
            "get_token_info",
            "set_current_room",
            "get_available_rooms",
            "update_user_data",
            "sync_if_needed",
        ]

    except Exception:
        # Ultimate fallback: provide safe stubs so imports do not crash
        def get_token() -> Optional[str]:
            return None

        def get_username() -> Optional[str]:
            return None

        def is_authenticated() -> bool:
            return False

        def get_current_room() -> str:
            return "room1"

        def get_auth_headers() -> Dict[str, str]:
            return {}

        def get_user_data() -> Optional[Dict[str, Any]]:
            return None

        def set_token(*args, **kwargs):
            return False

        def clear_token():
            return None

        def get_token_info() -> Dict[str, Any]:
            return {"has_token": False}

        def set_current_room(room: str):
            return None

        def get_available_rooms() -> List[str]:
            return ["room1"]

        def update_user_data(user_data: Dict[str, Any]):
            return None

        def sync_if_needed(api_base_url: str = "https://localhost:8443") -> bool:
            return False

        __all__ = [
            "get_token",
            "get_username",
            "is_authenticated",
            "get_current_room",
            "get_auth_headers",
            "get_user_data",
            "set_token",
            "clear_token",
            "get_token_info",
            "set_current_room",
            "get_available_rooms",
            "update_user_data",
            "sync_if_needed",
        ]
