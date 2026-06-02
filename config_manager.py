import json
import os
from pathlib import Path

SETTINGS_FILE = 'settings.json'

DEFAULT_SETTINGS = {
    "EXTENSION_MAPPING": {
        'Images': ['jpg', 'jpeg', 'png', 'gif', 'webp'],
        'Documents': ['pdf', 'docx', 'doc', 'txt', 'pptx', 'xlsx'],
        'Videos': ['mp4', 'mkv', 'avi'],
        'Audio': ['mp3', 'wav'],
        'Archives': ['zip', 'rar', '7z'],
        'Code Files': ['py', 'java', 'cpp', 'js', 'html', 'css']
    },
    "EXCLUSION_LIST": ['.git', 'node_modules', '$RECYCLE.BIN', '__pycache__'],
    "LOG_FILE": 'logs/operations.log',
    "REPORT_FILE": 'reports/report.txt',
    "HISTORY_FILE": 'logs/history.json'
}

def load_settings():
    """Loads settings from settings.json or returns defaults."""
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return DEFAULT_SETTINGS
    else:
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS

def save_settings(settings):
    """Saves settings to settings.json."""
    try:
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(settings, f, indent=4)
        return True
    except Exception:
        return False

def get_setting(key):
    """Retrieves a specific setting."""
    settings = load_settings()
    return settings.get(key, DEFAULT_SETTINGS.get(key))
