import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import Base

# Ορίζουμε το όνομα του αρχείου της βάσης
DB_FOLDER = "data"
DB_NAME = "vievin_db.sqlite"


def get_db_path():
    # Εξασφαλίζουμε ότι ο φάκελος data υπάρχει
    if not os.path.exists(DB_FOLDER):
        os.makedirs(DB_FOLDER)
    return os.path.join(DB_FOLDER, DB_NAME)


def initialize_database():
    """Δημιουργεί τη βάση δεδομένων και τους πίνακες."""
    db_path = get_db_path()
    db_url = f"sqlite:///{db_path}"

    # Δημιουργία του Engine
    engine = create_engine(db_url, echo=True)  # echo=True για να βλέπουμε τα SQL logs στην αρχή

    # Δημιουργία όλων των πινάκων που ορίσαμε στο models.py
    Base.metadata.create_all(engine)

    # Δημιουργία Session Factory
    Session = sessionmaker(bind=engine)

    print(f"Database initialized successfully at: {db_path}")
    return Session