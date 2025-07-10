#!/usr/bin/env python3
"""
Test per vedere TUTTI i prodotti, non solo CardTrader Zero
"""

import requests
from datetime import datetime

# Token di autenticazione (aggiornato)
TOKEN = "***REMOVED***"

# Configurazione
BASE_URL = "https://api.cardtrader.com/api/v2"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

def get_all_products(blueprint_id, price_threshold=1.0):
    """Ottiene TUTTI i prodotti, non solo CardTrader Zero"""
    print(f"🔍 Cercando TUTTI i prodotti per blueprint {blueprint_id}...")
    print(f"🎯 Soglia prezzo: ≤€{price_threshold:.2f}")
    
    try:
        url = f"{BASE_URL}/marketplace/products"
        params = {"blueprint_id": blueprint_id}
        
        response = requests.get(url, headers=HEADERS, params=params)
        
        if response.status_code == 200:
            data = response.json()
            
            if isinstance(data, dict) and str(blueprint_id) in data:
                products = data[str(blueprint_id)]
                print(f"✅ Trovati {len(products)} prodotti totali")
                
                # Analizza TUTTI i prodotti
                all_products = []
                ct_zero_products = []
                other_products = []
                
                for product in products:
                    if product.get("quantity", 0) > 0:
                        price_cents = product.get("price", {}).get("cents", 0)
                        if price_cents > 0:
                            price_euros = price_cents / 100.0
                            seller = product.get("user", {}).get("username", "N/A")
                            condition = product.get("condition", "N/A")
                            language = product.get("language", "N/A")
                            foil = product.get("properties_hash", {}).get("foil", False)
                            graded = product.get("graded", False)
                            product_id = product.get("id")
                            can_sell_via_hub = product.get("user", {}).get("can_sell_via_hub", False)
                            
                            product_info = {
                                "price": price_euros,
                                "seller": seller,
                                "condition": condition,
                                "language": language,
                                "foil": foil,
                                "graded": graded,
                                "product_id": product_id,
                                "can_sell_via_hub": can_sell_via_hub
                            }
                            
                            all_products.append(product_info)
                            
                            if can_sell_via_hub:
                                ct_zero_products.append(product_info)
                            else:
                                other_products.append(product_info)
                
                # Ordina per prezzo
                all_products.sort(key=lambda x: x["price"])
                ct_zero_products.sort(key=lambda x: x["price"])
                other_products.sort(key=lambda x: x["price"])
                
                print(f"\n📊 TUTTI I PRODOTTI (ordinati per prezzo):")
                for i, product in enumerate(all_products[:20], 1):
                    foil_status = "✨" if product["foil"] else "📄"
                    graded_status = "🏆" if product["graded"] else "📦"
                    ct_zero_status = "🚚" if product["can_sell_via_hub"] else "🏪"
                    under_threshold = "🚨" if product["price"] <= price_threshold else "  "
                    print(f"   {i}. {under_threshold} €{product['price']:.2f} - {product['seller']} {ct_zero_status}")
                    print(f"      📦 Condizione: {product['condition']}, Lingua: {product['language']}")
                    print(f"      {foil_status} | {graded_status}")
                    print()
                
                print(f"\n📋 RIEPILOGO:")
                print(f"   🚚 CardTrader Zero: {len(ct_zero_products)} prodotti")
                print(f"   🏪 Altri venditori: {len(other_products)} prodotti")
                print(f"   📊 Totale: {len(all_products)} prodotti")
                
                if ct_zero_products:
                    print(f"   💰 Prezzo più basso CT Zero: €{ct_zero_products[0]['price']:.2f}")
                if other_products:
                    print(f"   💰 Prezzo più basso altri: €{other_products[0]['price']:.2f}")
                
                # Controlla offerte sotto soglia
                offers_under_threshold = [p for p in all_products if p["price"] <= price_threshold]
                
                if offers_under_threshold:
                    print(f"\n🚨 OFFERTE SOTTO SOGLIA ({len(offers_under_threshold)} trovate):")
                    for i, offer in enumerate(offers_under_threshold, 1):
                        ct_zero_status = "🚚" if offer["can_sell_via_hub"] else "🏪"
                        foil_status = "✨" if offer["foil"] else "📄"
                        graded_status = "🏆" if offer["graded"] else "📦"
                        print(f"   {i}. €{offer['price']:.2f} - {offer['seller']} {ct_zero_status}")
                        print(f"      📦 Condizione: {offer['condition']}, Lingua: {offer['language']}")
                        print(f"      {foil_status} | {graded_status}")
                        print(f"      🔗 https://www.cardtrader.com/marketplace/products/{offer['product_id']}")
                        print()
                    
                    return offers_under_threshold
                else:
                    print(f"\n✅ Nessuna offerta sotto soglia trovata")
                    return []
            else:
                print(f"❌ Blueprint {blueprint_id} non trovato")
                return []
        else:
            print(f"❌ Errore {response.status_code}: {response.text}")
            return []
            
    except Exception as e:
        print(f"❌ Errore: {e}")
        return []

def main():
    """Test principale"""
    print("🚀 Test TUTTI i Prodotti")
    print("=" * 50)
    print(f"🕐 Test eseguito: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    
    blueprint_id = "316749"  # Prime Catcher
    price_threshold = 1.0
    
    print(f"\n🎴 Testando Prime Catcher (Blueprint ID: {blueprint_id})")
    offers = get_all_products(blueprint_id, price_threshold)
    
    print(f"\n📋 RIEPILOGO FINALE:")
    print(f"   🎴 Blueprint ID: {blueprint_id}")
    print(f"   🎯 Soglia: ≤€{price_threshold:.2f}")
    print(f"   🚨 Offerte sotto soglia: {len(offers)}")
    if offers:
        print(f"   ✅ NOTIFICHE DA INVIARE!")
        print(f"   💰 Prezzo più basso: €{offers[0]['price']:.2f}")
    else:
        print(f"   ⏳ Nessuna notifica necessaria")
    
    print("=" * 50)
    print(f"✅ Test completato!")

if __name__ == "__main__":
    main() 