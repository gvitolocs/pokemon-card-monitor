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
        self.base_url = settings.CARDTRADER_BASE_URL
        self.api_key = settings.CARDTRADER_API_KEY
        self.headers = {"Authorization": f"Bearer {self.api_key}"}

    def get_marketplace_offers(self, blueprint_id):
        url = f"{self.base_url}/marketplace/products?blueprint_id={blueprint_id}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        data = response.json()
        return data.get("data", [])

    def purchase_card(self, product_id, quantity=1):
        """Acquista automaticamente una carta"""
        try:
            # Endpoint per aggiungere al carrello
            cart_url = f"{self.base_url}/marketplace/cart"
            cart_data = {
                "product_id": product_id,
                "quantity": quantity
            }
            
            # Aggiungi al carrello
            cart_response = requests.post(cart_url, headers=self.headers, json=cart_data)
            cart_response.raise_for_status()
            
            # Endpoint per completare l'ordine
            order_url = f"{self.base_url}/marketplace/orders"
            order_data = {
                "payment_method": "cardtrader_zero",  # Usa CardTrader Zero
                "shipping_address": settings.SHIPPING_ADDRESS if hasattr(settings, 'SHIPPING_ADDRESS') else None
            }
            
            # Completa l'ordine
            order_response = requests.post(order_url, headers=self.headers, json=order_data)
            order_response.raise_for_status()
            
            return {
                "success": True,
                "order_id": order_response.json().get("id"),
                "product_id": product_id,
                "quantity": quantity
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "product_id": product_id
            } 