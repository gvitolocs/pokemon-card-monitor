#!/usr/bin/env python3
"""
Sistema di Monitoraggio Carte Pokemon - CardTrader Zero
=======================================================

Questo script monitora i prezzi delle carte Pokemon su CardTrader Zero
e invia notifiche email quando i prezzi scendono sotto una soglia specificata.

FUNZIONALITÀ:
- Monitora prezzi CardTrader Zero per blueprint specifici
- Invia email di notifica quando prezzi scendono sotto soglia
- Monitoraggio continuo ogni minuto
- Email di avvio con prezzi minimi attuali

CONFIGURAZIONE:
- Modifica TOKEN con il tuo token CardTrader
- Configura le variabili email (RESEND_API_KEY, EMAIL_FROM, EMAIL_TO)
- Modifica blueprint_ids per le carte da monitorare
- Modifica price_threshold per la soglia di prezzo

USO:
- python pokemon_monitor.py          # Test singolo
- python pokemon_monitor.py --start  # Monitoraggio continuo
"""

import os
import sys
import requests
import time
import schedule
from datetime import datetime

# ============================================================================
# CONFIGURAZIONE
# ============================================================================

# Token CardTrader (sostituisci con il tuo token)
TOKEN = "***REMOVED***"

# Configurazione API CardTrader
BASE_URL = "https://api.cardtrader.com/api/v2"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

# Carte da monitorare (Blueprint IDs)
BLUEPRINT_IDS = ["275762", "316749"]  # Prime Catcher cards

# Soglia di prezzo in euro
PRICE_THRESHOLD = 1.0

# Configurazione email (sostituisci con i tuoi dati)
try:
    from config import settings
    RESEND_API_KEY = settings.RESEND_API_KEY
    EMAIL_FROM = settings.EMAIL_FROM
    EMAIL_TO = settings.EMAIL_TO
    EMAIL_CONFIGURED = True
    print("✅ Configurazione email caricata")
except ImportError:
    print("⚠️ Configurazione email non trovata. Le email non verranno inviate.")
    EMAIL_CONFIGURED = False

# ============================================================================
# FUNZIONI PRINCIPALI
# ============================================================================

def get_card_prices(blueprint_id):
    """
    Recupera tutti i prezzi per un blueprint specifico da CardTrader
    
    Args:
        blueprint_id (str): ID del blueprint della carta
        
    Returns:
        dict: Dizionario con prezzi minimi e lista offerte CardTrader Zero
    """
    print(f"🔍 Cercando prezzi per blueprint {blueprint_id}...")
    
    try:
        # Chiamata API per ottenere tutti i prodotti
        url = f"{BASE_URL}/marketplace/products"
        params = {"blueprint_id": blueprint_id}
        response = requests.get(url, headers=HEADERS, params=params)
        
        if response.status_code != 200:
            print(f"❌ Errore API: {response.status_code}")
            return {"min_price": None, "min_price_zero": None, "offers": []}
        
        data = response.json()
        
        # Verifica se il blueprint esiste nei dati
        if str(blueprint_id) not in data:
            print(f"❌ Blueprint {blueprint_id} non trovato")
            return {"min_price": None, "min_price_zero": None, "offers": []}
        
        products = data[str(blueprint_id)]
        print(f"✅ Trovati {len(products)} prodotti totali")
        
        # Calcola prezzi minimi
        min_price = None
        min_price_zero = None
        cardtrader_zero_offers = []
        
        for product in products:
            price_cents = product.get("price", {}).get("cents", 0)
            if price_cents <= 0:
                continue
                
            price_euros = price_cents / 100.0
            
            # Prezzo minimo assoluto
            if min_price is None or price_euros < min_price:
                min_price = price_euros
            
            # Prezzo minimo CardTrader Zero
            if product.get("user", {}).get("can_sell_via_hub", False):
                if min_price_zero is None or price_euros < min_price_zero:
                    min_price_zero = price_euros
                
                # Aggiungi alle offerte CardTrader Zero
                cardtrader_zero_offers.append({
                    "price": price_euros,
                    "seller": product.get("user", {}).get("username", "N/A"),
                    "product_id": product.get("id"),
                    "condition": product.get("condition", "N/A"),
                    "language": product.get("language", "N/A")
                })
        
        # Ordina offerte CardTrader Zero per prezzo
        cardtrader_zero_offers.sort(key=lambda x: x["price"])
        
        print(f"💰 Prezzo minimo assoluto: €{min_price:.2f}" if min_price else "💰 Nessun prezzo trovato")
        print(f"🚚 Prezzo minimo CardTrader Zero: €{min_price_zero:.2f}" if min_price_zero else "🚚 Nessun prezzo CardTrader Zero")
        print(f"📦 Offerte CardTrader Zero trovate: {len(cardtrader_zero_offers)}")
        
        return {
            "min_price": min_price,
            "min_price_zero": min_price_zero,
            "offers": cardtrader_zero_offers
        }
        
    except Exception as e:
        print(f"❌ Errore nel recupero prezzi: {e}")
        return {"min_price": None, "min_price_zero": None, "offers": []}

