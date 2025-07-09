import logging
from datetime import datetime
from typing import List
from sqlalchemy.orm import Session
import sys
import os

# Aggiungi il path del backend al sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config import settings
from app.models.database import SessionLocal
from app.models.card import Card
from app.models.price_history import PriceHistory
from .cardtrader_service import CardTraderService
from .notification_service import NotificationService

logger = logging.getLogger(__name__)

class MonitorService:
    def __init__(self):
        self.cardtrader_service = CardTraderService()
        self.notification_service = NotificationService()
    
    def get_monitored_cards(self, db: Session) -> List[Card]:
        """Ottiene tutte le carte monitorate"""
        return db.query(Card).filter(Card.is_monitored == True).all()
    
    def update_card_price(self, db: Session, card: Card, new_price: float) -> bool:
        """Aggiorna il prezzo di una carta e salva lo storico"""
        try:
            old_price = card.current_price
            
            # Aggiorna il prezzo corrente
            card.current_price = new_price
            
            # Aggiorna min/max price
            if card.min_price is None or new_price < card.min_price:
                card.min_price = new_price
            if card.max_price is None or new_price > card.max_price:
                card.max_price = new_price
            
            # Salva lo storico del prezzo
            price_history = PriceHistory(
                card_id=card.id,
                price=new_price
            )
            db.add(price_history)
            
            # Calcola la variazione percentuale
            if old_price and old_price > 0:
                percentage_change = ((new_price - old_price) / old_price) * 100
                
                # Controlla se la variazione supera la soglia
                if abs(percentage_change) >= card.price_threshold:
                    self.notification_service.send_price_alert(
                        card_name=card.name,
                        old_price=old_price,
                        new_price=new_price,
                        set_name=card.set_name,
                        percentage_change=percentage_change
                    )
            
            db.commit()
            logger.info(f"Prezzo aggiornato per {card.name}: €{new_price:.2f}")
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"Errore nell'aggiornamento prezzo per {card.name}: {e}")
            return False
    
    def check_card_prices(self) -> None:
        """Controlla i prezzi di tutte le carte monitorate"""
        db = SessionLocal()
        try:
            cards = self.get_monitored_cards(db)
            logger.info(f"Controllando prezzi per {len(cards)} carte...")
            
            for card in cards:
                try:
                    # Ottieni il prezzo più basso da CardTrader
                    new_price = self.cardtrader_service.get_lowest_price(card.cardtrader_id)
                    
                    if new_price is not None:
                        self.update_card_price(db, card, new_price)
                    else:
                        logger.warning(f"Impossibile ottenere il prezzo per {card.name}")
                        
                except Exception as e:
                    logger.error(f"Errore nel controllo prezzo per {card.name}: {e}")
                    continue
            
            logger.info("Controllo prezzi completato")
            
        except Exception as e:
            logger.error(f"Errore generale nel controllo prezzi: {e}")
            self.notification_service.send_monitoring_error(str(e))
        finally:
            db.close()
    
    def add_card_to_monitor(self, cardtrader_id: str, name: str, set_name: str, 
                           rarity: str = "", condition: str = "NM", 
                           language: str = "English", price_threshold: float = 5.0) -> bool:
        """Aggiunge una carta al monitoraggio"""
        db = SessionLocal()
        try:
            # Controlla se la carta esiste già
            existing_card = db.query(Card).filter(Card.cardtrader_id == cardtrader_id).first()
            if existing_card:
                logger.warning(f"Carta {name} già presente nel monitoraggio")
                return False
            
            # Ottieni il prezzo iniziale
            initial_price = self.cardtrader_service.get_lowest_price(cardtrader_id)
            if initial_price is None:
                logger.error(f"Impossibile ottenere il prezzo iniziale per {name}")
                return False
            
            # Crea la nuova carta
            new_card = Card(
                cardtrader_id=cardtrader_id,
                name=name,
                set_name=set_name,
                rarity=rarity,
                condition=condition,
                language=language,
                current_price=initial_price,
                min_price=initial_price,
                max_price=initial_price,
                price_threshold=price_threshold
            )
            
            db.add(new_card)
            db.commit()
            
            logger.info(f"Carta {name} aggiunta al monitoraggio con prezzo €{initial_price:.2f}")
            
            # Notifica l'aggiunta
            self.notification_service.send_telegram_message(
                f"✅ <b>Nuova Carta Aggiunta</b>\n\n"
                f"📋 <b>Carta:</b> {name}\n"
                f"🎴 <b>Set:</b> {set_name}\n"
                f"💰 <b>Prezzo Iniziale:</b> €{initial_price:.2f}\n"
                f"🎯 <b>Soglia Notifica:</b> {price_threshold}%"
            )
            
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"Errore nell'aggiunta carta {name}: {e}")
            return False
        finally:
            db.close()
    
    def remove_card_from_monitor(self, card_id: int) -> bool:
        """Rimuove una carta dal monitoraggio"""
        db = SessionLocal()
        try:
            card = db.query(Card).filter(Card.id == card_id).first()
            if not card:
                logger.warning(f"Carta con ID {card_id} non trovata")
                return False
            
            card_name = card.name
            db.delete(card)
            db.commit()
            
            logger.info(f"Carta {card_name} rimossa dal monitoraggio")
            
            # Notifica la rimozione
            self.notification_service.send_telegram_message(
                f"❌ <b>Carta Rimossa</b>\n\n"
                f"📋 <b>Carta:</b> {card_name}\n"
                f"🎴 <b>Set:</b> {card.set_name}"
            )
            
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"Errore nella rimozione carta {card_id}: {e}")
            return False
        finally:
            db.close() 