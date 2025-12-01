from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime

# Η βάση για όλα τα μοντέλα μας
Base = declarative_base()


class Wine(Base):
    __tablename__ = 'wines'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)  # Ετικέτα
    winery = Column(String)  # Οινοποιείο
    vintage = Column(Integer)  # Χρονιά
    wine_type = Column(String)  # Λευκό, Κόκκινο, κλπ
    region = Column(String)  # Περιοχή/Χώρα
    cost_price = Column(Float, default=0.0)  # Τιμή κόστους (Weighted Average)
    stock_quantity = Column(Integer, default=0)  # Τρέχον απόθεμα

    # Σχέση με τις γραμμές συναλλαγών (για ιστορικό)
    transaction_items = relationship("TransactionItem", back_populates="wine")

    def __repr__(self):
        return f"<Wine(name='{self.name}', vintage={self.vintage}, stock={self.stock_quantity})>"


class Contact(Base):
    __tablename__ = 'contacts'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)  # Επωνυμία / Ονοματεπώνυμο
    contact_person = Column(String)  # Υπεύθυνος Επικοινωνίας
    category = Column(String, nullable=False)  # Πελάτης, Προμηθευτής, Συνεργάτης
    phone = Column(String)
    email = Column(String)
    notes = Column(Text)  # Σημειώσεις

    # Σχέση με τις συναλλαγές
    transactions = relationship("Transaction", back_populates="contact")

    def __repr__(self):
        return f"<Contact(name='{self.name}', category='{self.category}')>"


class Transaction(Base):
    __tablename__ = 'transactions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(DateTime, default=datetime.now)  # Ημερομηνία & Ώρα
    trans_type = Column(String, nullable=False)  # 'IN' (Εισαγωγή) ή 'OUT' (Πώληση)

    contact_id = Column(Integer, ForeignKey('contacts.id'))  # Ποιος Πελάτης/Προμηθευτής
    contact = relationship("Contact", back_populates="transactions")

    total_amount = Column(Float, default=0.0)  # Συνολική αξία παραστατικού
    extra_costs = Column(Float, default=0.0)  # Π.χ. Μεταφορικά/Εκτελωνιστικά (για IN)
    is_paid = Column(Boolean, default=False)  # Πληρωμένο ή όχι
    notes = Column(Text)  # Σημειώσεις

    items = relationship("TransactionItem", back_populates="transaction", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Transaction(id={self.id}, type='{self.trans_type}', total={self.total_amount})>"


class TransactionItem(Base):
    __tablename__ = 'transaction_items'

    id = Column(Integer, primary_key=True, autoincrement=True)

    transaction_id = Column(Integer, ForeignKey('transactions.id'))
    transaction = relationship("Transaction", back_populates="items")

    wine_id = Column(Integer, ForeignKey('wines.id'))
    wine = relationship("Wine", back_populates="transaction_items")

    quantity = Column(Integer, nullable=False)  # Ποσότητα κίνησης
    price_per_unit = Column(Float, nullable=False)  # Τιμή τη στιγμή της συναλλαγής
    is_sample = Column(Boolean, default=False)  # Αν είναι δείγμα (μόνο για OUT)

    def __repr__(self):
        return f"<Item(wine_id={self.wine_id}, qty={self.quantity}, price={self.price_per_unit})>"