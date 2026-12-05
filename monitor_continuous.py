#!/usr/bin/env python3
"""
Monitoraggio continuo CardTrader Zero con notifiche email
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
import signal

# =============================================================================
# CONFIGURAZIONE STANDALONE - POKEMON CARD MONITOR
# =============================================================================

# Flask app per health check
app = Flask(__name__)

# Credenziali: si leggono solo dalle variabili d'ambiente. I valori segnaposto usati
# nella documentazione non sono credenziali valide.
PLACEHOLDER_VALUES = frozenset(
    {"your_cardtrader_token", "your_resend_api_key", "***REMOVED***"}
)

def read_credential_from_env(name):
    """Legge una credenziale dall'ambiente. None se manca, è vuota o è un segnaposto."""
    value = os.getenv(name, "").strip()
    if not value or value in PLACEHOLDER_VALUES:
        return None
    return value

# Token di autenticazione CardTrader (obbligatorio, solo da variabile d'ambiente)
TOKEN = read_credential_from_env("CARDTRADER_TOKEN")
if TOKEN is None:
    print("❌ Variabile d'ambiente CARDTRADER_TOKEN mancante o vuota: impostala nell'ambiente prima di avviare il monitoraggio, nessuna richiesta verrà inviata.", flush=True)
    sys.exit(1)

# Configurazione API
BASE_URL = "https://api.cardtrader.com/api/v2"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
    "Cache-Control": "no-cache, no-store, must-revalidate",
    "Pragma": "no-cache",
    "Expires": "0"
}

# Configurazione monitoraggio
BLUEPRINT_IDS = ["275762", "316749"]  # Prime Catcher cards
PRICE_THRESHOLD = float(os.getenv("PRICE_THRESHOLD", "1.0"))  # Soglia prezzo in euro
CHECK_INTERVAL_MINUTES = int(os.getenv("CHECK_INTERVAL_MINUTES", "60"))  # Intervallo controlli

# Configurazione email
RESEND_API_KEY = read_credential_from_env("RESEND_API_KEY")
EMAIL_FROM = os.getenv("EMAIL_FROM", "onboarding@resend.dev")
EMAIL_TO = os.getenv("EMAIL_TO")
EMAIL_CONFIGURED = bool(RESEND_API_KEY and EMAIL_TO)

if EMAIL_CONFIGURED:
    print(f"✅ Email configurata: {EMAIL_TO}")
else:
    print("⚠️ Configurazione email non trovata. Le email non verranno inviate.")
    print("   Imposta le variabili d'ambiente:")
    print("   - RESEND_API_KEY: La tua API key di Resend")
    print("   - EMAIL_FROM: Email mittente (default: onboarding@resend.dev)")
    print("   - EMAIL_TO: Email destinatario")

# Variabili globali per health check (thread-safe con lock)
import threading
health_lock = threading.Lock()
last_check_time = None
last_check_status = "OK"
monitoring_active = True
shutdown_event = threading.Event()

def signal_handler(signum, frame):
    """Gestisce il segnale di shutdown"""
    print(f"\n🛑 Ricevuto segnale {signum}, avvio shutdown...", flush=True)
    shutdown_event.set()
    global monitoring_active
    with health_lock:
        monitoring_active = False

# Registra i signal handler
signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

@app.route('/')
@app.route('/', methods=['GET', 'HEAD'])
def health_check():
    """Endpoint per UptimeRobot health check"""
    global last_check_time, last_check_status, monitoring_active
    
    with health_lock:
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
    
    with health_lock:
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
    with health_lock:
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
    try:
        port = int(os.environ.get('PORT', 8000))
        app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)
    except Exception as e:
        print(f"❌ Errore nel server Flask: {e}")

