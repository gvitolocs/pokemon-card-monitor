import requests
import logging
from typing import Dict, List, Optional
import sys
import os

# Aggiungi il path del backend al sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config import settings

logger = logging.getLogger(__name__)

class CardTraderService:
    def __init__(self):
        self.api_key = settings.CARDTRADER_API_KEY
        self.base_url = settings.CARDTRADER_BASE_URL
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def search_cards(self, query: str, limit: int = 10) -> List[Dict]:
        """Cerca carte su CardTrader"""
        try:
            url = f"{self.base_url}/catalog/search"
            params = {
                "q": query,
                "limit": limit
            }
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get("data", [])
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Errore nella ricerca carte: {e}")
            return []
    
    def get_card_prices(self, card_id: str) -> Optional[Dict]:
        """Ottiene i prezzi di una carta specifica"""
        try:
            url = f"{self.base_url}/catalog/{card_id}/prices"
            
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Errore nel recupero prezzi per carta {card_id}: {e}")
            return None
    
    def get_card_details(self, card_id: str) -> Optional[Dict]:
        """Ottiene i dettagli di una carta"""
        try:
            url = f"{self.base_url}/catalog/{card_id}"
            
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Errore nel recupero dettagli per carta {card_id}: {e}")
            return None
    
    def get_lowest_price(self, card_id: str) -> Optional[float]:
        """Ottiene il prezzo più basso per una carta"""
        prices_data = self.get_card_prices(card_id)
        if not prices_data:
            return None
        
        # Estrai il prezzo più basso dai dati
        # La struttura esatta dipende dall'API di CardTrader
        try:
            prices = prices_data.get("prices", [])
            if not prices:
                return None
            
            # Assumiamo che i prezzi siano ordinati dal più basso al più alto
            lowest_price = min(price.get("price", float('inf')) for price in prices)
            return lowest_price if lowest_price != float('inf') else None
            
        except (KeyError, ValueError) as e:
            logger.error(f"Errore nel parsing prezzi per carta {card_id}: {e}")
            return None 