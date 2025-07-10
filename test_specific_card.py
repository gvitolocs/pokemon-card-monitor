#!/usr/bin/env python3
"""
Test per trovare il blueprint ID della carta Prime Catcher
"""

import requests
import json

# Token di autenticazione
TOKEN = "***REMOVED***"

# Configurazione
BASE_URL = "https://api.cardtrader.com/api/v2"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

def search_card_by_name(card_name):
    """Cerca una carta per nome"""
    print(f"🔍 Cercando: {card_name}")
    
    try:
        # Prova a cercare per nome
        url = f"{BASE_URL}/catalog/blueprints"
        params = {
            "q": card_name,
            "limit": 20
        }
        
        response = requests.get(url, headers=HEADERS, params=params)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Trovati {len(data)} risultati")
            
            for i, card in enumerate(data, 1):
                name = card.get("name", "N/A")
                blueprint_id = card.get("id")
                expansion = card.get("expansion", {}).get("name", "N/A")
                number = card.get("number", "N/A")
                total = card.get("total", "N/A")
                
                print(f"   {i}. {name} ({number}/{total}) - {expansion}")
                print(f"      🆔 Blueprint ID: {blueprint_id}")
                print(f"      🔗 https://www.cardtrader.com/cards/{blueprint_id}")
                print()
                
                # Se troviamo Prime Catcher, testiamo anche i prezzi
                if "prime catcher" in name.lower():
                    print(f"🎯 TEST PREZZI PER PRIME CATCHER:")
                    test_prices(blueprint_id)
                    print()
        else:
            print(f"❌ Errore {response.status_code}: {response.text}")
            
    except Exception as e:
        print(f"❌ Errore: {e}")

def test_prices(blueprint_id):
    """Testa i prezzi per un blueprint ID specifico"""
    try:
        url = f"{BASE_URL}/marketplace/products"
        params = {"blueprint_id": blueprint_id}
        
        response = requests.get(url, headers=HEADERS, params=params)
        
        if response.status_code == 200:
            data = response.json()
            
            if isinstance(data, dict) and str(blueprint_id) in data:
                products = data[str(blueprint_id)]
                print(f"   📊 Trovati {len(products)} prodotti totali")
                
                # Conta CardTrader Zero
                ct_zero_count = 0
                for product in products:
                    if (product.get("quantity", 0) > 0 and 
                        product.get("user", {}).get("can_sell_via_hub", False)):
                        ct_zero_count += 1
                
                print(f"   🚚 CardTrader Zero disponibili: {ct_zero_count}")
                
                if ct_zero_count > 0:
                    # Mostra i primi 3 prezzi più bassi
                    ct_zero_products = []
                    for product in products:
                        if (product.get("quantity", 0) > 0 and 
                            product.get("user", {}).get("can_sell_via_hub", False)):
                            price_cents = product.get("price", {}).get("cents", 0)
                            if price_cents > 0:
                                price_euros = price_cents / 100.0
                                seller = product.get("user", {}).get("username", "N/A")
                                ct_zero_products.append({
                                    "price": price_euros,
                                    "seller": seller
                                })
                    
                    ct_zero_products.sort(key=lambda x: x["price"])
                    print(f"   💰 Prezzi più bassi:")
                    for i, product in enumerate(ct_zero_products[:3], 1):
                        print(f"      {i}. €{product['price']:.2f} - {product['seller']}")
                else:
                    print(f"   ❌ Nessuna inserzione CardTrader Zero trovata")
            else:
                print(f"   ❌ Blueprint {blueprint_id} non trovato nei prodotti")
        else:
            print(f"   ❌ Errore {response.status_code}: {response.text}")
            
    except Exception as e:
        print(f"   ❌ Errore prezzi: {e}")

def main():
    """Test principale"""
    print("🚀 Ricerca Prime Catcher su CardTrader")
    print("=" * 50)
    
    # Cerca Prime Catcher
    search_card_by_name("Prime Catcher")
    
    print("✅ Ricerca completata!")

if __name__ == "__main__":
    main() 