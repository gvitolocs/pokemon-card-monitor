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
    
    def check_card_prices(self) -> dict:
        """Controlla i prezzi di tutte le carte monitorate (SOLO CardTrader Zero)"""
        db = SessionLocal()
        stats = {
            "cards_checked": 0,
            "offers_found": 0,
            "notifications_sent": 0
        }
        
        try:
            cards = self.get_monitored_cards(db)
            stats["cards_checked"] = len(cards)
            logger.info(f"Controllando prezzi CardTrader Zero per {len(cards)} carte...")
            
            for card in cards:
                try:
                    # Ottieni il prezzo più basso SOLO da CardTrader Zero
                    cardtrader_zero_product = self.cardtrader_service.get_lowest_price_cardtrader_zero(card.cardtrader_id)
                    
                    if cardtrader_zero_product:
                        new_price = cardtrader_zero_product["price"]
                        stats["offers_found"] += 1
                        
                        # Controlla se il prezzo è sotto la soglia (≤ €1.00 per default)
                        price_threshold = getattr(card, 'price_threshold', 1.0)  # Default €1.00
                        
                        if new_price <= price_threshold:
                            # Invia notifica per offerta CardTrader Zero sotto soglia
                            self.notification_service.send_cardtrader_zero_alert(
                                card_name=card.name,
                                price=new_price,
                                seller=cardtrader_zero_product["seller"],
                                set_name=card.set_name,
                                condition=cardtrader_zero_product["condition"],
                                language=cardtrader_zero_product["language"],
                                foil=cardtrader_zero_product["foil"],
                                graded=cardtrader_zero_product["graded"],
                                product_id=str(cardtrader_zero_product["product_id"])
                            )
                            
                            stats["notifications_sent"] += 1
                            logger.info(f"Notifica inviata per {card.name} - €{new_price:.2f} (CardTrader Zero)")
                        
                        # Aggiorna il prezzo nel database
                        self.update_card_price(db, card, new_price)
                    else:
                        logger.info(f"Nessuna inserzione CardTrader Zero trovata per {card.name} (blueprint: {card.cardtrader_id})")
                        
                except Exception as e:
                    logger.error(f"Errore nel controllo prezzo CardTrader Zero per {card.name}: {e}")
                    continue
            
            logger.info("Controllo prezzi CardTrader Zero completato")
            
        except Exception as e:
            logger.error(f"Errore generale nel controllo prezzi CardTrader Zero: {e}")
            self.notification_service.send_monitoring_error(str(e))
        finally:
            db.close()
        
        return stats
    
    def add_card_to_monitor(self, cardtrader_id: str, name: str, set_name: str, 
                           rarity: str = "", condition: str = "NM", 
                           language: str = "English", price_threshold: float = 1.0) -> bool:
        """Aggiunge una carta al monitoraggio (soglia prezzo CardTrader Zero)"""
        db = SessionLocal()
        try:
            # Controlla se la carta esiste già
            existing_card = db.query(Card).filter(Card.cardtrader_id == cardtrader_id).first()
            if existing_card:
                logger.warning(f"Carta {name} già presente nel monitoraggio")
                return False
            
            # Ottieni il prezzo iniziale SOLO da CardTrader Zero
            initial_product = self.cardtrader_service.get_lowest_price_cardtrader_zero(cardtrader_id)
            if initial_product:
                initial_price = initial_product["price"]
            else:
                initial_price = None
                logger.warning(f"Nessuna inserzione CardTrader Zero trovata per {name}, prezzo iniziale impostato a None")
            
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
                price_threshold=price_threshold  # Soglia in euro (es. 1.0 = €1.00)
            )
            
            db.add(new_card)
            db.commit()
            
            if initial_price:
                logger.info(f"Carta {name} aggiunta al monitoraggio CardTrader Zero con prezzo €{initial_price:.2f}")
                # Notifica l'aggiunta via email
                self.notification_service.send_email(
                    f"✅ Nuova Carta Aggiunta (CardTrader Zero)",
                    f"""
                    <h2>✅ Nuova Carta Aggiunta (CardTrader Zero)</h2>
                    <p><strong>Carta:</strong> {name}</p>
                    <p><strong>Set:</strong> {set_name}</p>
                    <p><strong>Prezzo Iniziale:</strong> €{initial_price:.2f}</p>
                    <p><strong>Soglia Notifica:</strong> ≤€{price_threshold:.2f}</p>
                    """
                )
            else:
                logger.info(f"Carta {name} aggiunta al monitoraggio CardTrader Zero (nessun prezzo iniziale)")
                self.notification_service.send_email(
                    f"✅ Nuova Carta Aggiunta (CardTrader Zero)",
                    f"""
                    <h2>✅ Nuova Carta Aggiunta (CardTrader Zero)</h2>
                    <p><strong>Carta:</strong> {name}</p>
                    <p><strong>Set:</strong> {set_name}</p>
                    <p><strong>Prezzo Iniziale:</strong> Nessuna inserzione CardTrader Zero</p>
                    <p><strong>Soglia Notifica:</strong> ≤€{price_threshold:.2f}</p>
                    """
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
            
            # Notifica la rimozione via email
            self.notification_service.send_email(
                f"❌ Carta Rimossa dal Monitoraggio",
                f"""
                <h2>❌ Carta Rimossa dal Monitoraggio</h2>
                <p><strong>Carta:</strong> {card_name}</p>
                <p><strong>Set:</strong> {card.set_name}</p>
                """
            )
            
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"Errore nella rimozione carta {card_id}: {e}")
            return False
        finally:
            db.close() 