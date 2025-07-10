#!/usr/bin/env python3
"""
Test del sistema di monitoraggio CardTrader Zero con soglia di prezzo
"""

import os
import sys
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

def get_cardtrader_zero_prices(blueprint_id, price_threshold=1.0):
    """Ottiene i prezzi CardTrader Zero e controlla se sono sotto soglia"""
    print(f"🔍 Cercando prezzi CardTrader Zero per blueprint {blueprint_id}...")
    print(f"🎯 Soglia prezzo: ≤€{price_threshold:.2f}")
    
    try:
        url = f"{BASE_URL}/marketplace/products"
        params = {"blueprint_id": blueprint_id}
        
        response = requests.get(url, headers=HEADERS)
        
        if response.status_code == 200:
            data = response.json()
            
            if isinstance(data, dict) and str(blueprint_id) in data:
                products = data[str(blueprint_id)]
                print(f"✅ Trovati {len(products)} prodotti totali")
                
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
                
                print(f"🚚 Inserzioni CardTrader Zero trovate: {len(cardtrader_zero_products)}")
                
                if cardtrader_zero_products:
                    # Ordina per prezzo
                    cardtrader_zero_products.sort(key=lambda x: x["price"])
                    
                    print(f"\n📊 ANALISI CARDTRADER ZERO:")
                    for i, product in enumerate(cardtrader_zero_products[:10], 1):
                        foil_status = "✨" if product["foil"] else "📄"
                        graded_status = "🏆" if product["graded"] else "📦"
                        under_threshold = "🚨" if product["price"] <= price_threshold else "  "
                        print(f"   {i}. {under_threshold} €{product['price']:.2f} - {product['seller']} ({product['condition']}, {product['language']}, {foil_status}, {graded_status})")
                    
                    # Controlla se ci sono offerte sotto soglia
                    offers_under_threshold = [p for p in cardtrader_zero_products if p["price"] <= price_threshold]
                    
                    if offers_under_threshold:
                        print(f"\n🚨 OFFERTE SOTTO SOGLIA ({len(offers_under_threshold)} trovate):")
                        for i, offer in enumerate(offers_under_threshold, 1):
                            foil_status = "✨" if offer["foil"] else "📄"
                            graded_status = "🏆" if offer["graded"] else "📦"
                            print(f"   {i}. €{offer['price']:.2f} - {offer['seller']}")
                            print(f"      📦 Condizione: {offer['condition']}, Lingua: {offer['language']}")
                            print(f"      {foil_status} | {graded_status}")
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
    blueprint_ids = ["275762", "316749"]  # Blueprint ID statici richiesti
    price_threshold = 1.0    # Soglia in euro (≤€1.00)
    
    print("🚀 Test Monitoraggio CardTrader Zero (multi-carta)")
    print("=" * 50)
    print(f"🎯 Soglia prezzo: ≤€{price_threshold:.2f}")
    print(f"🕐 Test eseguito: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    
    for blueprint_id in blueprint_ids:
        print(f"\n--- Blueprint ID: {blueprint_id} ---")
        offers = get_cardtrader_zero_prices(blueprint_id, price_threshold)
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
    print(f"\n✅ Test completato!")

if __name__ == "__main__":
    main() 