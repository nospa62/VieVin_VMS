import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPalette, QColor
from PyQt6.QtCore import Qt

from database.db_manager import initialize_database, get_db_path
from ui.main_window import MainWindow
from utils.backup_handler import perform_backup

# --- ΡΥΘΜΙΣΕΙΣ BACKUP ---
# Εδώ μπορείς να βάλεις τη διαδρομή του OneDrive σου.
# Π.χ. r"C:\Users\Name\OneDrive\VieVin_Backups"
# Προς το παρόν το βάζω σε φάκελο 'backups' μέσα στο project.
BACKUP_DIR = os.path.join(os.getcwd(), "backups")


def set_dark_theme(app):
    """Εφαρμόζει Dark Theme χρησιμοποιώντας το Fusion style."""
    app.setStyle("Fusion")

    palette = QPalette()

    # Χρώματα (Dark Grey / Black logic)
    palette.setColor(QPalette.ColorRole.Window, QColor(53, 53, 53))
    palette.setColor(QPalette.ColorRole.WindowText, Qt.GlobalColor.white)

    palette.setColor(QPalette.ColorRole.Base, QColor(25, 25, 25))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(53, 53, 53))

    palette.setColor(QPalette.ColorRole.ToolTipBase, Qt.GlobalColor.white)
    palette.setColor(QPalette.ColorRole.ToolTipText, Qt.GlobalColor.white)

    palette.setColor(QPalette.ColorRole.Text, Qt.GlobalColor.white)

    palette.setColor(QPalette.ColorRole.Button, QColor(53, 53, 53))
    palette.setColor(QPalette.ColorRole.ButtonText, Qt.GlobalColor.white)
    palette.setColor(QPalette.ColorRole.BrightText, Qt.GlobalColor.red)

    palette.setColor(QPalette.ColorRole.Link, QColor(42, 130, 218))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(42, 130, 218))
    palette.setColor(QPalette.ColorRole.HighlightedText, Qt.GlobalColor.black)

    app.setPalette(palette)


def main():
    print("--- VieVin VMS Starting ---")

    # 1. Setup Database
    try:
        Session = initialize_database()
        session = Session()
        print("Database connected.")
    except Exception as e:
        print(f"Database Error: {e}")
        return

    # 2. Setup GUI Application
    app = QApplication(sys.argv)

    # Εφαρμογή Dark Theme
    set_dark_theme(app)

    # 3. Start Window
    window = MainWindow(session)
    window.show()

    # 4. App Loop
    exit_code = app.exec()

    # 5. Cleanup & Backup (Τρέχει όταν κλείσει το παράθυρο)
    print("Shutting down...")
    session.close()

    # Εκτέλεση Backup
    db_path = get_db_path()
    print(f"Backing up database from: {db_path}")
    perform_backup(db_path, BACKUP_DIR)

    sys.exit(exit_code)


if __name__ == "__main__":
    main()