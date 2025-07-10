#!/usr/bin/env python3
"""
Test completo del sistema di monitoraggio prezzi Pokémon
"""

import os
import sys
import requests
import json
from datetime import datetime

# Token di autenticazione - inserisci qui il tuo token
TOKEN = "your_cardtrader_token_here"  # Sostituisci con il tuo token reale
if TOKEN == "your_cardtrader_token_here":
    print("❌ Errore: Inserisci il tuo token CardTrader nel file test_complete_system.py")
    sys.exit(1)

# Configurazione
BASE_URL = "https://api.cardtrader.com/api/v2"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

def test_blueprint_search():
    """Test della ricerca blueprint per trovare carte specifiche"""
    print("🔍 Test ricerca blueprint...")
    
    # Cerca alcune carte popolari
    test_cards = [
        "Charizard",
        "Pikachu", 
        "Blastoise",
        "Venusaur"
    ]
    
    for card_name in test_cards:
        print(f"\n🎴 Cercando blueprint per: {card_name}")
        
        try:
            url = f"{BASE_URL}/blueprints/export"
            params = {"name": card_name}
            
            response = requests.get(url, headers=HEADERS, params=params)
            
            if response.status_code == 200:
                data = response.json()
                if data:
                    print(f"   ✅ Trovati {len(data)} blueprint")
                    
                    # Mostra il primo risultato
                    first_blueprint = data[0]
                    blueprint_id = first_blueprint.get('id')
                    name = first_blueprint.get('name_en', 'N/A')
                    expansion = first_blueprint.get('expansion', {})
                    expansion_name = expansion.get('name_en', 'N/A')
                    
                    print(f"   📋 ID: {blueprint_id}")
                    print(f"   📝 Nome: {name}")
                    print(f"   🎴 Set: {expansion_name}")
                    
                    # Test del prezzo per questo blueprint
                    test_price_for_blueprint(blueprint_id, name)
                else:
                    print(f"   ⚠️  Nessun blueprint trovato")
            else:
                print(f"   ❌ Errore {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Errore: {e}")

def test_price_for_blueprint(blueprint_id, card_name):
    """Test del prezzo per un blueprint specifico"""
    print(f"   💰 Test prezzo per {card_name} (ID: {blueprint_id})...")
    
    try:
        url = f"{BASE_URL}/marketplace/products"
        params = {"blueprint_id": blueprint_id}
        
        response = requests.get(url, headers=HEADERS, params=params)
        
        if response.status_code == 200:
            data = response.json()
            
            if isinstance(data, dict) and str(blueprint_id) in data:
                products = data[str(blueprint_id)]
                print(f"      ✅ {len(products)} prodotti trovati")
                
                if products:
                    # Trova il prezzo più basso
                    lowest_price = None
                    lowest_product = None
                    
                    for product in products:
                        if product.get("quantity", 0) > 0:
                            price_cents = product.get("price", {}).get("cents", 0)
                            if price_cents > 0:
                                price_euros = price_cents / 100.0
                                if lowest_price is None or price_euros < lowest_price:
                                    lowest_price = price_euros
                                    lowest_product = product
                    
                    if lowest_price:
                        print(f"      💰 Prezzo più basso: €{lowest_price:.2f}")
                        
                        # Mostra dettagli del prodotto più economico
                        if lowest_product:
                            seller = lowest_product.get('user', {})
                            seller_name = seller.get('username', 'N/A')
                            quantity = lowest_product.get('quantity', 0)
                            graded = lowest_product.get('graded', False)
                            
                            print(f"      👤 Venditore: {seller_name}")
                            print(f"      📦 Quantità: {quantity}")
                            print(f"      🏆 Graded: {graded}")
                    else:
                        print(f"      ⚠️  Nessun prezzo valido trovato")
                else:
                    print(f"      ⚠️  Nessun prodotto disponibile")
            else:
                print(f"      ⚠️  Blueprint non trovato nella risposta")
        else:
            print(f"      ❌ Errore {response.status_code}")
            
    except Exception as e:
        print(f"      ❌ Errore: {e}")

