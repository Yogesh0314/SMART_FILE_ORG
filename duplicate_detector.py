import hashlib
import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from logger import log_operation
from config import EXCLUSION_LIST

def get_file_hash(file_path):
    """Calculates SHA-256 hash of a file."""
    sha256 = hashlib.sha256()
    try:
        # Industrial: Check if file exists and is readable
        if not os.path.exists(file_path):
            return None
            
        with open(file_path, "rb") as f:
            while chunk := f.read(8192):
                sha256.update(chunk)
        return sha256.hexdigest()
    except Exception as e:
        log_operation(f"Error hashing {file_path}: {e}")
        return None

def find_duplicates(folder_path, recursive=True):
    """
    Industrial Optimized Duplicate Detection:
    1. Group files by size.
    2. Only hash files with identical sizes (Fast Path).
    3. Use multithreading for hashing.
    """
    path = Path(folder_path)
    if not path.exists() or not path.is_dir():
        return {"status": "error", "message": "Invalid directory"}

    # Step 1: Group files by size
    size_groups = {} # {size: [paths]}
    
    # Use glob for better control (rglob for recursive, glob for shallow)
    pattern = '**/*' if recursive else '*'
    
    try:
        # Industrial: Use a generator to avoid loading all paths into memory at once
        for item in path.glob(pattern):
            if item.is_file() and item.name not in EXCLUSION_LIST:
                try:
                    # Skip files inside already organized category folders if we just organized
                    # Actually, we want to find duplicates ACROSS categories usually.
                    
                    size = item.stat().st_size
                    if size == 0: continue # Skip empty files
                    
                    if size in size_groups:
                        size_groups[size].append(str(item))
                    else:
                        size_groups[size] = [str(item)]
                except (PermissionError, OSError):
                    continue # Skip files we can't access
    except Exception as e:
        return {"status": "error", "message": f"Scan failed: {e}"}

    # Step 2: Identify candidates (only groups with > 1 file)
    candidates = []
    for size, paths in size_groups.items():
        if len(paths) > 1:
            candidates.extend(paths)

    if not candidates:
        return {"status": "success", "duplicates": []}

    # Step 3: Multithreaded hashing of candidates
    hashes = {} # {hash: [list of paths]}
    max_workers = min(10, os.cpu_count() or 4)
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_path = {executor.submit(get_file_hash, p): p for p in candidates}
        
        for future in as_completed(future_to_path):
            file_path = future_to_path[future]
            try:
                file_hash = future.result()
                if file_hash:
                    if file_hash in hashes:
                        hashes[file_hash].append(file_path)
                    else:
                        hashes[file_hash] = [file_path]
            except Exception as e:
                log_operation(f"Hash task failed: {e}")

    # Step 4: Extract actual duplicates
    duplicates = [paths for paths in hashes.values() if len(paths) > 1]

    return {"status": "success", "duplicates": duplicates}
