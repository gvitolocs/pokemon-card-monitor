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
TOKEN = "***REMOVED***"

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
    print("⚠️ Configurazione email non trovata. Le email non verranno inviate.")
    EMAIL_CONFIGURED = False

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
        body = f"""
🎴 Blueprint ID: {blueprint_id}
💰 Prezzo più basso trovato: €{lowest_price:.2f}
🕐 Timestamp: {timestamp}

🔗 https://www.cardtrader.com/marketplace/products/{blueprint_id}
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
    
    for blueprint_id in blueprint_ids:
        print(f"\n--- Blueprint ID: {blueprint_id} ---")
        offers = get_cardtrader_zero_prices(blueprint_id, price_threshold)
        
        if offers:
            lowest_price = offers[0]["price"]
            print(f"🚨 Prezzo più basso: €{lowest_price:.2f}")
            send_notification_email(blueprint_id, lowest_price, datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        else:
            print("✅ Nessuna offerta sotto soglia trovata")
    
    print("=" * 50)

def run_continuous_monitoring():
    """Avvia il monitoraggio continuo ogni 30 minuti."""
    print("🚀 Avvio monitoraggio continuo CardTrader Zero")
    print("📧 Email ogni 30 minuti con il prezzo più basso")
    print("⏰ Primo controllo tra 30 minuti...")
    
    # Esegui il primo controllo immediatamente
    monitor_and_notify()
    
    # Programma il controllo ogni 30 minuti
    schedule.every(30).minutes.do(monitor_and_notify)
    
    # Loop infinito per mantenere il programma attivo
    while True:
        schedule.run_pending()
        time.sleep(60)  # Controlla ogni minuto se ci sono job da eseguire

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
    else:
        # Test singolo (comportamento originale)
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
        print(f"\n💡 Per avviare il monitoraggio continuo ogni 30 minuti:")
        print(f"   python test_cardtrader_zero_monitor.py --continuous")

if __name__ == "__main__":
    main() 