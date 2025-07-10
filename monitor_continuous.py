#!/usr/bin/env python3
"""
Monitoraggio continuo CardTrader Zero con notifiche email ogni 30 minuti
+ Health check endpoint per UptimeRobot
"""

import os
import sys
import requests
import time
import schedule
from datetime import datetime
from flask import Flask
import threading

# Aggiungi il path del backend per importare i servizi
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

# Flask app per health check
app = Flask(__name__)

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
    # Fallback per variabili d'ambiente (deployment)
    RESEND_API_KEY = os.getenv("RESEND_API_KEY")
    EMAIL_FROM = os.getenv("EMAIL_FROM", "onboarding@resend.dev")
    EMAIL_TO = os.getenv("EMAIL_TO")
    EMAIL_CONFIGURED = bool(RESEND_API_KEY and EMAIL_TO)
    if EMAIL_CONFIGURED:
        print(f"✅ Email configurata da variabili d'ambiente: {EMAIL_TO}")
    else:
        print("⚠️ Configurazione email non trovata. Le email non verranno inviate.")

# Variabili globali per health check
last_check_time = None
last_check_status = "OK"
monitoring_active = True

@app.route('/')
@app.route('/', methods=['GET', 'HEAD'])
def health_check():
    """Endpoint per UptimeRobot health check"""
    global last_check_time, last_check_status, monitoring_active
    
    if not monitoring_active:
        return {"status": "ERROR", "message": "Monitoring not active"}, 500
    
    if last_check_time is None:
        return {"status": "STARTING", "message": "Service starting up"}, 200
    
    # Calcola quanto tempo è passato dall'ultimo check
    time_diff = datetime.now() - last_check_time
    minutes_since_last_check = time_diff.total_seconds() / 60
    
    if minutes_since_last_check > 120:  # Più di 2 ore
        return {"status": "WARNING", "message": f"Last check was {minutes_since_last_check:.1f} minutes ago"}, 200
    
    return {
        "status": "OK", 
        "message": "Pokemon card monitoring active",
        "last_check": last_check_time.isoformat(),
        "minutes_since_last_check": round(minutes_since_last_check, 1)
    }, 200

@app.route('/api/v1/keep-alive')
@app.route('/api/v1/keep-alive', methods=['GET', 'HEAD'])
def keep_alive():
    """Endpoint keep-alive per UptimeRobot"""
    global last_check_time, monitoring_active
    
    if not monitoring_active:
        return {"status": "ERROR", "message": "Service not active"}, 500
    
    if last_check_time is None:
        return {"status": "STARTING", "message": "Service starting up"}, 200
    
    # Calcola quanto tempo è passato dall'ultimo check
    time_diff = datetime.now() - last_check_time
    minutes_since_last_check = time_diff.total_seconds() / 60
    
    if minutes_since_last_check > 120:  # Più di 2 ore
        return {"status": "WARNING", "message": f"Last check was {minutes_since_last_check:.1f} minutes ago"}, 200
    
    return {
        "status": "OK", 
        "message": "Pokemon card monitoring active",
        "last_check": last_check_time.isoformat(),
        "minutes_since_last_check": round(minutes_since_last_check, 1),
        "uptime": "Running"
    }, 200

@app.route('/status')
def detailed_status():
    """Endpoint dettagliato per debugging"""
    return {
        "service": "Pokemon Card Monitor",
        "monitoring_active": monitoring_active,
        "last_check_time": last_check_time.isoformat() if last_check_time else None,
        "last_check_status": last_check_status,
        "email_configured": EMAIL_CONFIGURED,
        "uptime": "Running"
    }, 200

def run_flask_app():
    """Avvia il server Flask in un thread separato"""
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port, debug=False)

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

