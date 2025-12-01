from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
                             QLabel, QComboBox, QDoubleSpinBox, QSpinBox,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox, QDateEdit, QCheckBox)
from PyQt6.QtCore import QDate, Qt
from database.models import Wine, Contact, Transaction, TransactionItem
from controllers.sales_logic import validate_stock


class SalesForm(QDialog):
    def __init__(self, session, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Νέα Πώληση / Παραγγελία")
        self.resize(1000, 650)
        self.session = session

        # Φόρτωση δεδομένων
        self.all_wines = self.session.query(Wine).filter(Wine.stock_quantity > 0).all()  # Φέρνουμε μόνο όσα έχουν στοκ
        self.all_customers = self.session.query(Contact).filter(Contact.category.like("Πελάτης%")).all()

        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout()

        # --- Header ---
        header_layout = QHBoxLayout()

        self.customer_combo = QComboBox()
        for c in self.all_customers:
            self.customer_combo.addItem(c.name, c.id)

        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)

        self.paid_checkbox = QCheckBox("Εξοφλήθηκε;")

        header_layout.addWidget(QLabel("Πελάτης:"))
        header_layout.addWidget(self.customer_combo)
        header_layout.addWidget(QLabel("Ημερομηνία:"))
        header_layout.addWidget(self.date_edit)
        header_layout.addWidget(self.paid_checkbox)

        main_layout.addLayout(header_layout)

        # --- Items Table ---
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["Κρασί (Διαθέσιμα)", "Ποσότητα", "Τιμή Μονάδος (€)", "Δείγμα;", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)

        main_layout.addWidget(self.table)

        btn_add_row = QPushButton("+ Προσθήκη Προϊόντος")
        btn_add_row.clicked.connect(self.add_row)
        main_layout.addWidget(btn_add_row)

        # --- Footer ---
        self.save_btn = QPushButton("Καταχώρηση Πώλησης")
        self.save_btn.setStyleSheet("background-color: #2196F3; color: white; font-weight: bold; padding: 10px;")
        self.save_btn.clicked.connect(self.save_sales)
        main_layout.addWidget(self.save_btn)

        self.setLayout(main_layout)
        self.add_row()

    def add_row(self):
        row = self.table.rowCount()
        self.table.insertRow(row)

        # 1. Wine Selection (Εμφανίζουμε και το απόθεμα στο όνομα)
        combo = QComboBox()
        for w in self.all_wines:
            combo.addItem(f"{w.name} (Stock: {w.stock_quantity})", w.id)
        self.table.setCellWidget(row, 0, combo)

        # 2. Quantity
        qty_spin = QSpinBox()
        qty_spin.setRange(1, 1000)
        self.table.setCellWidget(row, 1, qty_spin)

        # 3. Price
        price_spin = QDoubleSpinBox()
        price_spin.setRange(0.00, 10000)  # Επιτρέπουμε το 0
        price_spin.setPrefix("€ ")
        self.table.setCellWidget(row, 2, price_spin)

        # 4. Is Sample Checkbox
        sample_chk = QCheckBox()
        # Όταν τσεκαριστεί το Sample, μηδενίζει την τιμή
        sample_chk.stateChanged.connect(lambda state, p=price_spin: p.setValue(0.0) if state else None)
        # Κεντράρισμα του checkbox
        chk_widget = QDialog()  # Dummy widget για layout
        chk_layout = QHBoxLayout(chk_widget)
        chk_layout.addWidget(sample_chk)
        chk_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        chk_layout.setContentsMargins(0, 0, 0, 0)
        self.table.setCellWidget(row, 3, chk_widget)

        # Αποθηκεύουμε το checkbox κάπου για να το βρούμε μετά (hacky way via property)
        chk_widget.checkbox = sample_chk

        # 5. Delete
        del_btn = QPushButton("X")
        del_btn.setStyleSheet("color: red;")
        del_btn.clicked.connect(lambda: self.table.removeRow(row))
        self.table.setCellWidget(row, 4, del_btn)

    def save_sales(self):
        # 1. Συλλογή Στοιχείων
        customer_idx = self.customer_combo.currentIndex()
        if customer_idx < 0: return
        customer_id = self.customer_combo.itemData(customer_idx)

        items_data = []
        total_amount = 0

        rows = self.table.rowCount()
        for r in range(rows):
            combo = self.table.cellWidget(r, 0)
            qty_spin = self.table.cellWidget(r, 1)
            price_spin = self.table.cellWidget(r, 2)
            chk_widget = self.table.cellWidget(r, 3)

            if not combo: continue

            wine_id = combo.itemData(combo.currentIndex())
            qty = qty_spin.value()
            price = price_spin.value()
            is_sample = chk_widget.checkbox.isChecked()

            # Έλεγχος Αποθέματος Live
            wine_obj = self.session.query(Wine).get(wine_id)
            if not validate_stock(wine_obj.stock_quantity, qty):
                QMessageBox.warning(self, "Σφάλμα Αποθέματος",
                                    f"Δεν επαρκεί το απόθεμα για το κρασί:\n{wine_obj.name}\n"
                                    f"Ζητούμενα: {qty}, Διαθέσιμα: {wine_obj.stock_quantity}")
                return

            items_data.append({
                'wine': wine_obj,
                'qty': qty,
                'price': price,
                'is_sample': is_sample
            })

            total_amount += (qty * price)

        if not items_data:
            QMessageBox.warning(self, "Προσοχή", "Δεν έχετε προσθέσει προϊόντα.")
            return

        # 2. Καταχώρηση στη Βάση
        try:
            new_trans = Transaction(
                trans_type='OUT',
                contact_id=customer_id,
                date=self.date_edit.date().toPyDate(),
                total_amount=total_amount,
                is_paid=self.paid_checkbox.isChecked()
            )
            self.session.add(new_trans)
            self.session.flush()

            for item in items_data:
                # Μείωση Αποθέματος
                item['wine'].stock_quantity -= item['qty']

                # Δημιουργία Γραμμής
                trans_item = TransactionItem(
                    transaction_id=new_trans.id,
                    wine_id=item['wine'].id,
                    quantity=item['qty'],
                    price_per_unit=item['price'],
                    is_sample=item['is_sample']
                )
                self.session.add(trans_item)

            self.session.commit()
            QMessageBox.information(self, "Επιτυχία", f"Η πώληση καταχωρήθηκε!\nΣύνολο: {total_amount:.2f}€")
            self.accept()

        except Exception as e:
            self.session.rollback()
            QMessageBox.critical(self, "Σφάλμα", f"Αποτυχία πώλησης:\n{e}")