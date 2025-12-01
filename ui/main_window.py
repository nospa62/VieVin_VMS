from PyQt6.QtWidgets import QMainWindow, QTabWidget, QWidget, QVBoxLayout, QLabel
from PyQt6.QtGui import QAction
from ui.inventory_tab import InventoryTab  # <--- ΝΕΟ IMPORT
from ui.contacts_tab import ContactsTab  # <--- ΠΡΟΣΘΗΚΗ ΑΥΤΟΥ
from ui.sales_tab import SalesTab # <--- ΝΕΟ
from ui.dashboard import DashboardTab # <--- ΝΕΟ


class MainWindow(QMainWindow):
    def __init__(self, session):  # <--- Τώρα ζητάει το session
        super().__init__()
        self.session = session  # <--- Το αποθηκεύουμε

        self.setWindowTitle("VieVin Management System")
        self.setGeometry(100, 100, 1280, 720)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        # Δημιουργία των Tabs
        self.dashboard_tab = DashboardTab(self.session)
        # ΕΔΩ Η ΑΛΛΑΓΗ: Χρησιμοποιούμε την κλάση InventoryTab που φτιάξαμε
        self.inventory_tab = InventoryTab(self.session)

        self.sales_tab = SalesTab(self.session)  # <--- ΑΛΛΑΓΗ (Αντί για QWidget)

        self.contacts_tab = ContactsTab(self.session)  # <--- ΑΛΛΑΓΗ ΕΔΩ (Αντί για QWidget)

        # Προσθήκη Tabs
        self.tabs.addTab(self.dashboard_tab, "Dashboard")
        self.tabs.addTab(self.inventory_tab, "Αποθήκη (Wines)")
        self.tabs.addTab(self.sales_tab, "Πωλήσεις")
        self.tabs.addTab(self.contacts_tab, "Επαφές (CRM)")

        # Setup για τα υπόλοιπα (placeholder)
        self.setup_dashboard_ui()
        self.setup_sales_ui()
        self.setup_contacts_ui()
        self.create_menu_bar()

    # ... (Οι υπόλοιπες μέθοδοι create_menu_bar, setup_dashboard_ui κλπ μένουν ίδιες) ...
    def create_menu_bar(self):
        menu_bar = self.menuBar()
        file_menu = menu_bar.addMenu("Αρχείο")
        exit_action = QAction("Έξοδος", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

    def setup_dashboard_ui(self):
        layout = QVBoxLayout()
        label = QLabel("Dashboard Placeholder")
        layout.addWidget(label)
        self.dashboard_tab.setLayout(layout)

    def setup_sales_ui(self):
        layout = QVBoxLayout()
        label = QLabel("Sales Placeholder")
        layout.addWidget(label)
        self.sales_tab.setLayout(layout)

    def setup_contacts_ui(self):
        layout = QVBoxLayout()
        label = QLabel("Contacts Placeholder")
        layout.addWidget(label)
        self.contacts_tab.setLayout(layout)