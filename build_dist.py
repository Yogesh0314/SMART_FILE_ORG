import os
import subprocess
import sys

def build_exe():
    print("=== Smart File Organizer Pro: Build Sequence ===")
    
    # Path to PyInstaller (using sys.executable to find the right environment)
    pyinstaller_path = os.path.join(os.path.dirname(sys.executable), "Scripts", "pyinstaller.exe")
    
    # Command arguments
    params = [
        "main.py",                   # Entry point
        "--name=SmartFileOrganizerPro",# Name of the output EXE
        "--onefile",                 # Package everything into a single .exe
        "--windowed",                # Don't show a black console window when running
        "--clean",                   # Clean PyInstaller cache
        "--add-data=settings.json;.", # Include default settings
        "--noconfirm"                # Overwrite existing build
    ]
    
    command = [pyinstaller_path] + params
    
    try:
        print(f"Executing: {' '.join(command)}")
        subprocess.run(command, check=True)
        print("\n=== BUILD SUCCESSFUL ===")
        print("Your standalone executable is located in the 'dist' folder.")
    except subprocess.CalledProcessError as e:
        print(f"\n=== BUILD FAILED ===\n{e}")
    except FileNotFoundError:
        # Fallback if pyinstaller is in user scripts instead of system scripts
        print("Primary path failed, trying fallback...")
        subprocess.run(["pyinstaller"] + params)

if __name__ == "__main__":
    build_exe()