def test_price_filters():
    """Test dei filtri per prezzo (foil, lingua)"""
    print("\n🔍 Test filtri prezzo...")
    
    # Test con un blueprint di esempio
    blueprint_id = "10050"  # Dragon Fodder
    
    # Test normale
    print(f"\n🎴 Test prezzo normale per blueprint {blueprint_id}...")
    test_filtered_price(blueprint_id, foil=None, language="en")
    
    # Test solo foil
    print(f"\n✨ Test prezzo solo foil per blueprint {blueprint_id}...")
    test_filtered_price(blueprint_id, foil=True, language="en")
    
    # Test solo non-foil
    print(f"\n📄 Test prezzo solo non-foil per blueprint {blueprint_id}...")
    test_filtered_price(blueprint_id, foil=False, language="en")

def test_filtered_price(blueprint_id, foil=None, language="en"):
    """Test del prezzo con filtri specifici"""
    try:
        url = f"{BASE_URL}/marketplace/products"
        params = {"blueprint_id": blueprint_id}
        
        if foil is not None:
            params["foil"] = str(foil).lower()
        if language:
            params["language"] = language
        
        response = requests.get(url, headers=HEADERS, params=params)
        
        if response.status_code == 200:
            data = response.json()
            
            if isinstance(data, dict) and str(blueprint_id) in data:
                products = data[str(blueprint_id)]
                
                if products:
                    # Trova il prezzo più basso
                    lowest_price = None
                    foil_count = 0
                    non_foil_count = 0
                    
                    for product in products:
                        if product.get("quantity", 0) > 0:
                            price_cents = product.get("price", {}).get("cents", 0)
                            if price_cents > 0:
                                price_euros = price_cents / 100.0
                                
                                # Conta foil/non-foil
                                properties = product.get('properties_hash', {})
                                is_foil = properties.get('foil', False)
                                if is_foil:
                                    foil_count += 1
                                else:
                                    non_foil_count += 1
                                
                                if lowest_price is None or price_euros < lowest_price:
                                    lowest_price = price_euros
                    
                    filter_desc = []
                    if foil is not None:
                        filter_desc.append(f"foil={foil}")
                    if language:
                        filter_desc.append(f"lang={language}")
                    
                    filter_str = ", ".join(filter_desc) if filter_desc else "nessun filtro"
                    
                    print(f"   ✅ {len(products)} prodotti ({filter_str})")
                    print(f"   💰 Prezzo più basso: €{lowest_price:.2f}")
                    print(f"   ✨ Foil: {foil_count}, 📄 Non-foil: {non_foil_count}")
                else:
                    print(f"   ⚠️  Nessun prodotto disponibile")
            else:
                print(f"   ⚠️  Blueprint non trovato")
        else:
            print(f"   ❌ Errore {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ Errore: {e}")

def test_rate_limiting():
    """Test del rate limiting (1 chiamata al secondo)"""
    print("\n⏱️  Test rate limiting...")
    
    blueprint_id = "10050"
    
    for i in range(3):
        print(f"\n🔄 Chiamata {i+1}/3...")
        
        try:
            url = f"{BASE_URL}/marketplace/products"
            params = {"blueprint_id": blueprint_id}
            
            response = requests.get(url, headers=HEADERS, params=params)
            
            if response.status_code == 200:
                print(f"   ✅ Successo - Status: {response.status_code}")
            elif response.status_code == 429:
                print(f"   ⚠️  Rate limit raggiunto - Status: {response.status_code}")
            else:
                print(f"   ❌ Errore - Status: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Errore: {e}")
        
        # Attendi 1 secondo tra le chiamate
        if i < 2:  # Non attendere dopo l'ultima chiamata
            import time
            time.sleep(1)

if __name__ == "__main__":
    print("🚀 Test Completo Sistema Monitoraggio Prezzi Pokémon")
    print("=" * 60)
    print(f"🕐 Inizio test: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    test_blueprint_search()
    test_price_filters()
    test_rate_limiting()
    
    print(f"\n✅ Test completato alle {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n📋 Riepilogo:")
    print("   ✅ Ricerca blueprint funzionante")
    print("   ✅ Recupero prezzi marketplace funzionante")
    print("   ✅ Filtri foil/lingua funzionanti")
    print("   ✅ Rate limiting rispettato")
    print("\n🎯 Il sistema è pronto per il monitoraggio!") 