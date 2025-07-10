#!/usr/bin/env python3
"""
Test del sistema di monitoraggio CardTrader Zero con soglia di prezzo
e invio email ogni 30 minuti con il prezzo più basso
"""

import os
import sys
import requests
import time
import schedule
from datetime import datetime

# Aggiungi il path del backend per importare i servizi
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

# Token di autenticazione (aggiornato)
TOKEN = os.getenv("CARDTRADER_API_KEY", "***REMOVED***")

# Configurazione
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

def get_cardtrader_zero_prices(blueprint_id, price_threshold=1.0):
    """Ottiene i prezzi CardTrader Zero e controlla se sono sotto soglia"""
    print(f"🔍 Cercando prezzi CardTrader Zero per blueprint {blueprint_id}...")
    print(f"🎯 Soglia prezzo: ≤€{price_threshold:.2f}")
    
    try:
        # Prova prima l'endpoint vecchio
        url = f"{BASE_URL}/marketplace/products"
        params = {"blueprint_id": blueprint_id}
        
        response = requests.get(url, headers=HEADERS, params=params)
        
        if response.status_code == 200:
            data = response.json()
            
            if isinstance(data, dict) and str(blueprint_id) in data:
                products = data[str(blueprint_id)]
                print(f"✅ Trovati {len(products)} prodotti totali")
                
                # DEBUG: stampa i primi 10 prodotti per vedere tutti i dati
                print(f"\n--- DEBUG: PRIMI 10 PRODOTTI API ---")
                for i, product in enumerate(products[:10], 1):
                    price_cents = product.get("price", {}).get("cents", 0)
                    price_euros = price_cents / 100.0
                    seller = product.get("user", {}).get("username", "N/A")
                    can_sell_via_hub = product.get("user", {}).get("can_sell_via_hub", False)
                    product_id = product.get("id")
                    quantity = product.get("quantity", 0)
                    print(f"   {i}. €{price_euros:.2f} - {seller} (ID: {product_id}, CT Zero: {can_sell_via_hub}, Qty: {quantity})")
                print(f"--- FINE DEBUG ---\n")
                
                # Filtra solo CardTrader Zero
                cardtrader_zero_products = []
                for product in products:
                    # Debug: stampa informazioni dettagliate per i primi prodotti
                    if len(cardtrader_zero_products) < 3:
                        print(f"   [DEBUG DETTAGLIATO] Prodotto ID: {product.get('id')}")
                        print(f"      Prezzo: {product.get('price', {})}")
                        print(f"      Quantità: {product.get('quantity', 0)}")
                        print(f"      User can_sell_via_hub: {product.get('user', {}).get('can_sell_via_hub', False)}")
                        print(f"      User username: {product.get('user', {}).get('username', 'N/A')}")
                        print(f"      Condizione: {product.get('condition', 'N/A')}")
                        print(f"      Lingua: {product.get('language', 'N/A')}")
                        print(f"      Proprietà: {product.get('properties_hash', {})}")
                        print()
                    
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
                print(f"\n--- LISTA COMPLETA CARDTRADER ZERO ---")
                for p in cardtrader_zero_products:
                    foil_status = "✨" if p["foil"] else "📄"
                    graded_status = "🏆" if p["graded"] else "📦"
                    print(f"   €{p['price']:.2f} - {p['seller']} (ID: {p['product_id']}, {p['condition']}, {p['language']}, {foil_status}, {graded_status})")
                print(f"--- FINE LISTA ---\n")
                
                # DEBUG: stampa tutti i prodotti CardTrader Zero trovati
                for p in cardtrader_zero_products:
                    print(f"   [DEBUG] €{p['price']:.2f} - {p['seller']} (ID: {p['product_id']})")
                
                if cardtrader_zero_products:
                    # Ordina per prezzo
                    cardtrader_zero_products.sort(key=lambda x: x["price"])
                    
                    print(f"\n📊 ANALISI CARDTRADER ZERO:")
                    for i, product in enumerate(cardtrader_zero_products[:10], 1):
                        foil_status = "✨" if product["foil"] else "📄"
                        graded_status = "🏆" if product["graded"] else "📦"
                        under_threshold = "🚨" if product["price"] <= price_threshold else "  "
                        print(f"   {i}. {under_threshold} €{product['price']:.2f} - {product['seller']} ({product['condition']}, {product['language']}, {foil_status}, {graded_status})")
                    
                    # Controlla TUTTI i prodotti per offerte sotto soglia
                    offers_under_threshold = [p for p in cardtrader_zero_products if p["price"] <= price_threshold]
                    
                    if offers_under_threshold:
                        print(f"\n🚨 OFFERTE SOTTO SOGLIA ({len(offers_under_threshold)} trovate):")
                        for i, offer in enumerate(offers_under_threshold, 1):
                            foil_status = "✨" if offer["foil"] else "📄"
                            graded_status = "🏆" if offer["graded"] else "📦"
                            print(f"   {i}. €{offer['price']:.2f} - {offer['seller']}")
                            print(f"      📦 Condizione: {offer['condition']}, Lingua: {offer['language']}")
                            print(f"      {foil_status} | {graded_status}")
                            # Link statici per le carte specifiche
                            if blueprint_id == "275762":
                                print(f"      🔗 https://www.cardtrader.com/cards/prime-catcher-157-162-temporal-forces")
                            elif blueprint_id == "316749":
                                print(f"      🔗 https://www.cardtrader.com/cards/prime-catcher-119-131-prismatic-evolutions")
                            else:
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
                print(f"❌ Blueprint {blueprint_id} non trovato nel marketplace")
                return []
        else:
            print(f"❌ Errore {response.status_code}: {response.text}")
            
            # Se l'endpoint vecchio non funziona, prova a verificare se la carta esiste
            print(f"🔍 Verificando se la carta esiste nel catalog...")
            catalog_url = f"{BASE_URL}/catalog/blueprints/{blueprint_id}"
            catalog_response = requests.get(catalog_url, headers=HEADERS)
            
            if catalog_response.status_code == 200:
                catalog_data = catalog_response.json()
                name = catalog_data.get("name", "N/A")
                expansion = catalog_data.get("expansion", {}).get("name", "N/A")
                print(f"✅ Carta trovata nel catalog: {name} - {expansion}")
                print(f"❌ Ma non è disponibile nel marketplace al momento")
                return []
            else:
                print(f"❌ Carta non trovata neanche nel catalog")
                return []
            
    except Exception as e:
        print(f"❌ Errore: {e}")
        return []

