from sqlalchemy import func, extract
from database.models import Transaction, Wine, TransactionItem
from datetime import datetime


class AnalyticsController:
    def __init__(self, session):
        self.session = session

    def get_total_stock_value(self):
        """Υπολογίζει τη συνολική αξία της αποθήκης (Ποσότητα * Κόστος)."""
        wines = self.session.query(Wine).all()
        total_value = sum(w.stock_quantity * w.cost_price for w in wines)
        return total_value

    def get_total_revenue(self):
        """Υπολογίζει τα συνολικά έσοδα από πωλήσεις (OUT)."""
        # Sum all transactions where type is OUT
        result = self.session.query(func.sum(Transaction.total_amount)) \
            .filter(Transaction.trans_type == 'OUT').scalar()
        return result if result else 0.0

    def get_monthly_sales_data(self):
        """Επιστρέφει τις πωλήσεις ανά μήνα για το τρέχον έτος."""
        current_year = datetime.now().year

        # Group by Month
        sales = self.session.query(
            extract('month', Transaction.date).label('month'),
            func.sum(Transaction.total_amount).label('total')
        ).filter(
            Transaction.trans_type == 'OUT',
            extract('year', Transaction.date) == current_year
        ).group_by('month').all()

        # Ετοιμασία λίστας με 0 για κάθε μήνα αρχικά
        data = {month: 0.0 for month in range(1, 13)}

        for s in sales:
            data[s.month] = s.total

        return list(data.keys()), list(data.values())  # (Months, Amounts)

    def get_wine_type_distribution(self):
        """Επιστρέφει το πλήθος φιαλών ανά τύπο κρασιού (για Pie Chart)."""
        results = self.session.query(
            Wine.wine_type,
            func.sum(Wine.stock_quantity)
        ).group_by(Wine.wine_type).all()

        labels = [r[0] for r in results if r[1] > 0]
        sizes = [r[1] for r in results if r[1] > 0]

        return labels, sizes