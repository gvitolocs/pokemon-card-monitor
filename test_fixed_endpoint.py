#!/usr/bin/env python3
"""
Test con endpoint corretto per Prime Catcher
"""

import requests
from datetime import datetime

# Token di autenticazione
TOKEN = "***REMOVED***"

# Configurazione
BASE_URL = "https://api.cardtrader.com/api/v2"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

def test_old_endpoint(blueprint_id):
    """Test endpoint vecchio (quello che non funziona)"""
    print(f"🔍 Test endpoint VECCHIO per blueprint {blueprint_id}")
    
    try:
        url = f"{BASE_URL}/marketplace/products"
        params = {"blueprint_id": blueprint_id}
        
        response = requests.get(url, headers=HEADERS, params=params)
        print(f"   📊 Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, dict) and str(blueprint_id) in data:
                products = data[str(blueprint_id)]
                print(f"   ✅ Trovati {len(products)} prodotti")
                return True
            else:
                print(f"   ❌ Nessun prodotto trovato")
                return False
        else:
            print(f"   ❌ Errore: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Errore: {e}")
        return False

def test_new_endpoint(blueprint_id):
    """Test endpoint nuovo (quello che dovrebbe funzionare)"""
    print(f"🔍 Test endpoint NUOVO per blueprint {blueprint_id}")
    
    try:
        url = f"{BASE_URL}/catalog/blueprints/{blueprint_id}/products"
        
        response = requests.get(url, headers=HEADERS)
        print(f"   📊 Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list):
                print(f"   ✅ Trovati {len(data)} prodotti")
                
                # Filtra solo CardTrader Zero
                ct_zero_products = []
                for product in data:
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
                            product_id = product.get("id")
                            
                            ct_zero_products.append({
                                "price": price_euros,
                                "seller": seller,
                                "condition": condition,
                                "language": language,
                                "foil": foil,
                                "graded": graded,
                                "product_id": product_id
                            })
                
                print(f"   🚚 CardTrader Zero: {len(ct_zero_products)}")
                
                if ct_zero_products:
                    ct_zero_products.sort(key=lambda x: x["price"])
                    print(f"   💰 Prezzi più bassi:")
                    for i, product in enumerate(ct_zero_products[:3], 1):
                        foil_status = "✨" if product["foil"] else "📄"
                        graded_status = "🏆" if product["graded"] else "📦"
                        print(f"      {i}. €{product['price']:.2f} - {product['seller']} ({foil_status}, {graded_status})")
                
                return True
            else:
                print(f"   ❌ Formato dati non valido")
                return False
        else:
            print(f"   ❌ Errore: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Errore: {e}")
        return False

def test_alternative_endpoint(blueprint_id):
    """Test endpoint alternativo"""
    print(f"🔍 Test endpoint ALTERNATIVO per blueprint {blueprint_id}")
    
    try:
        url = f"{BASE_URL}/marketplace/blueprints/{blueprint_id}/products"
        
        response = requests.get(url, headers=HEADERS)
        print(f"   📊 Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Risposta ricevuta: {type(data)}")
            return True
        else:
            print(f"   ❌ Errore: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Errore: {e}")
        return False

def main():
    """Test principale"""
    print("🚀 Test Endpoint CardTrader API")
    print("=" * 50)
    print(f"🕐 Test eseguito: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    
    blueprint_id = "316749"  # Prime Catcher
    
    print(f"\n🎴 Testando Prime Catcher (Blueprint ID: {blueprint_id})")
    
    # Test endpoint vecchio
    print(f"\n--- ENDPOINT VECCHIO ---")
    old_works = test_old_endpoint(blueprint_id)
    
    # Test endpoint nuovo
    print(f"\n--- ENDPOINT NUOVO ---")
    new_works = test_new_endpoint(blueprint_id)
    
    # Test endpoint alternativo
    print(f"\n--- ENDPOINT ALTERNATIVO ---")
    alt_works = test_alternative_endpoint(blueprint_id)
    
    print(f"\n📋 RIEPILOGO:")
    print(f"   🔗 Endpoint vecchio: {'✅ FUNZIONA' if old_works else '❌ NON FUNZIONA'}")
    print(f"   🔗 Endpoint nuovo: {'✅ FUNZIONA' if new_works else '❌ NON FUNZIONA'}")
    print(f"   🔗 Endpoint alternativo: {'✅ FUNZIONA' if alt_works else '❌ NON FUNZIONA'}")
    
    if new_works:
        print(f"\n🎯 SOLUZIONE: Usa l'endpoint nuovo!")
        print(f"   📝 URL: {BASE_URL}/catalog/blueprints/{blueprint_id}/products")
    elif alt_works:
        print(f"\n🎯 SOLUZIONE: Usa l'endpoint alternativo!")
        print(f"   📝 URL: {BASE_URL}/marketplace/blueprints/{blueprint_id}/products")
    else:
        print(f"\n❌ Nessun endpoint funziona")
    
    print("=" * 50)
    print(f"✅ Test completato!")

if __name__ == "__main__":
    main() 