def get_cardtrader_zero_prices(blueprint_id, price_threshold=1.0):
    """Ottiene i prezzi CardTrader Zero e controlla se sono sotto soglia"""
    try:
        url = f"{BASE_URL}/marketplace/products"
        params = {"blueprint_id": blueprint_id}
        
        response = requests.get(url, headers=HEADERS, params=params, timeout=30)
        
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
            
    except requests.exceptions.Timeout:
        print(f"❌ Timeout API per blueprint {blueprint_id}")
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
        <p><em>Monitoraggio automatico</em></p>
        """

        print(f"💌 Invio email per {blueprint_id} - €{lowest_price:.2f} ({seller})", flush=True)
        
        response = requests.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {RESEND_API_KEY}"},
            json={
                "from": EMAIL_FROM,
                "to": EMAIL_TO,
                "subject": subject,
                "html": html_content
            },
            timeout=30
        )
        
        if response.status_code == 200:
            print("✅ Email inviata con successo!", flush=True)
        else:
            print(f"❌ Errore invio email: {response.status_code} - {response.text}", flush=True)
            
    except Exception as e:
        print(f"❌ Errore durante l'invio dell'email: {e}", flush=True)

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

            # Stato soglia
            if result["lowest_price"] is not None and result["under_threshold"]:
                stato = "🚨 Offerta sotto soglia!"
            elif result["lowest_price"] is not None:
                stato = "✅ Nessuna offerta sotto soglia"
            else:
                stato = "❌ Nessuna offerta CardTrader Zero"
            # Per il prezzo minimo CardTrader Zero, uso la stessa logica del monitoraggio
            try:
                offers = get_cardtrader_zero_prices(blueprint_id, 1.0)
                if offers:
                    min_zero = offers[0]["price"]
                    prezzo_assoluto = f"€{min_zero:.2f}"
                else:
                    prezzo_assoluto = "Nessuna offerta CardTrader Zero"
            except Exception:
                prezzo_assoluto = "Errore API"
            # Componi la sezione
            body += f"Blueprint {blueprint_id}:\n"
            body += f"  Prezzo minimo CardTrader Zero: {prezzo_assoluto}\n"
            body += f"  Link alla carta: {link}\n"
            body += f"  {stato}\n\n"
        body += "</pre>"

        print(f"💌 Invio email di avvio con {len(results)} blueprint (formato discorsivo)", flush=True)
        response = requests.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {RESEND_API_KEY}"},
            json={
                "from": EMAIL_FROM,
                "to": EMAIL_TO,
                "subject": subject,
                "html": body
            },
            timeout=30
        )
        if response.status_code == 200:
            print("✅ Email di avvio inviata con successo!", flush=True)
        else:
            print(f"❌ Errore invio email di avvio: {response.status_code} - {response.text}", flush=True)
    except Exception as e:
        print(f"❌ Errore durante l'invio dell'email di avvio: {e}", flush=True)

def send_hourly_summary_email(results, timestamp):
    """Invia un'email di riepilogo ogni ora con i prezzi attuali."""
    if not EMAIL_CONFIGURED:
        print("⚠️ Email non configurata. Non invio l'email di riepilogo.")
        return

    try:
        subject = f"📊 Riepilogo orario prezzi - {timestamp}"
        
        # Corpo email con formato migliorato
        body = f"""
        <h2>📊 Riepilogo Prezzi CardTrader Zero</h2>
        <p><strong>Timestamp:</strong> {timestamp}</p>
        <p><strong>Soglia prezzo:</strong> ≤€{PRICE_THRESHOLD:.2f}</p>
        <hr>
        """
        
        for result in results:
            blueprint_id = result["blueprint_id"]
            
            # Link statico per blueprint noti
            if blueprint_id == "275762":
                link = "https://www.cardtrader.com/cards/prime-catcher-157-162-temporal-forces"
                card_name = "Prime Catcher (Temporal Forces)"
            elif blueprint_id == "316749":
                link = "https://www.cardtrader.com/cards/prime-catcher-119-131-prismatic-evolutions"
                card_name = "Prime Catcher (Prismatic Evolutions)"
            else:
                link = f"https://www.cardtrader.com/marketplace/products/{blueprint_id}"
                card_name = f"Blueprint {blueprint_id}"

            if result["lowest_price"] is not None:
                price = result["lowest_price"]
                seller = result["seller"]
                
                if result["under_threshold"]:
                    status_icon = "🚨"
                    status_text = "PREZZO SOTTO SOGLIA!"
                    price_color = "color: red; font-weight: bold;"
                else:
                    status_icon = "✅"
                    status_text = "Prezzo sopra soglia"
                    price_color = "color: green;"
                
                body += f"""
                <div style="margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px;">
                    <h3>{status_icon} {card_name}</h3>
                    <p><strong>Prezzo più basso:</strong> <span style="{price_color}">€{price:.2f}</span></p>
                    <p><strong>Venditore:</strong> {seller}</p>
                    <p><strong>Stato:</strong> {status_text}</p>
                    <p><a href="{link}" target="_blank">🔗 Vedi su CardTrader</a></p>
                </div>
                """
            else:
                body += f"""
                <div style="margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; background-color: #f9f9f9;">
                    <h3>❌ {card_name}</h3>
                    <p><strong>Stato:</strong> Nessuna offerta CardTrader Zero disponibile</p>
                    <p><a href="{link}" target="_blank">🔗 Vedi su CardTrader</a></p>
                </div>
                """
        
        body += """
        <hr>
        <p><em>Monitoraggio automatico - Controllo ogni ora</em></p>
        """

        print(f"💌 Invio email di riepilogo orario con {len(results)} blueprint", flush=True)
        response = requests.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {RESEND_API_KEY}"},
            json={
                "from": EMAIL_FROM,
                "to": EMAIL_TO,
                "subject": subject,
                "html": body
            },
            timeout=30
        )
        if response.status_code == 200:
            print("✅ Email di riepilogo orario inviata con successo!", flush=True)
        else:
            print(f"❌ Errore invio email di riepilogo: {response.status_code} - {response.text}", flush=True)
    except Exception as e:
        print(f"❌ Errore durante l'invio dell'email di riepilogo: {e}", flush=True)