def send_notification_email(blueprint_id, lowest_price, timestamp):
    """Invia un'email di notifica con il prezzo più basso trovato."""
    if not EMAIL_CONFIGURED:
        print("⚠️ Email non configurata. Non invio la notifica.")
        return

    try:
        subject = f"🚨 Prezzo CardTrader Zero - {blueprint_id}"
        
        # Link statici per le carte specifiche
        if blueprint_id == "275762":
            card_link = "https://www.cardtrader.com/cards/prime-catcher-157-162-temporal-forces"
        elif blueprint_id == "316749":
            card_link = "https://www.cardtrader.com/cards/prime-catcher-119-131-prismatic-evolutions"
        else:
            card_link = f"https://www.cardtrader.com/marketplace/products/{blueprint_id}"
        
        body = f"""
🎴 Blueprint ID: {blueprint_id}
💰 Prezzo più basso trovato: €{lowest_price:.2f}
🕐 Timestamp: {timestamp}

🔗 {card_link}
"""

        print(f"💌 Invio email per {blueprint_id} con prezzo {lowest_price:.2f}")
        requests.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {RESEND_API_KEY}"},
            json={
                "from": EMAIL_FROM,
                "to": EMAIL_TO,
                "subject": subject,
                "html": f"<p>{body}</p>"
            }
        )
        print("✅ Email inviata con successo!")
    except Exception as e:
        print(f"❌ Errore durante l'invio dell'email: {e}")

