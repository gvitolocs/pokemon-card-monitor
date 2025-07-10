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