def monitor_and_notify():
    """Funzione principale per il monitoraggio e notifica."""
    global last_check_time, last_check_status
    
    with health_lock:
        last_check_time = datetime.now()
        last_check_status = "OK"

    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"\n🕐 Controllo prezzi alle {timestamp}", flush=True)
    print("=" * 60, flush=True)
    
    results = []
    
    for blueprint_id in BLUEPRINT_IDS:
        print(f"\n🔍 Controllando Blueprint ID: {blueprint_id}", flush=True)
        offers = get_cardtrader_zero_prices(blueprint_id, PRICE_THRESHOLD)
        
        # Delay tra le richieste per evitare rate limiting
        if blueprint_id != BLUEPRINT_IDS[-1]:  # Non aspettare dopo l'ultimo
            print("   ⏳ Attendo 2 secondi tra le richieste...", flush=True)
            time.sleep(2)
        
        if offers:
            lowest_offer = offers[0]
            lowest_price = lowest_offer["price"]
            seller = lowest_offer["seller"]
            
            print(f"   💰 Prezzo più basso: €{lowest_price:.2f} - {seller}", flush=True)
            
            # Mostra le prime 3 offerte per debug
            print(f"   📋 Prime 3 offerte CardTrader Zero:", flush=True)
            for i, offer in enumerate(offers[:3]):
                print(f"      {i+1}. €{offer['price']:.2f} - {offer['seller']}", flush=True)
            
            # Invia email se il prezzo è sotto soglia
            if lowest_price <= PRICE_THRESHOLD:
                send_notification_email(blueprint_id, lowest_price, seller, timestamp)
            
            results.append({
                "blueprint_id": blueprint_id,
                "lowest_price": lowest_price,
                "seller": seller,
                "under_threshold": lowest_price <= PRICE_THRESHOLD
            })
        else:
            print(f"   ❌ Nessuna offerta CardTrader Zero trovata", flush=True)
            results.append({
                "blueprint_id": blueprint_id,
                "lowest_price": None,
                "seller": None,
                "under_threshold": False
            })
    
    # Riepilogo
    print(f"\n📊 RIEPILOGO:", flush=True)
    for result in results:
        if result["lowest_price"]:
            status = "🚨" if result["under_threshold"] else "✅"
            print(f"   {status} Blueprint {result['blueprint_id']}: €{result['lowest_price']:.2f} - {result['seller']}", flush=True)
        else:
            print(f"   ❌ Blueprint {result['blueprint_id']}: Nessuna offerta", flush=True)
    
    print("=" * 60, flush=True)
    
    # Invia email di riepilogo ogni ora (indipendentemente dal prezzo)
    send_hourly_summary_email(results, timestamp)
    
    return results

def log_heartbeat():
    """Log di heartbeat ogni 1 minuto per Render"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"💓 Heartbeat - {timestamp} - Monitor attivo e funzionante", flush=True)

def run_continuous_monitoring():
    """Avvia il monitoraggio continuo."""
    print("🚀 Avvio monitoraggio continuo CardTrader Zero", flush=True)
    print("📧 Email di riepilogo ogni ora + notifiche per prezzi sotto soglia", flush=True)
    print(f"🎯 Soglia prezzo: ≤€{PRICE_THRESHOLD:.2f}", flush=True)
    print(f"⏰ Controllo ogni {CHECK_INTERVAL_MINUTES} minuti", flush=True)
    print("💓 Log heartbeat ogni 1 minuto (test)", flush=True)
    print("=" * 60, flush=True)
    
    # Esegui il primo controllo immediatamente
    initial_results = monitor_and_notify()
    
    # Invia email di avvio con i prezzi attuali
    startup_timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    send_startup_email(initial_results, startup_timestamp)
    
    # Programma il controllo prezzi ogni X minuti
    schedule.every(CHECK_INTERVAL_MINUTES).minutes.do(monitor_and_notify)
    
    # Programma il log heartbeat ogni 1 minuto (per test)
    schedule.every(1).minutes.do(log_heartbeat)
    
    print("🔄 Monitoraggio attivo. Premi Ctrl+C per fermare.")
    
    # Loop infinito per mantenere il programma attivo
    try:
        while not shutdown_event.is_set():
            schedule.run_pending()
            time.sleep(30)  # Controlla ogni 30 secondi se ci sono job da eseguire
    except KeyboardInterrupt:
        print("\n⏹️ Monitoraggio fermato dall'utente")
    finally:
        global monitoring_active
        with health_lock:
            monitoring_active = False
        print("🛑 Monitoraggio terminato")

if __name__ == "__main__":
    try:
        # Avvia il server Flask in un thread separato
        flask_thread = threading.Thread(target=run_flask_app, daemon=True)
        flask_thread.start()

        # Avvia il monitoraggio continuo nel thread principale
        run_continuous_monitoring()
        
    except KeyboardInterrupt:
        print("\n⏹️ Shutdown richiesto dall'utente")
    except Exception as e:
        print(f"❌ Errore critico: {e}")
    finally:
        shutdown_event.set()
        print("🛑 Applicazione terminata") 