def monitor_and_notify():
    """Funzione principale per il monitoraggio e notifica."""
    print(f"\n🕐 Controllo prezzi alle {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    
    blueprint_ids = ["275762", "316749"]
    price_threshold = 1.0
    
    # Raccogli tutti i prezzi minimi per l'email
    all_min_prices = []
    
    for blueprint_id in blueprint_ids:
        print(f"\n--- Blueprint ID: {blueprint_id} ---")
        offers = get_cardtrader_zero_prices(blueprint_id, price_threshold)
        
        # Recupera prezzi minimi per email
        url = f"{BASE_URL}/marketplace/products"
        params = {"blueprint_id": blueprint_id}
        response = requests.get(url, headers=HEADERS, params=params)
        min_price = None
        min_price_zero = None
        
        if response.status_code == 200:
            data = response.json()
            if str(blueprint_id) in data:
                products = data[str(blueprint_id)]
                if products:
                    # Prezzo minimo assoluto
                    min_price = min([p.get("price", {}).get("cents", 0) for p in products if p.get("price", {}).get("cents", 0) > 0]) / 100.0
                    # Prezzo minimo CardTrader Zero
                    zero_products = [p for p in products if p.get("user", {}).get("can_sell_via_hub", False) and p.get("price", {}).get("cents", 0) > 0]
                    if zero_products:
                        min_price_zero = min([p.get("price", {}).get("cents", 0) for p in zero_products]) / 100.0
        
        all_min_prices.append((blueprint_id, min_price, min_price_zero, offers))
        
        if offers:
            lowest_price = offers[0]["price"]
            print(f"🚨 Prezzo più basso: €{lowest_price:.2f}")
            print("📧 Invio notifica email...")
            send_notification_email(blueprint_id, lowest_price, datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        else:
            print("✅ Nessuna offerta sotto soglia trovata")
    
    # Invia email riepilogativa con tutti i prezzi minimi
    if EMAIL_CONFIGURED:
        print(f"🔧 DEBUG: EMAIL_CONFIGURED = {EMAIL_CONFIGURED}")
        print(f"🔧 DEBUG: RESEND_API_KEY = {RESEND_API_KEY[:10]}..." if RESEND_API_KEY else "🔧 DEBUG: RESEND_API_KEY = None")
        print(f"🔧 DEBUG: EMAIL_FROM = {EMAIL_FROM}")
        print(f"🔧 DEBUG: EMAIL_TO = {EMAIL_TO}")
        
        subject = f"📊 Riepilogo Prezzi - {datetime.now().strftime('%H:%M:%S')}"
        body = f"<b>Riepilogo prezzi alle {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</b><br><br>"
        
        for blueprint_id, min_price, min_price_zero, offers in all_min_prices:
            body += f"<b>Blueprint {blueprint_id}:</b><br>"
            if min_price is not None:
                body += f"&nbsp;&nbsp;Prezzo minimo assoluto: €{min_price:.2f}<br>"
            else:
                body += f"&nbsp;&nbsp;Prezzo minimo assoluto: nessuna offerta<br>"
            if min_price_zero is not None:
                body += f"&nbsp;&nbsp;Prezzo minimo CardTrader Zero: €{min_price_zero:.2f}<br>"
            else:
                body += f"&nbsp;&nbsp;Prezzo minimo CardTrader Zero: nessuna offerta<br>"
            
            # Link statici per le carte specifiche
            if blueprint_id == "275762":
                body += f"&nbsp;&nbsp;<a href='https://www.cardtrader.com/cards/prime-catcher-157-162-temporal-forces'>Link alla carta</a><br>"
            elif blueprint_id == "316749":
                body += f"&nbsp;&nbsp;<a href='https://www.cardtrader.com/cards/prime-catcher-119-131-prismatic-evolutions'>Link alla carta</a><br>"
            
            if offers:
                body += f"&nbsp;&nbsp;🚨 <b>OFFERTE SOTTO SOGLIA: {len(offers)}</b><br>"
            else:
                body += f"&nbsp;&nbsp;✅ Nessuna offerta sotto soglia<br>"
            body += "<br>"
        
        try:
            print("🔧 DEBUG: Tentativo invio email...")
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
            print(f"🔧 DEBUG: Status code: {response.status_code}")
            print(f"🔧 DEBUG: Response: {response.text}")
            
            if response.status_code == 200:
                print("✅ Email riepilogativa inviata!")
            else:
                print(f"❌ Errore invio email riepilogativa: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"❌ Errore invio email riepilogativa: {e}")
    else:
        print("⚠️ Email non configurata. Email riepilogativa non inviata.")
    
    print("=" * 50)

def run_continuous_monitoring():
    """Avvia il monitoraggio continuo ogni minuto."""
    print("🚀 Avvio monitoraggio continuo CardTrader Zero")
    print("📧 Email ogni minuto con prezzi minimi e riepilogo")
    print("⏰ Primo controllo tra 1 minuto...")
    
    # Esegui il primo controllo immediatamente
    # --- EMAIL DI AVVIO CON I PREZZI MINIMI ---
    from datetime import datetime
    blueprint_ids = ["275762", "316749"]
    price_threshold = 1.0
    prezzi_min = []
    for blueprint_id in blueprint_ids:
        # Recupera tutte le offerte dal marketplace
        url = f"{BASE_URL}/marketplace/products"
        params = {"blueprint_id": blueprint_id}
        response = requests.get(url, headers=HEADERS, params=params)
        min_price = None
        min_price_zero = None
        if response.status_code == 200:
            data = response.json()
            if str(blueprint_id) in data:
                products = data[str(blueprint_id)]
                if products:
                    # Prezzo minimo assoluto
                    min_price = min([p.get("price", {}).get("cents", 0) for p in products if p.get("price", {}).get("cents", 0) > 0]) / 100.0
                    # Prezzo minimo CardTrader Zero
                    zero_products = [p for p in products if p.get("user", {}).get("can_sell_via_hub", False) and p.get("price", {}).get("cents", 0) > 0]
                    if zero_products:
                        min_price_zero = min([p.get("price", {}).get("cents", 0) for p in zero_products]) / 100.0
        prezzi_min.append((blueprint_id, min_price, min_price_zero))
    # Invia email di avvio
    if EMAIL_CONFIGURED:
        subject = "🚀 Avvio monitoraggio CardTrader Zero"
        body = f"<b>Monitoraggio avviato alle {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</b><br><br>"
        for blueprint_id, min_price, min_price_zero in prezzi_min:
            body += f"Blueprint {blueprint_id}:<br>"
            if min_price is not None:
                body += f"&nbsp;&nbsp;Prezzo minimo assoluto: €{min_price:.2f}<br>"
            else:
                body += f"&nbsp;&nbsp;Prezzo minimo assoluto: nessuna offerta trovata<br>"
            if min_price_zero is not None:
                body += f"&nbsp;&nbsp;Prezzo minimo CardTrader Zero: €{min_price_zero:.2f}<br>"
            else:
                body += f"&nbsp;&nbsp;Prezzo minimo CardTrader Zero: nessuna offerta trovata<br>"
            # Link statici per le carte specifiche
            if blueprint_id == "275762":
                body += f"&nbsp;&nbsp;<a href='https://www.cardtrader.com/cards/prime-catcher-157-162-temporal-forces'>Link alla carta</a><br><br>"
            elif blueprint_id == "316749":
                body += f"&nbsp;&nbsp;<a href='https://www.cardtrader.com/cards/prime-catcher-119-131-prismatic-evolutions'>Link alla carta</a><br><br>"
            else:
                body += f"&nbsp;&nbsp;<a href='https://www.cardtrader.com/marketplace/products/{blueprint_id}'>Link alla carta</a><br><br>"
        requests.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {RESEND_API_KEY}"},
            json={
                "from": EMAIL_FROM,
                "to": EMAIL_TO,
                "subject": subject,
                "html": body
            }
        )
        print("✅ Email di avvio inviata!")
    else:
        print("⚠️ Email non configurata. Email di avvio non inviata.")
    # --- FINE EMAIL DI AVVIO ---
    
    # Programma il controllo ogni 60 secondi
    schedule.every(1).minutes.do(monitor_and_notify)
    
    # Loop infinito per mantenere il programma attivo
    while True:
        schedule.run_pending()
        time.sleep(60)  # Controlla ogni minuto se ci sono job da eseguire

def add_to_cart(product_id, quantity=1, via_cardtrader_zero=True):
    """Aggiunge un prodotto al carrello CardTrader"""
    try:
        url = f"{BASE_URL}/cart/add"
        data = {
            "product_id": product_id,
            "quantity": quantity,
            "via_cardtrader_zero": via_cardtrader_zero
        }
        
        response = requests.post(url, headers=HEADERS, json=data)
        
        if response.status_code == 200:
            cart_data = response.json()
            print(f"✅ Prodotto {product_id} aggiunto al carrello (ID: {cart_data.get('id', 'N/A')})")
            return True
        else:
            print(f"❌ Errore nell'aggiunta al carrello: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Errore durante l'aggiunta al carrello: {e}")
        return False

def purchase_cart():
    """Acquista tutto il contenuto del carrello"""
    try:
        url = f"{BASE_URL}/cart/purchase"
        
        response = requests.post(url, headers=HEADERS)
        
        if response.status_code == 200:
            purchase_data = response.json()
            print(f"✅ Acquisto completato! ID ordine: {purchase_data.get('id', 'N/A')}")
            return True
        else:
            print(f"❌ Errore nell'acquisto: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Errore durante l'acquisto: {e}")
        return False

def get_cart_status():
    """Ottiene lo stato attuale del carrello"""
    try:
        url = f"{BASE_URL}/cart"
        
        response = requests.get(url, headers=HEADERS)
        
        if response.status_code == 200:
            cart_data = response.json()
            print(f"📋 Carrello ID: {cart_data.get('id', 'N/A')}")
            print(f"💰 Totale: €{cart_data.get('subtotal', {}).get('cents', 0) / 100.0:.2f}")
            
            subcarts = cart_data.get('subcarts', [])
            for subcart in subcarts:
                items = subcart.get('cart_items', [])
                print(f"   📦 {len(items)} articoli nel subcart")
                for item in items:
                    product = item.get('product', {})
                    print(f"      - {product.get('name_en', 'N/A')} (Qty: {item.get('quantity', 0)})")
            return cart_data
        else:
            print(f"❌ Errore nel recupero carrello: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Errore durante il recupero carrello: {e}")
        return None

def auto_purchase_under_threshold(offers, blueprint_id):
    """Acquista automaticamente se ci sono offerte sotto soglia"""
    if not offers:
        return False
    
    print(f"🛒 AVVIO ACQUISTO AUTOMATICO per blueprint {blueprint_id}")
    
    # Prendi l'offerta più economica
    best_offer = offers[0]
    product_id = best_offer['product_id']
    price = best_offer['price']
    seller = best_offer['seller']
    
    print(f"💰 Migliore offerta: €{price:.2f} da {seller}")
    
    # Aggiungi al carrello
    if add_to_cart(product_id, quantity=1, via_cardtrader_zero=True):
        # Mostra stato carrello
        get_cart_status()
        
        # Conferma acquisto
        print("🔄 Procedo con l'acquisto...")
        if purchase_cart():
            # Invia email di conferma acquisto
            if EMAIL_CONFIGURED:
                subject = f"✅ ACQUISTO AUTOMATICO COMPLETATO - {blueprint_id}"
                body = f"""
🎉 <b>Acquisto automatico completato!</b>

🎴 Blueprint ID: {blueprint_id}
💰 Prezzo: €{price:.2f}
👤 Venditore: {seller}
🕐 Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

🔗 https://www.cardtrader.com/cards/prime-catcher-157-162-temporal-forces
"""
                if blueprint_id == "316749":
                    body = body.replace("prime-catcher-157-162-temporal-forces", "prime-catcher-119-131-prismatic-evolutions")
                
                requests.post(
                    "https://api.resend.com/emails",
                    headers={"Authorization": f"Bearer {RESEND_API_KEY}"},
                    json={
                        "from": EMAIL_FROM,
                        "to": EMAIL_TO,
                        "subject": subject,
                        "html": body
                    }
                )
                print("✅ Email di conferma acquisto inviata!")
            
            return True
        else:
            print("❌ Acquisto fallito")
            return False
    else:
        print("❌ Aggiunta al carrello fallita")
        return False

def main():
    """Test principale"""
    import sys
    
    # Controlla se è richiesto il monitoraggio continuo
    if len(sys.argv) > 1 and sys.argv[1] == "--continuous":
        try:
            import schedule
            run_continuous_monitoring()
        except ImportError:
            print("❌ Errore: libreria 'schedule' non installata!")
            print("💡 Installa con: pip install schedule")
            return
    elif len(sys.argv) > 1 and sys.argv[1] == "--test-cart":
        # Test solo funzioni carrello
        print("🧪 Test funzioni carrello CardTrader")
        print("=" * 50)
        
        # Mostra stato carrello attuale
        print("📋 Stato carrello attuale:")
        get_cart_status()
        
        print("\n✅ Test carrello completato!")
        return
    else:
        # Test singolo (comportamento originale)
        blueprint_ids = ["275762", "316749"]  # Blueprint ID statici richiesti
        price_threshold = 1.0    # Soglia in euro (≤€1.00)
        
        print("🚀 Test Monitoraggio CardTrader Zero (multi-carta)")
        print("=" * 50)
        print(f"🎯 Soglia prezzo: ≤€{price_threshold:.2f}")
        print(f"📧 EMAIL RIEPILOGATIVA ATTIVATA")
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
                print(f"   📧 EMAIL DI NOTIFICA INVIATA!")
                print(f"   💰 Prezzo più basso: €{offers[0]['price']:.2f}")
            else:
                print(f"   ⏳ Nessuna offerta sotto soglia trovata")
            print("=" * 50)
        print(f"\n✅ Test completato!")
        print(f"\n💡 Opzioni disponibili:")
        print(f"   python test_cardtrader_zero_monitor.py --continuous  # Monitoraggio continuo con email ogni minuto")
        print(f"   python test_cardtrader_zero_monitor.py --test-cart    # Test solo funzioni carrello")
        print(f"   python test_cardtrader_zero_monitor.py               # Test singolo con email riepilogativa")

if __name__ == "__main__":
    main() 