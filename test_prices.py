#!/usr/bin/env python3
"""
Test script per verificare il recupero dei prezzi dal marketplace di CardTrader
"""

import os
import sys
import requests

# Token di autenticazione - inserisci qui il tuo token
TOKEN = "your_cardtrader_token_here"  # Sostituisci con il tuo token reale
if TOKEN == "your_cardtrader_token_here":
    print("❌ Errore: Inserisci il tuo token CardTrader nel file test_prices.py")
    sys.exit(1)

# Configurazione
BASE_URL = "https://api.cardtrader.com/api/v2"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

def test_marketplace_products():
    """Test del recupero prodotti dal marketplace"""
    print("🔍 Test recupero prodotti dal marketplace...")
    
    # Test con un blueprint_id di esempio (Charizard)
    blueprint_id = "10050"  # Dragon Fodder come esempio
    
    try:
        url = f"{BASE_URL}/marketplace/products"
        params = {"blueprint_id": blueprint_id}
        
        print(f"📡 Richiesta: GET {url}?blueprint_id={blueprint_id}")
        
        response = requests.get(url, headers=HEADERS, params=params)
        
        print(f"📊 Status Code: {response.status_code}")
        print(f"📋 Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Risposta ricevuta!")
            print(f"📦 Dati ricevuti: {len(str(data))} caratteri")
            
            # Analizza la struttura della risposta
            if isinstance(data, dict):
                print(f"🔑 Chiavi trovate: {list(data.keys())}")
                
                if blueprint_id in data:
                    products = data[blueprint_id]
                    print(f"🎴 Prodotti trovati per blueprint {blueprint_id}: {len(products)}")
                    
                    if products:
                        # Mostra il primo prodotto come esempio
                        first_product = products[0]
                        print(f"\n📋 Esempio prodotto:")
                        print(f"   ID: {first_product.get('id')}")
                        print(f"   Nome: {first_product.get('name_en')}")
                        print(f"   Quantità: {first_product.get('quantity')}")
                        
                        price_info = first_product.get('price', {})
                        price_cents = price_info.get('cents', 0)
                        price_currency = price_info.get('currency', 'EUR')
                        price_euros = price_cents / 100.0
                        
                        print(f"   Prezzo: {price_cents} centesimi ({price_euros:.2f} {price_currency})")
                        print(f"   Graded: {first_product.get('graded')}")
                        print(f"   Foil: {first_product.get('properties_hash', {}).get('foil', 'N/A')}")
                        
                        # Trova il prezzo più basso
                        lowest_price = None
                        for product in products:
                            if product.get("quantity", 0) > 0:
                                price_cents = product.get("price", {}).get("cents", 0)
                                if price_cents > 0:
                                    price_euros = price_cents / 100.0
                                    if lowest_price is None or price_euros < lowest_price:
                                        lowest_price = price_euros
                        
                        if lowest_price:
                            print(f"\n💰 Prezzo più basso: €{lowest_price:.2f}")
                        else:
                            print(f"\n⚠️  Nessun prezzo valido trovato")
                    else:
                        print(f"⚠️  Nessun prodotto disponibile per blueprint {blueprint_id}")
                else:
                    print(f"⚠️  Blueprint {blueprint_id} non trovato nella risposta")
            else:
                print(f"⚠️  Risposta non è un dizionario: {type(data)}")
                
        else:
            print(f"❌ Errore HTTP: {response.status_code}")
            print(f"📄 Risposta: {response.text}")
            
    except Exception as e:
        print(f"❌ Errore durante il test: {e}")

def test_multiple_blueprints():
    """Test con più blueprint per verificare la varietà"""
    print("\n🔍 Test con multiple carte...")
    
    # Alcuni blueprint_id di esempio
    test_blueprints = [
        "10050",  # Dragon Fodder
        "10051",  # Altro blueprint
        "10052",  # Altro blueprint
    ]
    
    for blueprint_id in test_blueprints:
        print(f"\n🎴 Test blueprint {blueprint_id}...")
        
        try:
            url = f"{BASE_URL}/marketplace/products"
            params = {"blueprint_id": blueprint_id}
            
            response = requests.get(url, headers=HEADERS, params=params)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, dict) and blueprint_id in data:
                    products = data[blueprint_id]
                    print(f"   ✅ {len(products)} prodotti trovati")
                    
                    if products:
                        # Trova il prezzo più basso
                        lowest_price = None
                        for product in products:
                            if product.get("quantity", 0) > 0:
                                price_cents = product.get("price", {}).get("cents", 0)
                                if price_cents > 0:
                                    price_euros = price_cents / 100.0
                                    if lowest_price is None or price_euros < lowest_price:
                                        lowest_price = price_euros
                        
                        if lowest_price:
                            print(f"   💰 Prezzo più basso: €{lowest_price:.2f}")
                        else:
                            print(f"   ⚠️  Nessun prezzo valido")
                    else:
                        print(f"   ⚠️  Nessun prodotto disponibile")
                else:
                    print(f"   ⚠️  Blueprint non trovato")
            else:
                print(f"   ❌ Errore {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Errore: {e}")

if __name__ == "__main__":
    print("🚀 Test CardTrader Marketplace API")
    print("=" * 50)
    
    test_marketplace_products()
    test_multiple_blueprints()
    
    print("\n✅ Test completato!") 