from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base

class PriceHistory(Base):
    __tablename__ = "price_history"
    
    id = Column(Integer, primary_key=True, index=True)
    card_id = Column(Integer, ForeignKey("cards.id"))
    price = Column(Float)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relazione con la carta
    card = relationship("Card", back_populates="price_history")
    
    def __repr__(self):
        return f"<PriceHistory(card_id={self.card_id}, price={self.price}, timestamp={self.timestamp})>" 