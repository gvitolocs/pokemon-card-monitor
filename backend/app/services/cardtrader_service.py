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
    
    def test_connection(self) -> bool:
        """Testa la connessione all'API CardTrader"""
        try:
            url = f"{self.base_url}/info"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Connessione CardTrader OK - App: {data.get('name', 'Unknown')}")
            return True
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Errore nella connessione CardTrader: {e}")
            return False
    
    def search_cards(self, query: str, game_id: int = 5, limit: int = 10) -> List[Dict]:
        """Cerca carte su CardTrader usando il nome"""
        try:
            # Prima ottieni tutte le espansioni Pokemon
            expansions = self.get_expansions(game_id)
            if not expansions:
                return []
            
            # Cerca nelle espansioni più popolari
            popular_expansions = [74, 75, 76, 77, 78, 79, 80]  # ID delle espansioni Pokemon più comuni
            results = []
            
            for expansion_id in popular_expansions[:3]:  # Limita a 3 espansioni per performance
                try:
                    blueprints = self.get_blueprints_by_expansion(expansion_id)
                    if blueprints:
                        # Filtra per nome della carta
                        matching_cards = [
                            card for card in blueprints 
                            if query.lower() in card.get("name", "").lower()
                        ]
                        results.extend(matching_cards[:limit//3])
                        
                        if len(results) >= limit:
                            break
                            
                except Exception as e:
                    logger.warning(f"Errore nel recupero espansione {expansion_id}: {e}")
                    continue
            
            return results[:limit]
            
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
    
    def get_expansions(self, game_id: int = 5) -> List[Dict]:
        """Ottiene tutte le espansioni per un gioco"""
        try:
            url = f"{self.base_url}/expansions"
            params = {"game_id": game_id} if game_id else {}
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Errore nel recupero espansioni: {e}")
            return []
    
    def get_blueprints_by_expansion(self, expansion_id: int) -> List[Dict]:
        """Ottiene tutti i blueprints (carte) di un'espansione"""
        try:
            url = f"{self.base_url}/blueprints/export"
            params = {"expansion_id": expansion_id}
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Errore nel recupero blueprints per espansione {expansion_id}: {e}")
            return []
    
    def get_lowest_price(self, blueprint_id: str) -> Optional[float]:
        """Ottiene il prezzo più basso per una carta (blueprint)"""
        try:
            # Per ora, useremo un approccio semplificato
            # In futuro, potremmo implementare la ricerca dei prezzi reali
            # attraverso i marketplace o altri endpoint
            
            # Per ora restituiamo un prezzo di esempio
            # Questo dovrebbe essere sostituito con la logica reale
            logger.info(f"Ricerca prezzo per blueprint {blueprint_id}")
            return 10.0  # Prezzo di esempio
            
        except Exception as e:
            logger.error(f"Errore nel recupero prezzo per blueprint {blueprint_id}: {e}")
            return None 