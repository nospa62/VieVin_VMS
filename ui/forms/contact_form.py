from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, QLineEdit,
                             QComboBox, QDialogButtonBox, QMessageBox, QTextEdit)
from database.models import Contact


class ContactForm(QDialog):
    def __init__(self, session, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Προσθήκη Επαφής")
        self.setFixedWidth(400)
        self.session = session

        layout = QVBoxLayout()
        form_layout = QFormLayout()

        # Inputs
        self.name_input = QLineEdit()
        self.person_input = QLineEdit()  # Υπεύθυνος

        self.category_input = QComboBox()
        self.category_input.addItems(
            ["Πελάτης-Κάβα", "Πελάτης-Εστίαση", "Πελάτης-Ιδιώτης", "Προμηθευτής", "Συνεργάτης"])

        self.phone_input = QLineEdit()
        self.email_input = QLineEdit()
        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(60)

        # Add rows
        form_layout.addRow("Επωνυμία:", self.name_input)
        form_layout.addRow("Υπεύθυνος:", self.person_input)
        form_layout.addRow("Κατηγορία:", self.category_input)
        form_layout.addRow("Τηλέφωνο:", self.phone_input)
        form_layout.addRow("Email:", self.email_input)
        form_layout.addRow("Σημειώσεις:", self.notes_input)

        layout.addLayout(form_layout)

        # Buttons
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.accepted.connect(self.save_contact)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)

        self.setLayout(layout)

    def save_contact(self):
        name = self.name_input.text()
        category = self.category_input.currentText()

        if not name:
            QMessageBox.warning(self, "Σφάλμα", "Η επωνυμία είναι υποχρεωτική!")
            return

        new_contact = Contact(
            name=name,
            contact_person=self.person_input.text(),
            category=category,
            phone=self.phone_input.text(),
            email=self.email_input.text(),
            notes=self.notes_input.toPlainText()
        )

        try:
            self.session.add(new_contact)
            self.session.commit()
            QMessageBox.information(self, "Επιτυχία", "Η επαφή αποθηκεύτηκε!")
            self.accept()
        except Exception as e:
            self.session.rollback()
            QMessageBox.critical(self, "Σφάλμα", f"Πρόβλημα κατά την αποθήκευση:\n{e}")