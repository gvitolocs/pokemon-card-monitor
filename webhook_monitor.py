#!/usr/bin/env python3
"""
Sistema di monitoraggio con webhook per notifiche in tempo reale
"""

import requests
import json
import time
from datetime import datetime
from flask import Flask, request, jsonify

# Token di autenticazione
TOKEN = "***REMOVED***"

# Configurazione
BASE_URL = "https://api.cardtrader.com/api/v2"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

# Configurazione webhook
WEBHOOK_SECRET = "***REMOVED***"  # Dal tuo app info
WEBHOOK_URL = "https://your-app-url.com/webhook"  # URL del tuo server

# Carte da monitorare
CARDS_TO_MONITOR = [
    {"blueprint_id": "316749", "name": "Prime Catcher", "threshold": 1.0},
    {"blueprint_id": "275762", "name": "Carta 2", "threshold": 1.0}
]

app = Flask(__name__)

def get_app_info():
    """Ottiene informazioni sull'app per il webhook"""
    try:
        response = requests.get(f"{BASE_URL}/info", headers=HEADERS)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ App Info: {data}")
            return data
        else:
            print(f"❌ Errore nel ottenere app info: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Errore: {e}")
        return None

def setup_webhook():
    """Configura il webhook per le notifiche"""
    print("🔧 Configurando webhook...")
    
    # Per ora, mostriamo come sarebbe la configurazione
    webhook_config = {
        "url": WEBHOOK_URL,
        "events": ["marketplace.product.created", "marketplace.product.updated", "marketplace.product.deleted"],
        "blueprint_ids": [card["blueprint_id"] for card in CARDS_TO_MONITOR]
    }
    
    print(f"📋 Configurazione webhook:")
    print(f"   🔗 URL: {webhook_config['url']}")
    print(f"   📡 Eventi: {webhook_config['events']}")
    print(f"   🎴 Blueprint IDs: {webhook_config['blueprint_ids']}")
    
    # Nota: CardTrader potrebbe richiedere una configurazione specifica per i webhook
    print(f"⚠️  Nota: Contatta CardTrader per configurare i webhook")
    return webhook_config

def check_prices_realtime():
    """Controlla i prezzi in tempo reale"""
    print(f"\n🔍 Controllo prezzi in tempo reale...")
    print(f"🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    for card in CARDS_TO_MONITOR:
        blueprint_id = card["blueprint_id"]
        name = card["name"]
        threshold = card["threshold"]
        
        print(f"\n🎴 Controllando {name} (Blueprint {blueprint_id})...")
        
        try:
            url = f"{BASE_URL}/marketplace/products"
            params = {"blueprint_id": blueprint_id}
            
            response = requests.get(url, headers=HEADERS, params=params)
            
            if response.status_code == 200:
                data = response.json()
                
                if isinstance(data, dict) and str(blueprint_id) in data:
                    products = data[str(blueprint_id)]
                    
                    # Trova il prezzo più basso
                    lowest_price = float('inf')
                    lowest_product = None
                    
                    for product in products:
                        if product.get("quantity", 0) > 0:
                            price_cents = product.get("price", {}).get("cents", 0)
                            if price_cents > 0:
                                price_euros = price_cents / 100.0
                                if price_euros < lowest_price:
                                    lowest_price = price_euros
                                    lowest_product = product
                    
                    if lowest_product:
                        seller = lowest_product.get("user", {}).get("username", "N/A")
                        can_sell_via_hub = lowest_product.get("user", {}).get("can_sell_via_hub", False)
                        ct_zero_status = "🚚" if can_sell_via_hub else "🏪"
                        
                        print(f"   💰 Prezzo più basso: €{lowest_price:.2f} - {seller} {ct_zero_status}")
                        
                        if lowest_price <= threshold:
                            print(f"   🚨 OFFERTA SOTTO SOGLIA! €{lowest_price:.2f} ≤ €{threshold:.2f}")
                            # Qui invieresti la notifica
                            send_notification(card, lowest_product, lowest_price)
                        else:
                            print(f"   ✅ Prezzo sopra soglia: €{lowest_price:.2f} > €{threshold:.2f}")
                    else:
                        print(f"   ❌ Nessun prodotto disponibile")
                else:
                    print(f"   ❌ Blueprint non trovato")
            else:
                print(f"   ❌ Errore API: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Errore: {e}")

def send_notification(card, product, price):
    """Invia notifica per offerta sotto soglia"""
    print(f"\n📧 INVIO NOTIFICA:")
    print(f"   🎴 Carta: {card['name']}")
    print(f"   💰 Prezzo: €{price:.2f}")
    print(f"   🏪 Venditore: {product.get('user', {}).get('username', 'N/A')}")
    print(f"   🔗 Link: https://www.cardtrader.com/marketplace/products/{product.get('id')}")
    
    # Qui implementeresti l'invio della notifica email/SMS/Telegram
    # Per ora solo log

@app.route('/webhook', methods=['POST'])
def webhook_handler():
    """Gestisce i webhook di CardTrader"""
    try:
        data = request.get_json()
        
        print(f"\n📡 WEBHOOK RICEVUTO:")
        print(f"   📊 Dati: {json.dumps(data, indent=2)}")
        
        # Verifica l'autenticità del webhook (se necessario)
        # signature = request.headers.get('X-CardTrader-Signature')
        
        # Processa l'evento
        event_type = data.get('event')
        product_data = data.get('data', {})
        
        if event_type in ['marketplace.product.created', 'marketplace.product.updated']:
            blueprint_id = product_data.get('blueprint_id')
            price_cents = product_data.get('price', {}).get('cents', 0)
            price_euros = price_cents / 100.0
            
            # Controlla se è una carta che monitoriamo
            for card in CARDS_TO_MONITOR:
                if str(card['blueprint_id']) == str(blueprint_id):
                    if price_euros <= card['threshold']:
                        print(f"   🚨 NUOVA OFFERTA SOTTO SOGLIA!")
                        send_notification(card, product_data, price_euros)
                    break
        
        return jsonify({"status": "success"}), 200
        
    except Exception as e:
        print(f"❌ Errore nel webhook: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

def main():
    """Funzione principale"""
    print("🚀 Sistema di Monitoraggio con Webhook")
    print("=" * 50)
    
    # Ottieni info app
    app_info = get_app_info()
    
    # Configura webhook
    webhook_config = setup_webhook()
    
    # Controllo iniziale
    check_prices_realtime()
    
    print(f"\n📋 PROSSIMI PASSI:")
    print(f"   1. Configura un server web per ricevere i webhook")
    print(f"   2. Contatta CardTrader per attivare i webhook")
    print(f"   3. Implementa l'invio delle notifiche (email/SMS/Telegram)")
    print(f"   4. Avvia il server Flask per gestire i webhook")
    
    print(f"\n🔧 Per avviare il server webhook:")
    print(f"   python webhook_monitor.py --server")
    
    print("=" * 50)
    print("✅ Configurazione completata!")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--server":
        print("🌐 Avviando server webhook...")
        app.run(host='0.0.0.0', port=5000, debug=True)
    else:
        main() 