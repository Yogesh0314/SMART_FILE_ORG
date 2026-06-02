from config_manager import load_settings

# Load all settings dynamically
settings = load_settings()

EXTENSION_MAPPING = settings.get('EXTENSION_MAPPING')
EXCLUSION_LIST = settings.get('EXCLUSION_LIST')
LOG_FILE = settings.get('LOG_FILE')
REPORT_FILE = settings.get('REPORT_FILE')
HISTORY_FILE = settings.get('HISTORY_FILE')
