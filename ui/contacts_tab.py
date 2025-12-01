from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QTableWidget, QTableWidgetItem, QHeaderView)
from database.models import Contact
from ui.forms.contact_form import ContactForm


class ContactsTab(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout()

        # Toolbar
        btn_layout = QHBoxLayout()
        self.add_btn = QPushButton(" + Νέα Επαφή")
        self.add_btn.clicked.connect(self.open_add_dialog)

        self.refresh_btn = QPushButton(" Ανανέωση")
        self.refresh_btn.clicked.connect(self.load_data)

        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.refresh_btn)
        btn_layout.addStretch()

        layout.addLayout(btn_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Επωνυμία", "Κατηγορία", "Τηλέφωνο", "Email"])

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        layout.addWidget(self.table)
        self.setLayout(layout)

    def load_data(self):
        self.table.setRowCount(0)
        contacts = self.session.query(Contact).all()

        for row_idx, c in enumerate(contacts):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(str(c.id)))
            self.table.setItem(row_idx, 1, QTableWidgetItem(c.name))
            self.table.setItem(row_idx, 2, QTableWidgetItem(c.category))
            self.table.setItem(row_idx, 3, QTableWidgetItem(c.phone))
            self.table.setItem(row_idx, 4, QTableWidgetItem(c.email))

    def open_add_dialog(self):
        dialog = ContactForm(self.session, self)
        if dialog.exec():
            self.load_data()