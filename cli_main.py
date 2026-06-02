import os
from organizer import organize_files
from duplicate_detector import find_duplicates
from undo_manager import undo_last_operation
from report_generator import generate_report
from config import REPORT_FILE

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def main_menu():
    while True:
        # clear_screen()
        print("\n===== SMART FILE ORGANIZER (CLI) =====")
        print("1. Organize Files")
        print("2. Find Duplicate Files")
        print("3. View Organization Report")
        print("4. Undo Last Operation")
        print("5. Exit")
        
        choice = input("\nEnter Choice: ")
        
        if choice == '1':
            path = input("Enter folder path to organize: ")
            if os.path.isdir(path):
                print(f"Organizing files in {path}...")
                result = organize_files(path)
                if result["status"] == "success":
                    # Run duplicate check for report data
                    dup_result = find_duplicates(path)
                    result["duplicates"] = len(dup_result.get("duplicates", []))
                    report = generate_report(result)
                    print("\n" + report)
                    print("Organization complete!")
                else:
                    print(f"Error: {result.get('message', 'Unknown error')}")
            else:
                print("Invalid folder path.")

        elif choice == '2':
            path = input("Enter folder path to scan for duplicates: ")
            if os.path.isdir(path):
                print(f"Scanning for duplicates in {path}...")
                result = find_duplicates(path)
                if result["status"] == "success":
                    dups = result["duplicates"]
                    if not dups:
                        print("No duplicates found.")
                    else:
                        print(f"Found {len(dups)} sets of duplicates:")
                        for group in dups:
                            print(f"Set: {', '.join(group)}")
                else:
                    print(f"Error: {result.get('message', 'Unknown error')}")
            else:
                print("Invalid folder path.")

        elif choice == '3':
            if os.path.exists(REPORT_FILE):
                with open(REPORT_FILE, "r") as f:
                    print("\n" + f.read())
            else:
                print("No report found. Run organization first.")

        elif choice == '4':
            confirm = input("Are you sure you want to undo the last operation? (y/n): ")
            if confirm.lower() == 'y':
                result = undo_last_operation()
                if result["status"] == "success":
                    print(f"Undo complete. {result['undone_count']} files moved back.")
                else:
                    print(f"Error: {result.get('message', 'Unknown error')}")

        elif choice == '5':
            print("Exiting Smart File Organizer. Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main_menu()
