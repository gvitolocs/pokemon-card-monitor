#!/usr/bin/env python3
"""
Test diretto dell'endpoint marketplace
"""

import requests
import time

# Token di autenticazione
TOKEN = "***REMOVED***"

BASE_URL = "https://api.cardtrader.com/api/v2"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

def test_marketplace_direct(blueprint_id):
    """Test diretto dell'endpoint marketplace"""
    print(f"🔍 Test diretto marketplace per blueprint {blueprint_id}...")
    
    url = f"{BASE_URL}/marketplace/products"
    params = {"blueprint_id": blueprint_id}
    
    print(f"URL: {url}")
    print(f"Params: {params}")
    
    try:
        # Aggiungi un delay per rispettare il rate limiting
        time.sleep(1)
        
        response = requests.get(url, headers=HEADERS, params=params)
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Successo! Response type: {type(data)}")
            
            if isinstance(data, dict):
                print(f"Keys: {list(data.keys())}")
                if str(blueprint_id) in data:
                    products = data[str(blueprint_id)]
                    print(f"Prodotti trovati: {len(products)}")
                    
                    # Conta CardTrader Zero
                    ct_zero_count = 0
                    for product in products:
                        if product.get("user", {}).get("can_sell_via_hub", False):
                            ct_zero_count += 1
                    
                    print(f"CardTrader Zero: {ct_zero_count}")
                    
                    # Mostra il primo prodotto
                    if products:
                        first_product = products[0]
                        print(f"\nPrimo prodotto:")
                        print(f"  ID: {first_product.get('id')}")
                        print(f"  Nome: {first_product.get('name_en')}")
                        print(f"  Prezzo: {first_product.get('price')}")
                        print(f"  Venditore: {first_product.get('user', {}).get('username')}")
                        print(f"  can_sell_via_hub: {first_product.get('user', {}).get('can_sell_via_hub')}")
                else:
                    print(f"❌ Blueprint {blueprint_id} non trovato nella response")
            else:
                print(f"❌ Response non è un dict: {data}")
        else:
            print(f"❌ Errore {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Errore: {e}")

def main():
    print("🚀 Test Diretto Marketplace\n")
    
    # Test con blueprint ID 311825 (richiesto dall'utente)
    test_marketplace_direct("311825")
    
    print("\n" + "="*50)
    
    # Test con blueprint ID 6 (per confronto)
    test_marketplace_direct("6")

if __name__ == "__main__":
    main() 