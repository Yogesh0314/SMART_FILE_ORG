import os
import shutil
import json
from pathlib import Path
from config import HISTORY_FILE
from logger import log_operation

def undo_last_operation():
    """Reverts the last organization operation based on history.json."""
    history_path = Path(HISTORY_FILE)
    if not history_path.exists():
        return {"status": "error", "message": "No history found to undo."}

    try:
        with open(history_path, "r", encoding="utf-8") as f:
            moves = json.load(f)
        
        undone_count = 0
        affected_dirs = set() # Track directories to potentially clean up
        
        for move in reversed(moves):
            src = move["src"]
            dst = move["dst"]
            
            if os.path.exists(dst):
                # Track the destination directory (e.g., /Images)
                affected_dirs.add(os.path.dirname(dst))
                
                # Ensure original directory exists
                os.makedirs(os.path.dirname(src), exist_ok=True)
                shutil.move(dst, src)
                undone_count += 1
                log_operation(f"Undone: {os.path.basename(src)} moved back.")
            else:
                log_operation(f"Warning: Could not find {dst} to undo.")

        # CLEAN UP EMPTY DIRECTORIES
        for d in affected_dirs:
            try:
                if os.path.exists(d) and not os.listdir(d):
                    os.rmdir(d)
                    log_operation(f"Cleaned up empty folder: {os.path.basename(d)}")
            except Exception as e:
                log_operation(f"Warning: Could not remove folder {d}: {e}")

        # Remove history after undo
        os.remove(HISTORY_FILE)
        return {"status": "success", "undone_count": undone_count}

    except Exception as e:
        log_operation(f"Error during undo: {str(e)}")
        return {"status": "error", "message": str(e)}
