import os
import shutil
from datetime import datetime

def perform_backup(db_path, backup_folder):
    """
    Αντιγράφει το αρχείο της βάσης στο φάκελο backup προσθέτοντας timestamp.
    """
    if not os.path.exists(db_path):
        print("Database file not found, skipping backup.")
        return

    # Δημιουργία φακέλου backup αν δεν υπάρχει
    if not os.path.exists(backup_folder):
        try:
            os.makedirs(backup_folder)
        except OSError as e:
            print(f"Error creating backup directory: {e}")
            return

    # Δημιουργία ονόματος αρχείου: backup_vievin_20231025_153000.sqlite
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"backup_vievin_{timestamp}.sqlite"
    destination = os.path.join(backup_folder, filename)

    try:
        shutil.copy2(db_path, destination)
        print(f"Backup successful: {destination}")
    except Exception as e:
        print(f"Backup failed: {e}")