from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base

class Card(Base):
    __tablename__ = "cards"
    
    id = Column(Integer, primary_key=True, index=True)
    cardtrader_id = Column(String, unique=True, index=True)
    name = Column(String, index=True)
    set_name = Column(String)
    rarity = Column(String)
    condition = Column(String, default="NM")  # NM, LP, MP, etc.
    language = Column(String, default="English")
    
    # Prezzi
    current_price = Column(Float)
    min_price = Column(Float)
    max_price = Column(Float)
    
    # Monitoraggio
    is_monitored = Column(Boolean, default=True)
    price_threshold = Column(Float, default=5.0)  # Percentuale di variazione per notifica
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relazioni
    price_history = relationship("PriceHistory", back_populates="card")
    
    def __repr__(self):
        return f"<Card(name='{self.name}', set='{self.set_name}', price={self.current_price})>" 