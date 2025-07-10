#!/usr/bin/env python3
"""
Test specifico per il prezzo della carta con blueprint ID 316749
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

def get_card_info(blueprint_id):
    """Ottiene informazioni sulla carta dal blueprint"""
    print(f"🔍 Cercando informazioni per blueprint {blueprint_id}...")
    
    try:
        url = f"{BASE_URL}/blueprints/export"
        params = {"id": blueprint_id}
        
        response = requests.get(url, headers=HEADERS, params=params)
        
        if response.status_code == 200:
            data = response.json()
            if data:
                blueprint = data[0]  # Prendi il primo risultato
                name = blueprint.get('name_en', 'N/A')
                expansion = blueprint.get('expansion', {})
                expansion_name = expansion.get('name_en', 'N/A')
                expansion_code = expansion.get('code', 'N/A')
                
                print(f"✅ Carta trovata!")
                print(f"📝 Nome: {name}")
                print(f"🎴 Set: {expansion_name} ({expansion_code})")
                
                return name, expansion_name
            else:
                print(f"⚠️  Nessun blueprint trovato con ID {blueprint_id}")
                return None, None
        else:
            print(f"❌ Errore {response.status_code}: {response.text}")
            return None, None
            
    except Exception as e:
        print(f"❌ Errore nel recupero informazioni: {e}")
        return None, None

def get_marketplace_prices(blueprint_id):
    """Ottiene i prezzi dal marketplace per un blueprint specifico"""
    print(f"\n💰 Cercando prezzi per blueprint {blueprint_id}...")
    
    try:
        url = f"{BASE_URL}/marketplace/products"
        params = {"blueprint_id": blueprint_id}
        
        response = requests.get(url, headers=HEADERS, params=params)
        
        if response.status_code == 200:
            data = response.json()
            
            if isinstance(data, dict) and str(blueprint_id) in data:
                products = data[str(blueprint_id)]
                print(f"✅ Trovati {len(products)} prodotti in vendita")
                
                if products:
                    # Analizza tutti i prodotti
                    available_products = []
                    foil_products = []
                    non_foil_products = []
                    
                    for product in products:
                        if product.get("quantity", 0) > 0:
                            price_cents = product.get("price", {}).get("cents", 0)
                            if price_cents > 0:
                                price_euros = price_cents / 100.0
                                currency = product.get("price", {}).get("currency", "EUR")
                                
                                product_info = {
                                    "id": product.get("id"),
                                    "price": price_euros,
                                    "currency": currency,
                                    "quantity": product.get("quantity"),
                                    "graded": product.get("graded", False),
                                    "seller": product.get("user", {}).get("username", "N/A"),
                                    "description": product.get("description", ""),
                                    "properties": product.get("properties_hash", {})
                                }
                                
                                available_products.append(product_info)
                                
                                # Separa foil e non-foil
                                if product_info["properties"].get("foil", False):
                                    foil_products.append(product_info)
                                else:
                                    non_foil_products.append(product_info)
                    
                    if available_products:
                        # Ordina per prezzo
                        available_products.sort(key=lambda x: x["price"])
                        
                        print(f"\n📊 ANALISI PREZZI:")
                        print(f"   📦 Prodotti disponibili: {len(available_products)}")
                        print(f"   ✨ Foil: {len(foil_products)}")
                        print(f"   📄 Non-foil: {len(non_foil_products)}")
                        
                        # Prezzo più basso assoluto
                        lowest_price = available_products[0]
                        print(f"\n💰 PREZZO PIÙ BASSO:")
                        print(f"   💶 Prezzo: €{lowest_price['price']:.2f} {lowest_price['currency']}")
                        print(f"   👤 Venditore: {lowest_price['seller']}")
                        print(f"   📦 Quantità: {lowest_price['quantity']}")
                        print(f"   🏆 Graded: {lowest_price['graded']}")
                        print(f"   ✨ Foil: {lowest_price['properties'].get('foil', False)}")
                        
                        if lowest_price['description']:
                            print(f"   📝 Descrizione: {lowest_price['description']}")
                        
                        # Top 5 prezzi più bassi
                        print(f"\n🏆 TOP 5 PREZZI PIÙ BASSI:")
                        for i, product in enumerate(available_products[:5], 1):
                            foil_status = "✨" if product["properties"].get("foil", False) else "📄"
                            graded_status = "🏆" if product["graded"] else "📦"
                            print(f"   {i}. €{product['price']:.2f} {foil_status} {graded_status} - {product['seller']}")
                        
                        # Filtra inserzioni CardTrader Zero (can_sell_via_hub)
                        cardtrader_zero_products = []
                        for product in products:
                            if product.get("quantity", 0) > 0 and product.get("user", {}).get("can_sell_via_hub", False):
                                price_cents = product.get("price", {}).get("cents", 0)
                                if price_cents > 0:
                                    price_euros = price_cents / 100.0
                                    seller = product.get("user", {}).get("username", "N/A")
                                    condition = product.get("condition", "N/A")
                                    language = product.get("language", "N/A")
                                    foil = product.get("properties_hash", {}).get("foil", False)
                                    graded = product.get("graded", False)
                                    
                                    cardtrader_zero_products.append({
                                        "price": price_euros,
                                        "seller": seller,
                                        "condition": condition,
                                        "language": language,
                                        "foil": foil,
                                        "graded": graded
                                    })
                        
                        # Analisi SOLO su CardTrader Zero
                        if cardtrader_zero_products:
                            cardtrader_zero_products.sort(key=lambda x: x["price"])
                            print(f"\n🚚 INSERZIONI CARDTRADER ZERO (can_sell_via_hub = TRUE) ({len(cardtrader_zero_products)} trovate):")
                            for i, product in enumerate(cardtrader_zero_products, 1):
                                foil_status = "✨" if product["foil"] else "📄"
                                graded_status = "🏆" if product["graded"] else "📦"
                                print(f"   {i}. {product['seller']} - €{product['price']:.2f} ({product['condition']}, {product['language']}, {foil_status}, {graded_status})")
                            # Prezzo più basso e riepilogo finale SOLO su CardTrader Zero
                            lowest_price = cardtrader_zero_products[0]["price"]
                            lowest_seller = cardtrader_zero_products[0]["seller"]
                            print(f"\n💰 PREZZO PIÙ BASSO (CardTrader Zero): €{lowest_price:.2f} - {lowest_seller}")
                            print(f"\n🏆 TOP 5 PREZZI PIÙ BASSI (CardTrader Zero):")
                            for i, product in enumerate(cardtrader_zero_products[:5], 1):
                                foil_status = "✨" if product["foil"] else "📄"
                                graded_status = "🏆" if product["graded"] else "📦"
                                print(f"   {i}. €{product['price']:.2f} {foil_status} {graded_status} - {product['seller']}")
                            return cardtrader_zero_products[0]["price"]
                        else:
                            print(f"\n❌ Nessuna inserzione CardTrader Zero trovata!")
                            return None
                    else:
                        print(f"⚠️  Nessun prodotto disponibile per l'acquisto")
                        return None
                else:
                    print(f"⚠️  Nessun prodotto trovato")
                    return None
            else:
                print(f"⚠️  Blueprint {blueprint_id} non trovato nella risposta")
                return None
        else:
            print(f"❌ Errore {response.status_code}: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Errore nel recupero prezzi: {e}")
        return None

def main():
    """Funzione principale"""
    blueprint_id = "316749"
    
    print("🚀 Test Prezzo Carta Specifica")
    print("=" * 50)
    print(f"🎴 Blueprint ID: {blueprint_id}")
    print(f"🕐 Test eseguito: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    
    # Ottieni informazioni sulla carta
    card_name, set_name = get_card_info(blueprint_id)
    
    # Ottieni i prezzi
    lowest_price = get_marketplace_prices(blueprint_id)
    
    # Riepilogo finale SOLO CardTrader Zero
    print(f"\n📋 RIEPILOGO FINALE (SOLO CardTrader Zero):")
    if lowest_price:
        print(f"   🎴 Carta: {card_name or 'N/A'}")
        print(f"   🎴 Set: {set_name or 'N/A'}")
        print(f"   🆔 Blueprint ID: {blueprint_id}")
        print(f"   💰 Prezzo più basso (CardTrader Zero): €{lowest_price:.2f}")
        print(f"   ✅ Carta disponibile per l'acquisto tramite CardTrader Zero")
    else:
        print(f"   ❌ Nessuna inserzione CardTrader Zero trovata!")
        print(f"   ⚠️  Carta non disponibile tramite CardTrader Zero")
    print(f"\n✅ Test completato!")

if __name__ == "__main__":
    main() 