from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QTableWidget, QTableWidgetItem, QHeaderView)
from PyQt6.QtCore import Qt
from database.models import Wine
from ui.forms.wine_form import WineForm
from ui.forms.inbound_form import InboundForm  # <--- Σιγουρέψου ότι υπάρχει αυτό το import


class InventoryTab(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout()

        # --- Toolbar (Κουμπιά) ---
        btn_layout = QHBoxLayout()

        # 1. Κουμπί Νέο Κρασί
        self.add_btn = QPushButton(" + Νέο Κρασί")
        self.add_btn.clicked.connect(self.open_add_dialog)

        # 2. Κουμπί Παραλαβής (Αυτό έλειπε ή δεν προστέθηκε στο layout)
        self.inbound_btn = QPushButton(" 📦 Παραλαβή (Inbound)")
        self.inbound_btn.clicked.connect(self.open_inbound_dialog)

        # 3. Κουμπί Ανανέωσης
        self.refresh_btn = QPushButton(" Ανανέωση")
        self.refresh_btn.clicked.connect(self.load_data)

        # --- ΠΡΟΣΘΗΚΗ ΤΩΝ ΚΟΥΜΠΙΩΝ ΣΤΟ LAYOUT ---
        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.inbound_btn)  # <--- ΕΔΩ ΕΙΝΑΙ Η ΣΗΜΑΝΤΙΚΗ ΓΡΑΜΜΗ
        btn_layout.addWidget(self.refresh_btn)
        btn_layout.addStretch()

        layout.addLayout(btn_layout)

        # --- Πίνακας Δεδομένων (Table) ---
        self.table = QTableWidget()
        self.table.setColumnCount(7)  # Αυξήσαμε τις στήλες για να δείξουμε και την τιμή κόστους
        self.table.setHorizontalHeaderLabels(
            ["ID", "Ετικέτα", "Οινοποιείο", "Χρονιά", "Είδος", "Απόθεμα", "Κόστος (€)"])

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        layout.addWidget(self.table)
        self.setLayout(layout)

    def load_data(self):
        """Διαβάζει τα κρασιά από τη βάση και γεμίζει τον πίνακα."""
        self.table.setRowCount(0)

        wines = self.session.query(Wine).all()

        for row_idx, wine in enumerate(wines):
            self.table.insertRow(row_idx)

            self.table.setItem(row_idx, 0, QTableWidgetItem(str(wine.id)))
            self.table.setItem(row_idx, 1, QTableWidgetItem(wine.name))
            self.table.setItem(row_idx, 2, QTableWidgetItem(wine.winery))
            self.table.setItem(row_idx, 3, QTableWidgetItem(str(wine.vintage)))
            self.table.setItem(row_idx, 4, QTableWidgetItem(wine.wine_type))
            self.table.setItem(row_idx, 5, QTableWidgetItem(str(wine.stock_quantity)))
            self.table.setItem(row_idx, 6, QTableWidgetItem(f"{wine.cost_price:.2f}"))  # Εμφάνιση κόστους

    def open_add_dialog(self):
        dialog = WineForm(self.session, self)
        if dialog.exec():
            self.load_data()

    def open_inbound_dialog(self):
        """Ανοίγει τη φόρμα παραλαβής."""
        dialog = InboundForm(self.session, self)
        if dialog.exec():
            self.load_data()  # Ανανέωση λίστας μετά την παραλαβή