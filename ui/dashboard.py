from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QFrame, QPushButton, QGridLayout)
from PyQt6.QtCore import Qt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

from controllers.analytics_logic import AnalyticsController


# ΑΦΑΙΡΕΘΗΚΕ: from ui.tools.pricing_dialog import PricingCalculator

class DashboardTab(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.controller = AnalyticsController(session)
        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout()

        # --- Top Section: KPI Cards ---
        top_layout = QHBoxLayout()

        # KPI 1: Total Revenue
        self.rev_frame, self.rev_label = self.create_kpi_card("Συνολικά Έσοδα", "0.00 €", "#4CAF50")

        # KPI 2: Stock Value
        self.stock_frame, self.stock_label = self.create_kpi_card("Αξία Αποθήκης", "0.00 €", "#2196F3")

        # Προσθήκη στο Layout (χωρίς το κουμπί εργαλείου πλέον)
        top_layout.addWidget(self.rev_frame)
        top_layout.addWidget(self.stock_frame)
        top_layout.addStretch()  # Σπρώχνει τις κάρτες αριστερά

        main_layout.addLayout(top_layout)

        # --- Middle Section: Graphs ---
        graphs_layout = QHBoxLayout()

        # Graph 1: Bar Chart (Sales per Month)
        self.sales_canvas = MplCanvas(self, width=5, height=4, dpi=100)
        graphs_layout.addWidget(self.sales_canvas)

        # Graph 2: Pie Chart (Wine Types)
        self.pie_canvas = MplCanvas(self, width=4, height=4, dpi=100)
        graphs_layout.addWidget(self.pie_canvas)

        main_layout.addLayout(graphs_layout)

        # Refresh Button at bottom
        refresh_btn = QPushButton("Ανανέωση Dashboard")
        refresh_btn.clicked.connect(self.refresh_data)
        main_layout.addWidget(refresh_btn)

        self.setLayout(main_layout)
        self.refresh_data()

    def create_kpi_card(self, title, value, color):
        frame = QFrame()
        frame.setStyleSheet(f"background-color: {color}; border-radius: 10px;")
        layout = QVBoxLayout()

        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("color: white; font-size: 14px;")

        lbl_value = QLabel(value)
        lbl_value.setStyleSheet("color: white; font-size: 24px; font-weight: bold;")

        layout.addWidget(lbl_title)
        layout.addWidget(lbl_value)
        frame.setLayout(layout)

        return frame, lbl_value

    def refresh_data(self):
        # 1. Update KPIs
        rev = self.controller.get_total_revenue()
        stock = self.controller.get_total_stock_value()

        self.rev_label.setText(f"{rev:.2f} €")
        self.stock_label.setText(f"{stock:.2f} €")

        # 2. Update Bar Chart
        months, sales = self.controller.get_monthly_sales_data()
        self.sales_canvas.axes.clear()
        self.sales_canvas.axes.bar(months, sales, color='#4CAF50')
        self.sales_canvas.axes.set_title("Πωλήσεις ανά Μήνα (Έτος)")
        self.sales_canvas.axes.set_xlabel("Μήνας")
        self.sales_canvas.axes.set_ylabel("Ποσό (€)")
        self.sales_canvas.axes.set_xticks(range(1, 13))
        self.sales_canvas.draw()

        # 3. Update Pie Chart
        labels, sizes = self.controller.get_wine_type_distribution()
        self.pie_canvas.axes.clear()
        if sizes:
            self.pie_canvas.axes.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
            self.pie_canvas.axes.set_title("Κατανομή Αποθήκης (Είδος)")
        else:
            self.pie_canvas.axes.text(0.5, 0.5, "No Data", ha='center')
        self.pie_canvas.draw()


# Βοηθητική κλάση για Matplotlib στο PyQt
class MplCanvas(FigureCanvas):
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = fig.add_subplot(111)
        super(MplCanvas, self).__init__(fig)