from .database import Base, engine, SessionLocal
from .card import Card
from .price_history import PriceHistory

# Crea le tabelle
Base.metadata.create_all(bind=engine)

__all__ = ["Base", "engine", "SessionLocal", "Card", "PriceHistory"] 