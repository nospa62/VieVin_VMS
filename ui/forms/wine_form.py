from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, QLineEdit,
                             QSpinBox, QComboBox, QDialogButtonBox, QMessageBox)
from database.models import Wine


class WineForm(QDialog):
    def __init__(self, session, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Προσθήκη Νέου Κρασιού")
        self.setFixedWidth(400)
        self.session = session  # Κρατάμε τη σύνδεση με τη βάση

        # Layouts
        layout = QVBoxLayout()
        form_layout = QFormLayout()

        # Inputs
        self.name_input = QLineEdit()
        self.winery_input = QLineEdit()

        self.vintage_input = QSpinBox()
        self.vintage_input.setRange(1900, 2100)
        self.vintage_input.setValue(2023)

        self.type_input = QComboBox()
        self.type_input.addItems(["Λευκό", "Κόκκινο", "Ροζέ", "Αφρώδες", "Orange", "Γλυκό"])

        self.region_input = QLineEdit()

        # Προσθήκη πεδίων στη φόρμα
        form_layout.addRow("Ετικέτα (Όνομα):", self.name_input)
        form_layout.addRow("Οινοποιείο:", self.winery_input)
        form_layout.addRow("Χρονιά:", self.vintage_input)
        form_layout.addRow("Είδος:", self.type_input)
        form_layout.addRow("Περιοχή:", self.region_input)

        layout.addLayout(form_layout)

        # Κουμπιά (Save / Cancel)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.accepted.connect(self.save_wine)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)

        self.setLayout(layout)

    def save_wine(self):
        # 1. Παίρνουμε τα δεδομένα από τα inputs
        name = self.name_input.text()
        winery = self.winery_input.text()
        vintage = self.vintage_input.value()
        w_type = self.type_input.currentText()
        region = self.region_input.text()

        if not name:
            QMessageBox.warning(self, "Σφάλμα", "Το όνομα του κρασιού είναι υποχρεωτικό!")
            return

        # 2. Δημιουργούμε το αντικείμενο Wine
        new_wine = Wine(
            name=name,
            winery=winery,
            vintage=vintage,
            wine_type=w_type,
            region=region,
            stock_quantity=0,  # Αρχικό απόθεμα 0
            cost_price=0.0  # Αρχική τιμή 0
        )

        # 3. Αποθήκευση στη βάση
        try:
            self.session.add(new_wine)
            self.session.commit()
            QMessageBox.information(self, "Επιτυχία", "Το κρασί αποθηκεύτηκε!")
            self.accept()  # Κλείνει το παράθυρο και επιστρέφει θετικό αποτέλεσμα
        except Exception as e:
            self.session.rollback()  # Αν γίνει λάθος, ακυρώνουμε την εγγραφή
            QMessageBox.critical(self, "Σφάλμα", f"Πρόβλημα κατά την αποθήκευση:\n{e}")