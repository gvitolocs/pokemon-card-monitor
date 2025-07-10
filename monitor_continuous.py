#!/usr/bin/env python3
"""
Monitoraggio continuo CardTrader Zero con notifiche email ogni 30 minuti
"""

import os
import sys
import requests
import time
import schedule
from datetime import datetime

# Aggiungi il path del backend per importare i servizi
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

# Token di autenticazione CardTrader
TOKEN = "***REMOVED***"

# Configurazione API
BASE_URL = "https://api.cardtrader.com/api/v2"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

# Configurazione email
try:
    from config import settings
    RESEND_API_KEY = settings.RESEND_API_KEY
    EMAIL_FROM = settings.EMAIL_FROM
    EMAIL_TO = settings.EMAIL_TO
    EMAIL_CONFIGURED = True
    print(f"✅ Email configurata: {EMAIL_TO}")
except ImportError:
    print("⚠️ Configurazione email non trovata. Le email non verranno inviate.")
    EMAIL_CONFIGURED = False

def get_cardtrader_zero_prices(blueprint_id, price_threshold=1.0):
    """Ottiene i prezzi CardTrader Zero e controlla se sono sotto soglia"""
    try:
        url = f"{BASE_URL}/marketplace/products"
        params = {"blueprint_id": blueprint_id}
        
        response = requests.get(url, headers=HEADERS, params=params)
        
        if response.status_code == 200:
            data = response.json()
            
            if isinstance(data, dict) and str(blueprint_id) in data:
                products = data[str(blueprint_id)]
                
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
                
                if cardtrader_zero_products:
                    # Ordina per prezzo
                    cardtrader_zero_products.sort(key=lambda x: x["price"])
                    return cardtrader_zero_products
                else:
                    return []
            else:
                return []
        else:
            print(f"❌ Errore API {response.status_code}: {response.text}")
            return []
            
    except Exception as e:
        print(f"❌ Errore: {e}")
        return []

def send_notification_email(blueprint_id, lowest_price, seller, timestamp):
    """Invia un'email di notifica con il prezzo più basso trovato."""
    if not EMAIL_CONFIGURED:
        print("⚠️ Email non configurata. Non invio la notifica.")
        return

    try:
        subject = f"💰 CardTrader Zero - Prezzo {lowest_price:.2f}€ (Blueprint {blueprint_id})"
        
        html_content = f"""
        <h2>🎴 Monitoraggio CardTrader Zero</h2>
        <p><strong>Blueprint ID:</strong> {blueprint_id}</p>
        <p><strong>Prezzo più basso:</strong> €{lowest_price:.2f}</p>
        <p><strong>Venditore:</strong> {seller}</p>
        <p><strong>Timestamp:</strong> {timestamp}</p>
        <p><strong>Link:</strong> <a href="https://www.cardtrader.com/marketplace/products/{blueprint_id}">CardTrader Marketplace</a></p>
        <hr>
        <p><em>Monitoraggio automatico ogni 30 minuti</em></p>
        """

        print(f"💌 Invio email per {blueprint_id} - €{lowest_price:.2f} ({seller})")
        
        response = requests.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {RESEND_API_KEY}"},
            json={
                "from": EMAIL_FROM,
                "to": EMAIL_TO,
                "subject": subject,
                "html": html_content
            }
        )
        
        if response.status_code == 200:
            print("✅ Email inviata con successo!")
        else:
            print(f"❌ Errore invio email: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"❌ Errore durante l'invio dell'email: {e}")

def monitor_and_notify():
    """Funzione principale per il monitoraggio e notifica."""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"\n🕐 Controllo prezzi alle {timestamp}")
    print("=" * 60)
    
    blueprint_ids = ["275762", "316749"]  # Prime Catcher
    price_threshold = 1.0
    
    results = []
    
    for blueprint_id in blueprint_ids:
        print(f"\n🔍 Controllando Blueprint ID: {blueprint_id}")
        offers = get_cardtrader_zero_prices(blueprint_id, price_threshold)
        
        if offers:
            lowest_offer = offers[0]
            lowest_price = lowest_offer["price"]
            seller = lowest_offer["seller"]
            
            print(f"   💰 Prezzo più basso: €{lowest_price:.2f} - {seller}")
            
            # Invia email se il prezzo è sotto soglia
            if lowest_price <= price_threshold:
                send_notification_email(blueprint_id, lowest_price, seller, timestamp)
            
            results.append({
                "blueprint_id": blueprint_id,
                "lowest_price": lowest_price,
                "seller": seller,
                "under_threshold": lowest_price <= price_threshold
            })
        else:
            print(f"   ❌ Nessuna offerta CardTrader Zero trovata")
            results.append({
                "blueprint_id": blueprint_id,
                "lowest_price": None,
                "seller": None,
                "under_threshold": False
            })
    
    # Riepilogo
    print(f"\n📊 RIEPILOGO:")
    for result in results:
        if result["lowest_price"]:
            status = "🚨" if result["under_threshold"] else "✅"
            print(f"   {status} Blueprint {result['blueprint_id']}: €{result['lowest_price']:.2f} - {result['seller']}")
        else:
            print(f"   ❌ Blueprint {result['blueprint_id']}: Nessuna offerta")
    
    print("=" * 60)

def run_continuous_monitoring():
    """Avvia il monitoraggio continuo ogni 30 minuti."""
    print("🚀 Avvio monitoraggio continuo CardTrader Zero")
    print("📧 Email ogni 30 minuti con il prezzo più basso")
    print("🎯 Soglia prezzo: ≤€1.00")
    print("⏰ Controllo ogni 30 minuti")
    print("=" * 60)
    
    # Esegui il primo controllo immediatamente
    monitor_and_notify()
    
    # Programma il controllo ogni 30 minuti
    schedule.every(30).minutes.do(monitor_and_notify)
    
    print("🔄 Monitoraggio attivo. Premi Ctrl+C per fermare.")
    
    # Loop infinito per mantenere il programma attivo
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Controlla ogni minuto se ci sono job da eseguire
    except KeyboardInterrupt:
        print("\n⏹️ Monitoraggio fermato dall'utente")

if __name__ == "__main__":
    run_continuous_monitoring() 