def send_email(subject, body):
    """
    Invia email tramite Resend API
    
    Args:
        subject (str): Oggetto dell'email
        body (str): Corpo dell'email in HTML
    """
    if not EMAIL_CONFIGURED:
        print("⚠️ Email non configurata")
        return False
    
    try:
        response = requests.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {RESEND_API_KEY}"},
            json={
                "from": EMAIL_FROM,
                "to": EMAIL_TO,
                "subject": subject,
                "html": body
            }
        )
        
        if response.status_code == 200:
            print("✅ Email inviata con successo!")
            return True
        else:
            print(f"❌ Errore invio email: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Errore durante l'invio email: {e}")
        return False

def get_card_link(blueprint_id):
    """
    Restituisce il link alla carta basato sul blueprint ID
    
    Args:
        blueprint_id (str): ID del blueprint
        
    Returns:
        str: URL della carta
    """
    if blueprint_id == "275762":
        return "https://www.cardtrader.com/cards/prime-catcher-157-162-temporal-forces"
    elif blueprint_id == "316749":
        return "https://www.cardtrader.com/cards/prime-catcher-119-131-prismatic-evolutions"
    else:
        return f"https://www.cardtrader.com/marketplace/products/{blueprint_id}"

def send_notification_email(blueprint_id, lowest_price):
    """
    Invia email di notifica per prezzo sotto soglia
    
    Args:
        blueprint_id (str): ID del blueprint
        lowest_price (float): Prezzo più basso trovato
    """
    subject = f"🚨 Prezzo CardTrader Zero - {blueprint_id}"
    card_link = get_card_link(blueprint_id)
    
    body = f"""
    <h3>🎴 Carta trovata sotto soglia!</h3>
    <p><strong>Blueprint ID:</strong> {blueprint_id}</p>
    <p><strong>Prezzo più basso:</strong> €{lowest_price:.2f}</p>
    <p><strong>Timestamp:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    <p><a href="{card_link}">🔗 Vai alla carta</a></p>
    """
    
    send_email(subject, body)

def send_startup_email():
    """
    Invia email di avvio con prezzi minimi attuali
    """
    subject = "🚀 Avvio Monitoraggio CardTrader Zero"
    body = f"<h3>Monitoraggio avviato alle {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</h3><br>"
    
    for blueprint_id in BLUEPRINT_IDS:
        print(f"\n--- Controllo {blueprint_id} per email di avvio ---")
        prices = get_card_prices(blueprint_id)
        
        body += f"<h4>Blueprint {blueprint_id}:</h4>"
        body += f"<p>Prezzo minimo assoluto: {'€' + str(prices['min_price']) if prices['min_price'] else 'Nessuna offerta'}</p>"
        body += f"<p>Prezzo minimo CardTrader Zero: {'€' + str(prices['min_price_zero']) if prices['min_price_zero'] else 'Nessuna offerta'}</p>"
        body += f"<p><a href='{get_card_link(blueprint_id)}'>🔗 Link alla carta</a></p><br>"
    
    send_email(subject, body)

