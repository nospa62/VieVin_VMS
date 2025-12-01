from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QTableWidget, QTableWidgetItem, QHeaderView)
from database.models import Transaction, Contact
from ui.forms.sales_form import SalesForm


class SalesTab(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()

        # Toolbar
        btn_layout = QHBoxLayout()
        self.new_sale_btn = QPushButton(" + Νέα Πώληση")
        self.new_sale_btn.clicked.connect(self.open_sales_dialog)

        self.refresh_btn = QPushButton(" Ανανέωση")
        self.refresh_btn.clicked.connect(self.load_data)

        btn_layout.addWidget(self.new_sale_btn)
        btn_layout.addWidget(self.refresh_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Ημερομηνία", "Πελάτης", "Ποσό (€)", "Κατάσταση"])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        layout.addWidget(self.table)
        self.setLayout(layout)

        self.load_data()

    def load_data(self):
        self.table.setRowCount(0)
        # Φέρνουμε μόνο τις πωλήσεις (OUT)
        sales = self.session.query(Transaction).filter(Transaction.trans_type == 'OUT').order_by(
            Transaction.date.desc()).all()

        for row_idx, sale in enumerate(sales):
            self.table.insertRow(row_idx)

            contact_name = sale.contact.name if sale.contact else "-"
            status = "Πληρωμένο" if sale.is_paid else "Εκκρεμεί"

            self.table.setItem(row_idx, 0, QTableWidgetItem(str(sale.id)))
            self.table.setItem(row_idx, 1, QTableWidgetItem(sale.date.strftime("%d/%m/%Y")))
            self.table.setItem(row_idx, 2, QTableWidgetItem(contact_name))
            self.table.setItem(row_idx, 3, QTableWidgetItem(f"{sale.total_amount:.2f} €"))
            self.table.setItem(row_idx, 4, QTableWidgetItem(status))

    def open_sales_dialog(self):
        dialog = SalesForm(self.session, self)
        if dialog.exec():
            self.load_data()