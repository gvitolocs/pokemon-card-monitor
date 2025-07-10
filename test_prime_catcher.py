#!/usr/bin/env python3
"""
Test specifico per Prime Catcher (119/131) Prismatic Evolutions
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

def get_prime_catcher_info():
    """Ottiene informazioni sulla Prime Catcher"""
    print("🔍 Cercando Prime Catcher (119/131) Prismatic Evolutions...")
    
    try:
        # Cerca Prime Catcher
        url = f"{BASE_URL}/catalog/blueprints"
        params = {
            "q": "Prime Catcher",
            "limit": 10
        }
        
        response = requests.get(url, headers=HEADERS, params=params)
        
        if response.status_code == 200:
            data = response.json()
            
            for card in data:
                name = card.get("name", "N/A")
                blueprint_id = card.get("id")
                expansion = card.get("expansion", {}).get("name", "N/A")
                number = card.get("number", "N/A")
                total = card.get("total", "N/A")
                
                # Cerca specificamente Prime Catcher di Prismatic Evolutions
                if ("prime catcher" in name.lower() and 
                    "prismatic evolutions" in expansion.lower() and
                    number == "119" and total == "131"):
                    
                    print(f"✅ TROVATA!")
                    print(f"📝 Nome: {name}")
                    print(f"🎴 Set: {expansion}")
                    print(f"🔢 Numero: {number}/{total}")
                    print(f"🆔 Blueprint ID: {blueprint_id}")
                    print(f"🔗 URL: https://www.cardtrader.com/cards/{blueprint_id}")
                    
                    return blueprint_id
            
            print("❌ Prime Catcher (119/131) Prismatic Evolutions non trovata")
            return None
        else:
            print(f"❌ Errore {response.status_code}: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Errore: {e}")
        return None

def test_prime_catcher_prices(blueprint_id, price_threshold=5.0):
    """Testa i prezzi per Prime Catcher"""
    print(f"\n💰 Test prezzi Prime Catcher (soglia ≤€{price_threshold:.2f})")
    
    try:
        url = f"{BASE_URL}/marketplace/products"
        params = {"blueprint_id": blueprint_id}
        
        response = requests.get(url, headers=HEADERS, params=params)
        
        if response.status_code == 200:
            data = response.json()
            
            if isinstance(data, dict) and str(blueprint_id) in data:
                products = data[str(blueprint_id)]
                print(f"📊 Trovati {len(products)} prodotti totali")
                
                # Filtra solo CardTrader Zero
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
                            product_id = product.get("id")
                            
                            cardtrader_zero_products.append({
                                "price": price_euros,
                                "seller": seller,
                                "condition": condition,
                                "language": language,
                                "foil": foil,
                                "graded": graded,
                                "product_id": product_id
                            })
                
                print(f"🚚 Inserzioni CardTrader Zero: {len(cardtrader_zero_products)}")
                
                if cardtrader_zero_products:
                    # Ordina per prezzo
                    cardtrader_zero_products.sort(key=lambda x: x["price"])
                    
                    print(f"\n📊 ANALISI PREZZI:")
                    for i, product in enumerate(cardtrader_zero_products[:5], 1):
                        foil_status = "✨" if product["foil"] else "📄"
                        graded_status = "🏆" if product["graded"] else "📦"
                        under_threshold = "🚨" if product["price"] <= price_threshold else "  "
                        print(f"   {i}. {under_threshold} €{product['price']:.2f} - {product['seller']}")
                        print(f"      📦 {product['condition']}, {product['language']}, {foil_status}, {graded_status}")
                    
                    # Controlla offerte sotto soglia
                    offers_under_threshold = [p for p in cardtrader_zero_products if p["price"] <= price_threshold]
                    
                    if offers_under_threshold:
                        print(f"\n🚨 OFFERTE SOTTO SOGLIA ({len(offers_under_threshold)}):")
                        for i, offer in enumerate(offers_under_threshold, 1):
                            foil_status = "✨" if offer["foil"] else "📄"
                            graded_status = "🏆" if offer["graded"] else "📦"
                            print(f"   {i}. €{offer['price']:.2f} - {offer['seller']}")
                            print(f"      🔗 https://www.cardtrader.com/marketplace/products/{offer['product_id']}")
                            print()
                        
                        return offers_under_threshold
                    else:
                        print(f"\n✅ Nessuna offerta sotto soglia trovata")
                        return []
                else:
                    print(f"\n❌ Nessuna inserzione CardTrader Zero trovata")
                    return []
            else:
                print(f"❌ Blueprint {blueprint_id} non trovato nei prodotti")
                return []
        else:
            print(f"❌ Errore {response.status_code}: {response.text}")
            return []
            
    except Exception as e:
        print(f"❌ Errore prezzi: {e}")
        return []

def main():
    """Test principale"""
    print("🚀 Test Prime Catcher (119/131) Prismatic Evolutions")
    print("=" * 60)
    print(f"🕐 Test eseguito: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # Trova il blueprint ID
    blueprint_id = get_prime_catcher_info()
    
    if blueprint_id:
        # Testa i prezzi con soglia più alta (€5.00)
        offers = test_prime_catcher_prices(blueprint_id, price_threshold=5.0)
        
        print(f"\n📋 RIEPILOGO FINALE:")
        print(f"   🎴 Carta: Prime Catcher (119/131)")
        print(f"   🎴 Set: Prismatic Evolutions")
        print(f"   🆔 Blueprint ID: {blueprint_id}")
        print(f"   🎯 Soglia: ≤€5.00")
        print(f"   🚨 Offerte sotto soglia: {len(offers)}")
        
        if offers:
            print(f"   ✅ NOTIFICHE DA INVIARE!")
            print(f"   💰 Prezzo più basso: €{offers[0]['price']:.2f}")
        else:
            print(f"   ⏳ Nessuna notifica necessaria")
    else:
        print(f"\n❌ Impossibile trovare Prime Catcher")
    
    print("=" * 60)
    print(f"✅ Test completato!")

if __name__ == "__main__":
    main() 