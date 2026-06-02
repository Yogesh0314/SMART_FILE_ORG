import datetime
import os
from config import LOG_FILE

def log_operation(message):
    """Logs an operation message with a timestamp."""
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"{timestamp} - {message}\n"
    
    # Write full message with Unicode to file
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(log_entry)
    
    # Print to terminal safely (strip emojis for windows terminal)
    try:
        print(log_entry.strip())
    except UnicodeEncodeError:
        # Fallback for terminals that don't support special chars
        safe_msg = log_entry.encode('ascii', 'ignore').decode('ascii').strip()
        print(safe_msg)
