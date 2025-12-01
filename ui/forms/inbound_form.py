from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
                             QLabel, QComboBox, QDoubleSpinBox, QSpinBox,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox, QDateEdit)
from PyQt6.QtCore import QDate, Qt
from database.models import Wine, Contact, Transaction, TransactionItem
from controllers.inventory_logic import calculate_new_weighted_average, allocate_extra_costs


class InboundForm(QDialog):
    def __init__(self, session, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Νέα Παραλαβή Εμπορευμάτων")
        self.resize(900, 600)
        self.session = session

        # Λίστες για dropdowns
        self.all_wines = self.session.query(Wine).all()
        self.all_suppliers = self.session.query(Contact).filter(Contact.category == "Προμηθευτής").all()

        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout()

        # --- Section 1: Header (Προμηθευτής, Ημ/νία) ---
        header_layout = QHBoxLayout()

        self.supplier_combo = QComboBox()
        for s in self.all_suppliers:
            self.supplier_combo.addItem(s.name, s.id)  # Αποθηκεύουμε το ID ως data

        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)

        header_layout.addWidget(QLabel("Προμηθευτής:"))
        header_layout.addWidget(self.supplier_combo)
        header_layout.addWidget(QLabel("Ημερομηνία:"))
        header_layout.addWidget(self.date_edit)

        main_layout.addLayout(header_layout)

        # --- Section 2: Items Table (Τα κρασιά της παραλαβής) ---
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Κρασί", "Ποσότητα (Φιάλες)", "Τιμή Αγοράς (€)", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)

        main_layout.addWidget(self.table)

        # Buttons για προσθήκη γραμμής
        btn_add_row = QPushButton("+ Προσθήκη Γραμμής")
        btn_add_row.clicked.connect(self.add_row)
        main_layout.addWidget(btn_add_row)

        # --- Section 3: Extra Costs (Μεταφορικά) ---
        costs_layout = QFormLayout()
        self.transport_input = QDoubleSpinBox()
        self.transport_input.setRange(0, 10000)
        self.transport_input.setSuffix(" €")

        costs_layout.addRow("Συνολικά Μεταφορικά/Εκτελωνιστικά:", self.transport_input)
        main_layout.addLayout(costs_layout)

        # --- Footer: Save Button ---
        self.save_btn = QPushButton("Ολοκλήρωση Παραλαβής & Υπολογισμός Κόστους")
        self.save_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; padding: 10px;")
        self.save_btn.clicked.connect(self.save_transaction)
        main_layout.addWidget(self.save_btn)

        self.setLayout(main_layout)

        # Προσθήκη μίας αρχικής γραμμής
        self.add_row()

    def add_row(self):
        row = self.table.rowCount()
        self.table.insertRow(row)

        # 1. Dropdown Κρασιών
        combo = QComboBox()
        for w in self.all_wines:
            combo.addItem(f"{w.name} ({w.vintage})", w.id)
        self.table.setCellWidget(row, 0, combo)

        # 2. Ποσότητα
        qty_spin = QSpinBox()
        qty_spin.setRange(1, 10000)
        self.table.setCellWidget(row, 1, qty_spin)

        # 3. Τιμή Αγοράς
        price_spin = QDoubleSpinBox()
        price_spin.setRange(0.01, 10000)
        price_spin.setPrefix("€ ")
        self.table.setCellWidget(row, 2, price_spin)

        # 4. Delete Button
        del_btn = QPushButton("X")
        del_btn.setStyleSheet("color: red;")
        del_btn.clicked.connect(
            lambda: self.table.removeRow(row))  # Προσοχή: αυτό είναι απλοϊκό, αλλά δουλεύει για τώρα
        self.table.setCellWidget(row, 3, del_btn)

    def save_transaction(self):
        # 1. Συλλογή Δεδομένων
        supplier_idx = self.supplier_combo.currentIndex()
        if supplier_idx < 0:
            QMessageBox.warning(self, "Λάθος", "Επιλέξτε προμηθευτή!")
            return

        supplier_id = self.supplier_combo.itemData(supplier_idx)
        extra_costs = self.transport_input.value()

        # Υπολογισμός συνολικών φιαλών για κατανομή κόστους
        total_bottles = 0
        items_data = []  # Λίστα για προσωρινή αποθήκευση

        rows = self.table.rowCount()
        for r in range(rows):
            combo = self.table.cellWidget(r, 0)
            qty_spin = self.table.cellWidget(r, 1)
            price_spin = self.table.cellWidget(r, 2)

            # Έλεγχος αν υπάρχουν widgets (μπορεί να διαγράφηκαν)
            if not combo or not qty_spin: continue

            wine_id = combo.itemData(combo.currentIndex())
            qty = qty_spin.value()
            price = price_spin.value()

            total_bottles += qty
            items_data.append({'wine_id': wine_id, 'qty': qty, 'price': price})

        if total_bottles == 0:
            QMessageBox.warning(self, "Λάθος", "Δεν έχετε εισάγει ποσότητες!")
            return

        # 2. Υπολογισμός Επιπλέον Κόστους ανά Φιάλη
        cost_per_bottle = allocate_extra_costs(extra_costs, total_bottles)

        try:
            # 3. Δημιουργία Transaction Header
            new_trans = Transaction(
                trans_type='IN',
                contact_id=supplier_id,
                date=self.date_edit.date().toPyDate(),
                extra_costs=extra_costs,
                total_amount=0  # Θα το υπολογίσουμε στο loop
            )
            self.session.add(new_trans)
            self.session.flush()  # Για να πάρει ID το transaction

            grand_total = 0

            # 4. Επεξεργασία κάθε γραμμής
            for item in items_data:
                wine = self.session.query(Wine).get(item['wine_id'])

                # Η τελική τιμή κόστους αυτής της παρτίδας (Τιμή Αγοράς + Μεταφορικά)
                final_batch_cost = item['price'] + cost_per_bottle

                # Υπολογισμός Νέου Μέσου Σταθμικού Όρου για το κρασί
                new_wac = calculate_new_weighted_average(
                    old_qty=wine.stock_quantity,
                    old_cost=wine.cost_price,
                    new_qty=item['qty'],
                    new_cost=final_batch_cost
                )

                # Ενημέρωση Κρασιού
                wine.stock_quantity += item['qty']
                wine.cost_price = new_wac

                # Δημιουργία Transaction Item (Ιστορικό)
                trans_item = TransactionItem(
                    transaction_id=new_trans.id,
                    wine_id=wine.id,
                    quantity=item['qty'],
                    price_per_unit=item['price']  # Εδώ κρατάμε την Ex-Works τιμή για ιστορικούς λόγους
                )
                self.session.add(trans_item)

                grand_total += (item['qty'] * item['price'])

            # Ενημέρωση συνόλου (συν μεταφορικά)
            new_trans.total_amount = grand_total + extra_costs

            self.session.commit()
            QMessageBox.information(self, "Επιτυχία", "Η παραλαβή καταχωρήθηκε και οι τιμές ενημερώθηκαν!")
            self.accept()

        except Exception as e:
            self.session.rollback()
            QMessageBox.critical(self, "Σφάλμα", f"Αποτυχία παραλαβής:\n{e}")