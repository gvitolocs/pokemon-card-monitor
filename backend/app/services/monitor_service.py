import logging
from datetime import datetime
from typing import List
import sys
import os

# Aggiungi il path del backend al sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config import settings
from app.services.cardtrader_service import CardTraderService
from app.services.notification_service import NotificationService

logger = logging.getLogger(__name__)

class MonitorService:
    def __init__(self):
        self.cardtrader_service = CardTraderService()
        self.notification_service = NotificationService()
        # Blueprint IDs da monitorare (statici)
        self.monitored_blueprint_ids = [275762, 316749]
        self.price_threshold = 1.00  # Euro

    def check_card_prices(self):
        logger.info("Avvio controllo prezzi per CardTrader Zero...")
        for blueprint_id in self.monitored_blueprint_ids:
            try:
                offers = self.cardtrader_service.get_marketplace_offers(blueprint_id)
                
                # Filtra offerte CardTrader Zero, sotto soglia prezzo e condizioni SP/NM
                zero_offers = []
                for offer in offers:
                    if (offer.get("user", {}).get("can_sell_via_hub") and 
                        float(offer["price"]) <= self.price_threshold):
                        
                        # Controlla la condizione (SP o NM)
                        condition = offer.get("condition", "").upper()
                        if condition in ["SP", "NM"]:
                            zero_offers.append(offer)
                        else:
                            logger.debug(f"Offerta scartata per condizione: {condition} (blueprint {blueprint_id})")
                
                if zero_offers:
                    logger.info(f"Trovate {len(zero_offers)} offerte CardTrader Zero SP/NM per blueprint {blueprint_id} sotto {self.price_threshold}€")
                    
                    # Acquista automaticamente se abilitato
                    if settings.AUTO_PURCHASE_ENABLED:
                        for offer in zero_offers:
                            self.purchase_and_notify(offer, blueprint_id)
                    else:
                        # Solo notifica senza acquisto
                        self.notification_service.send_price_alert(blueprint_id, zero_offers)
                else:
                    logger.info(f"Nessuna offerta CardTrader Zero SP/NM sotto {self.price_threshold}€ per blueprint {blueprint_id}")
                    
            except Exception as e:
                logger.error(f"Errore nel controllo prezzi per blueprint {blueprint_id}: {e}")

    def purchase_and_notify(self, offer, blueprint_id):
        """Acquista una carta e invia notifica"""
        try:
            product_id = offer.get("id")
            price = offer.get("price")
            seller = offer.get("user", {}).get("username", "Unknown")
            
            logger.info(f"Tentativo di acquisto: blueprint {blueprint_id}, prezzo {price}€, venditore {seller}")
            
            # Acquista la carta
            purchase_result = self.cardtrader_service.purchase_card(product_id)
            
            if purchase_result["success"]:
                logger.info(f"Acquisto completato con successo! Order ID: {purchase_result['order_id']}")
                # Invia notifica di acquisto completato
                self.notification_service.send_purchase_notification(
                    blueprint_id=blueprint_id,
                    price=price,
                    seller=seller,
                    order_id=purchase_result['order_id'],
                    product_id=product_id
                )
            else:
                logger.error(f"Errore nell'acquisto: {purchase_result['error']}")
                # Invia notifica di errore nell'acquisto
                self.notification_service.send_purchase_error_notification(
                    blueprint_id=blueprint_id,
                    price=price,
                    seller=seller,
                    error=purchase_result['error']
                )
                
        except Exception as e:
            logger.error(f"Errore nel processo di acquisto per blueprint {blueprint_id}: {e}")
            self.notification_service.send_purchase_error_notification(
                blueprint_id=blueprint_id,
                price=offer.get("price"),
                seller=offer.get("user", {}).get("username", "Unknown"),
                error=str(e)
            ) 