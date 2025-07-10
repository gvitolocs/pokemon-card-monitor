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
                zero_offers = [o for o in offers if o.get("user", {}).get("can_sell_via_hub") and float(o["price"]) <= self.price_threshold]
                if zero_offers:
                    logger.info(f"Trovate {len(zero_offers)} offerte CardTrader Zero per blueprint {blueprint_id} sotto {self.price_threshold}€")
                    self.notification_service.send_price_alert(blueprint_id, zero_offers)
                else:
                    logger.info(f"Nessuna offerta CardTrader Zero sotto {self.price_threshold}€ per blueprint {blueprint_id}")
            except Exception as e:
                logger.error(f"Errore nel controllo prezzi per blueprint {blueprint_id}: {e}") 