def send_startup_email(results, timestamp):
    """Invia un'email di avvio con i prezzi attuali in formato discorsivo."""
    if not EMAIL_CONFIGURED:
        print("⚠️ Email non configurata. Non invio l'email di avvio.")
        return

    try:
        subject = f"Riepilogo prezzi alle {timestamp}"
        # Corpo email discorsivo
        body = f"<pre>Riepilogo prezzi alle {timestamp}\n\n"
        for result in results:
            blueprint_id = result["blueprint_id"]
            # Link statico per blueprint noti
            if blueprint_id == "275762":
                link = "https://www.cardtrader.com/cards/prime-catcher-157-162-temporal-forces"
            elif blueprint_id == "316749":
                link = "https://www.cardtrader.com/cards/prime-catcher-119-131-prismatic-evolutions"
            else:
                link = f"https://www.cardtrader.com/marketplace/products/{blueprint_id}"
            # Prezzo minimo CardTrader Zero
            if result["lowest_price"] is not None:
                prezzo_zero = f"€{result['lowest_price']:.2f}"
            else:
                prezzo_zero = "Nessuna offerta"
            # Stato soglia
            if result["lowest_price"] is not None and result["under_threshold"]:
                stato = "🚨 Offerta sotto soglia!"
            elif result["lowest_price"] is not None:
                stato = "✅ Nessuna offerta sotto soglia"
            else:
                stato = "❌ Nessuna offerta CardTrader Zero"
            # Per il prezzo minimo assoluto, faccio una chiamata diretta all'API (solo per questa email)
            try:
                url = f"https://api.cardtrader.com/api/v2/marketplace/products"
                params = {"blueprint_id": blueprint_id}
                response = requests.get(url, headers=HEADERS, params=params)
                if response.status_code == 200:
                    data = response.json()
                    products = data.get(str(blueprint_id), [])
                    if products:
                        min_abs = min([p.get("price", {}).get("cents", 9999999) for p in products if p.get("price", {}).get("cents")])
                        prezzo_assoluto = f"€{min_abs/100:.2f}" if min_abs != 9999999 else "Nessuna offerta"
                    else:
                        prezzo_assoluto = "Nessuna offerta"
                else:
                    prezzo_assoluto = "Errore API"
            except Exception:
                prezzo_assoluto = "Errore API"
            # Componi la sezione
            body += f"Blueprint {blueprint_id}:\n"
            body += f"  Prezzo minimo assoluto: {prezzo_assoluto}\n"
            body += f"  Prezzo minimo CardTrader Zero: {prezzo_zero}\n"
            body += f"  Link alla carta: {link}\n"
            body += f"  {stato}\n\n"
        body += "</pre>"

        print(f"💌 Invio email di avvio con {len(results)} blueprint (formato discorsivo)")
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
            print("✅ Email di avvio inviata con successo!")
        else:
            print(f"❌ Errore invio email di avvio: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Errore durante l'invio dell'email di avvio: {e}")

def monitor_and_notify():
    """Funzione principale per il monitoraggio e notifica."""
    global last_check_time, last_check_status
    last_check_time = datetime.now()
    last_check_status = "OK"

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
    
    return results

def run_continuous_monitoring():
    """Avvia il monitoraggio continuo ogni ora."""
    # Leggi l'intervallo dalla variabile d'ambiente
    check_interval = int(os.getenv("CHECK_INTERVAL_MINUTES", "60"))
    
    print("🚀 Avvio monitoraggio continuo CardTrader Zero")
    print("📧 Email ogni ora con il prezzo più basso")
    print("🎯 Soglia prezzo: ≤€1.00")
    print(f"⏰ Controllo ogni {check_interval} minuti")
    print("=" * 60)
    
    # Esegui il primo controllo immediatamente
    initial_results = monitor_and_notify()
    
    # Invia email di avvio con i prezzi attuali
    startup_timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    send_startup_email(initial_results, startup_timestamp)
    
    # Programma il controllo ogni X minuti
    schedule.every(check_interval).minutes.do(monitor_and_notify)
    
    print("🔄 Monitoraggio attivo. Premi Ctrl+C per fermare.")
    
    # Loop infinito per mantenere il programma attivo
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Controlla ogni minuto se ci sono job da eseguire
    except KeyboardInterrupt:
        print("\n⏹️ Monitoraggio fermato dall'utente")

if __name__ == "__main__":
    # Avvia il server Flask in un thread separato
    flask_thread = threading.Thread(target=run_flask_app)
    flask_thread.start()

    # Avvia il monitoraggio continuo in un thread separato
    monitor_thread = threading.Thread(target=run_continuous_monitoring)
    monitor_thread.start()

    # Attendi che uno dei thread termini (ciò che succede quando Ctrl+C viene premuto)
    flask_thread.join()
    monitor_thread.join() 