import os
import sys

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from app.db import Database
from app import features, ui

MENU = {
    "1": ("Search Lectures",              features.search_lectures),
    "2": ("Manage Lecture Participants",  features.manage_participants),
    "3": ("Grade Student for Exam",       features.grade_student),
    "4": ("Check Person Connection",      features.check_person_connection),
    "5": ("Find Shortest Paths",          features.find_any_path),
    "6": ("Delete Node",                  features.delete_node_feature),
    "7": ("View Deletion Notifications",  features.view_notifications),
    "0": ("Exit",                         None),
}

def print_menu():
    print("\n=== University DB - Main Menu ===")
    for key, (label, _) in MENU.items():
        print(f"  {key}. {label}")

def main():
    uri      = os.getenv("NEO4J_URI",      "bolt://localhost:7687")
    username = os.getenv("NEO4J_USERNAME",  "neo4j")
    password = os.getenv("NEO4J_PASSWORD",  "")

    if not password:
        import getpass
        password = getpass.getpass("Neo4j password: ")

    print(f"\nConnecting to {uri} as {username} ...")
    db = Database(uri, username, password)

    if not db.verify_connection():
        ui.error("Cannot reach the database. Check your URI, username, and password.")
        sys.exit(1)

    ui.success("Connected!\n")

    try:
        while True:
            print_menu()
            choice = input("\nChoice [0]: ").strip() or "0"
            print()

            if choice not in MENU:
                ui.error("Invalid choice.")
                continue

            if choice == "0":
                ui.info("Goodbye.")
                break

            _, handler = MENU[choice]
            try:
                handler(db)
            except KeyboardInterrupt:
                ui.info("\nReturning to menu...")
            except Exception as exc:
                ui.error(f"Unexpected error: {exc}")

            print()
    finally:
        db.close()

if __name__ == "__main__":
    main()