def check_prices():
    """
    Controlla i prezzi per tutte le carte e invia email riepilogativa ogni minuto
    """
    print(f"\n🕐 Controllo prezzi alle {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # Raccogli dati per email riepilogativa
    email_data = []
    
    for blueprint_id in BLUEPRINT_IDS:
        print(f"\n--- Blueprint ID: {blueprint_id} ---")
        prices = get_card_prices(blueprint_id)
        
        # Controlla se ci sono offerte sotto soglia
        offers_under_threshold = [
            offer for offer in prices["offers"] 
            if offer["price"] <= PRICE_THRESHOLD
        ]
        
        # Salva dati per email
        email_data.append({
            "blueprint_id": blueprint_id,
            "min_price": prices["min_price"],
            "min_price_zero": prices["min_price_zero"],
            "offers_under_threshold": offers_under_threshold
        })
        
        if offers_under_threshold:
            lowest_price = offers_under_threshold[0]["price"]
            print(f"🚨 TROVATA OFFERTA SOTTO SOGLIA: €{lowest_price:.2f}")
            print(f"📧 Invio notifica email...")
            send_notification_email(blueprint_id, lowest_price)
        else:
            print(f"✅ Nessuna offerta sotto €{PRICE_THRESHOLD:.2f}")
    
    # Invia email riepilogativa ogni minuto
    send_summary_email(email_data)
    
    print("=" * 60)

def send_summary_email(email_data):
    """
    Invia email riepilogativa con tutti i prezzi minimi
    
    Args:
        email_data (list): Lista con dati prezzi per ogni blueprint
    """
    subject = f"📊 Riepilogo Prezzi - {datetime.now().strftime('%H:%M:%S')}"
    
    body = f"""
    <h3>📊 Riepilogo Prezzi alle {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</h3>
    <p><strong>Soglia prezzo:</strong> €{PRICE_THRESHOLD:.2f}</p>
    <hr>
    """
    
    for data in email_data:
        blueprint_id = data["blueprint_id"]
        min_price = data["min_price"]
        min_price_zero = data["min_price_zero"]
        offers_under = data["offers_under_threshold"]
        
        body += f"""
        <h4>🎴 Blueprint {blueprint_id}</h4>
        <p><strong>Prezzo minimo assoluto:</strong> {'€' + f'{min_price:.2f}' if min_price else 'Nessuna offerta'}</p>
        <p><strong>Prezzo minimo CardTrader Zero:</strong> {'€' + f'{min_price_zero:.2f}' if min_price_zero else 'Nessuna offerta'}</p>
        <p><strong>Offerte sotto soglia:</strong> {len(offers_under)}</p>
        <p><a href="{get_card_link(blueprint_id)}">🔗 Link alla carta</a></p>
        """
        
        if offers_under:
            body += f"<p style='color: red; font-weight: bold;'>🚨 OFFERTE SOTTO SOGLIA TROVATE!</p>"
        
        body += "<hr>"
    
    body += f"""
    <p><small>Monitoraggio automatico CardTrader Zero<br>
    Controllo ogni minuto</small></p>
    """
    
    send_email(subject, body)

def run_continuous_monitoring():
    """
    Avvia il monitoraggio continuo
    """
    print("🚀 Avvio monitoraggio continuo CardTrader Zero")
    print(f"🎯 Soglia prezzo: €{PRICE_THRESHOLD:.2f}")
    print(f"📦 Carte monitorate: {len(BLUEPRINT_IDS)}")
    print("📧 Email riepilogativa ogni minuto")
    print("⏰ Controllo ogni minuto")
    print("=" * 60)
    
    # Invia email di avvio
    print("📧 Invio email di avvio...")
    send_startup_email()
    
    # Programma il controllo ogni minuto
    schedule.every(1).minutes.do(check_prices)
    
    # Loop infinito
    while True:
        schedule.run_pending()
        time.sleep(60)

def run_single_check():
    """
    Esegue un controllo singolo
    """
    print("🔍 Controllo singolo prezzi CardTrader Zero")
    print(f"🎯 Soglia prezzo: €{PRICE_THRESHOLD:.2f}")
    print(f"📦 Carte monitorate: {len(BLUEPRINT_IDS)}")
    print("=" * 60)
    
    check_prices()
    print("\n✅ Controllo completato!")

# ============================================================================
# MAIN
# ============================================================================

def main():
    """
    Funzione principale
    """
    print("🎴 Sistema di Monitoraggio Carte Pokemon - CardTrader Zero")
    print("=" * 60)
    
    # Controlla argomenti
    if len(sys.argv) > 1 and sys.argv[1] == "--start":
        try:
            import schedule
            run_continuous_monitoring()
        except ImportError:
            print("❌ Errore: libreria 'schedule' non installata!")
            print("💡 Installa con: pip install schedule")
            return
    else:
        run_single_check()
        print("\n💡 Per avviare il monitoraggio continuo:")
        print("   python pokemon_monitor.py --start")

if __name__ == "__main__":
    main() 