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
    
    def get_marketplace_products(self, blueprint_id: str, foil: Optional[bool] = None, language: str = "en") -> Optional[Dict]:
        """Ottiene i prodotti in vendita per un blueprint specifico"""
        try:
            url = f"{self.base_url}/marketplace/products"
            params = {"blueprint_id": blueprint_id}
            
            if foil is not None:
                params["foil"] = str(foil).lower()
            if language:
                params["language"] = language
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Errore nel recupero prodotti marketplace per blueprint {blueprint_id}: {e}")
            return None
    
    def get_lowest_price(self, blueprint_id: str, foil: Optional[bool] = None, language: str = "en") -> Optional[float]:
        """Ottiene il prezzo più basso per una carta (blueprint)"""
        try:
            products_data = self.get_marketplace_products(blueprint_id, foil, language)
            if not products_data:
                return None
            
            # La risposta è un oggetto con blueprint_id come chiave
            blueprint_key = str(blueprint_id)
            if blueprint_key not in products_data:
                logger.warning(f"Nessun prodotto trovato per blueprint {blueprint_id}")
                return None
            
            products = products_data[blueprint_key]
            if not products:
                logger.warning(f"Nessun prodotto disponibile per blueprint {blueprint_id}")
                return None
            
            # Trova il prezzo più basso
            lowest_price = None
            for product in products:
                if product.get("quantity", 0) > 0:  # Solo prodotti disponibili
                    price_cents = product.get("price", {}).get("cents", 0)
                    if price_cents > 0:
                        price_euros = price_cents / 100.0
                        if lowest_price is None or price_euros < lowest_price:
                            lowest_price = price_euros
            
            if lowest_price:
                logger.info(f"Prezzo più basso per blueprint {blueprint_id}: €{lowest_price:.2f}")
            
            return lowest_price
            
        except Exception as e:
            logger.error(f"Errore nel recupero prezzo per blueprint {blueprint_id}: {e}")
            return None 

    def get_lowest_price_cardtrader_zero(self, blueprint_id: str, foil: Optional[bool] = None, language: str = "en") -> Optional[Dict]:
        """Ottiene il prezzo più basso SOLO dalle inserzioni CardTrader Zero"""
        try:
            products_data = self.get_marketplace_products(blueprint_id, foil, language)
            if not products_data:
                return None
            
            # La risposta è un oggetto con blueprint_id come chiave
            blueprint_key = str(blueprint_id)
            if blueprint_key not in products_data:
                logger.warning(f"Nessun prodotto trovato per blueprint {blueprint_id}")
                return None
            
            products = products_data[blueprint_key]
            if not products:
                logger.warning(f"Nessun prodotto disponibile per blueprint {blueprint_id}")
                return None
            
            # Filtra solo inserzioni CardTrader Zero
            cardtrader_zero_products = []
            for product in products:
                if (product.get("quantity", 0) > 0 and 
                    product.get("user", {}).get("can_sell_via_hub", False)):
                    price_cents = product.get("price", {}).get("cents", 0)
                    if price_cents > 0:
                        price_euros = price_cents / 100.0
                        seller = product.get("user", {}).get("username", "N/A")
                        condition = product.get("condition", "N/A")
                        language = product.get("language", "N/A")
                        foil = product.get("properties_hash", {}).get("foil", False)
                        graded = product.get("graded", False)
                        
                        cardtrader_zero_products.append({
                            "price": price_euros,
                            "seller": seller,
                            "condition": condition,
                            "language": language,
                            "foil": foil,
                            "graded": graded,
                            "product_id": product.get("id"),
                            "description": product.get("description", "")
                        })
            
            if not cardtrader_zero_products:
                logger.info(f"Nessuna inserzione CardTrader Zero trovata per blueprint {blueprint_id}")
                return None
            
            # Ordina per prezzo e prendi il più basso
            cardtrader_zero_products.sort(key=lambda x: x["price"])
            lowest_product = cardtrader_zero_products[0]
            
            logger.info(f"Prezzo più basso CardTrader Zero per blueprint {blueprint_id}: €{lowest_product['price']:.2f} - {lowest_product['seller']}")
            
            return lowest_product
            
        except Exception as e:
            logger.error(f"Errore nel recupero prezzo CardTrader Zero per blueprint {blueprint_id}: {e}")
            return None 