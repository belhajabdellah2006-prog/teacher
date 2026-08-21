# account package
"""
Latigo Teacher - Account Package
Re-exports all account modules for easy importing
"""

# Token and config
from .client2 import TokenManager
from .account_config import account_config, AccountConfig

# UI Components
from .LoginWindow import LoginWindow
from .MultiStepFormWindow import MultiStepFormWindow
from .ModernAccountPage import ModernAccountPage

# Workers and utilities
from .ApiWorker import ApiWorker
from .SoundManager import sound_manager

# Optional components (may not be used in all builds)
try:
    from .TeacherProfileManager import TeacherProfileManager
except ImportError:
    pass

try:
    from .subscription import SubscriptionManager
except ImportError:
    pass

try:
    from .ToggleSwitch import ToggleSwitch
except ImportError:
    pass

try:
    from .uploadervideo import VideoUploader
except ImportError:
    pass

__all__ = [
    'TokenManager',
    'account_config',
    'AccountConfig',
    'LoginWindow',
    'MultiStepFormWindow',
    'ModernAccountPage',
    'ApiWorker',
    'sound_manager',
]
