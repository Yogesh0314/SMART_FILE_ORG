import os
import shutil
import json
import datetime
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from config import EXTENSION_MAPPING, HISTORY_FILE, EXCLUSION_LIST
from logger import log_operation

# Lock for thread-safe list operations
history_lock = threading.Lock()

def check_write_permission(dir_path):
    """Checks if the application has write access to the directory."""
    return os.access(dir_path, os.W_OK)

def get_category(extension):
    """Returns the category for a given file extension."""
    extension = extension.lower().lstrip('.')
    for category, extensions in EXTENSION_MAPPING.items():
        if extension in extensions:
            return category
    return 'Others'

def move_file_task(item, path, moved_files):
    """Helper task for multithreaded file moving."""
    try:
        # Check if file is in exclusion list
        if item.name in EXCLUSION_LIST:
            return None

        category = get_category(item.suffix)
        dest_dir = path / category
        
        # Ensure destination exists (thread-safe creation)
        dest_dir.mkdir(exist_ok=True)

        dest_path = dest_dir / item.name
        
        # Handle potential name collisions
        if dest_path.exists():
            timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S%f")
            dest_path = dest_dir / f"{item.stem}_{timestamp}{item.suffix}"

        shutil.move(str(item), str(dest_path))
        
        with history_lock:
            moved_files.append({"src": str(item), "dst": str(dest_path)})
            
        log_operation(f"Moved: {item.name} -> {category}/")
        return category
    except Exception as e:
        log_operation(f"Error moving {item.name}: {str(e)}")
        return None

def organize_files(folder_path):
    """Scans and organizes files in the given folder using multithreading."""
    path = Path(folder_path)
    if not path.exists() or not path.is_dir():
        log_operation(f"Error: Invalid directory {folder_path}")
        return {"status": "error", "message": "Invalid directory"}

    # Industrial Pre-check: Write Permissions
    if not check_write_permission(folder_path):
        log_operation(f"Error: Permission denied in {folder_path}")
        return {"status": "error", "message": "Permission denied. Please run as administrator or choose another folder."}

    moved_files = []
    stats = {
        "scanned": 0,
        "moved": 0,
        "categories": set()
    }

    # Filter out directories and items in exclusion list
    files_to_move = [
        item for item in path.iterdir() 
        if item.is_file() and item.name not in EXCLUSION_LIST
    ]
    stats["scanned"] = len(files_to_move)

    if not files_to_move:
        return {"status": "success", "scanned": 0, "moved": 0, "categories_count": 0}

    # Industrial Scaling: Use ThreadPoolExecutor for parallel moves
    max_workers = min(10, os.cpu_count() or 4)
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(move_file_task, f, path, moved_files) for f in files_to_move]
        
        for future in as_completed(futures):
            cat = future.result()
            if cat:
                stats["moved"] += 1
                stats["categories"].add(cat)

    # Save history for undo
    if moved_files:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(moved_files, f, indent=4)

    return {
        "status": "success",
        "scanned": stats["scanned"],
        "moved": stats["moved"],
        "categories_count": len(stats["categories"])
    }
