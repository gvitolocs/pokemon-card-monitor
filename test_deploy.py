#!/usr/bin/env python3
"""
Script di test per verificare il sistema dopo il deploy
"""

import requests
import json
import time
from datetime import datetime

# Configurazione
BASE_URL = "https://tuo-app.onrender.com"  # Sostituisci con il tuo URL Render

def test_health_endpoint():
    """Test endpoint di salute"""
    print("🔍 Testando endpoint /health...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=10)
        if response.status_code == 200:
            print("✅ Health check OK")
            return True
        else:
            print(f"❌ Health check fallito: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Errore health check: {e}")
        return False

def test_add_card(cardtrader_id, name, set_name):
    """Test aggiunta carta"""
    print(f"🔍 Aggiungendo carta {name} (ID: {cardtrader_id})...")
    
    data = {
        "cardtrader_id": str(cardtrader_id),
        "name": name,
        "set_name": set_name,
        "price_threshold": 1.0
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/cards",
            json=data,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        if response.status_code == 200:
            print(f"✅ Carta {name} aggiunta con successo")
            return True
        else:
            print(f"❌ Errore aggiunta carta: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Errore aggiunta carta: {e}")
        return False

def test_get_monitored_cards():
    """Test recupero carte monitorate"""
    print("🔍 Recuperando carte monitorate...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/cards/monitored", timeout=10)
        if response.status_code == 200:
            cards = response.json()
            print(f"✅ Trovate {len(cards)} carte monitorate")
            for card in cards:
                print(f"   - {card['name']} (ID: {card['cardtrader_id']}) - Soglia: €{card['price_threshold']}")
            return True
        else:
            print(f"❌ Errore recupero carte: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Errore recupero carte: {e}")
        return False

def test_price_check():
    """Test controllo prezzi"""
    print("🔍 Testando controllo prezzi...")
    try:
        response = requests.post(f"{BASE_URL}/api/v1/monitor/check-prices", timeout=30)
        if response.status_code == 200:
            result = response.json()
            print("✅ Controllo prezzi completato")
            print(f"   - Carte controllate: {result.get('cards_checked', 0)}")
            print(f"   - Offerte trovate: {result.get('offers_found', 0)}")
            print(f"   - Notifiche inviate: {result.get('notifications_sent', 0)}")
            return True
        else:
            print(f"❌ Errore controllo prezzi: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Errore controllo prezzi: {e}")
        return False

def test_notifications():
    """Test invio notifiche email"""
    print("🔍 Testando invio notifiche email...")
    try:
        response = requests.post(f"{BASE_URL}/api/v1/notifications/test", timeout=10)
        if response.status_code == 200:
            result = response.json()
            print("✅ Test notifiche email completato")
            print(f"   - Email: {result.get('email', 'N/A')}")
            print(f"   - Note: {result.get('note', 'N/A')}")
            return True
        else:
            print(f"❌ Errore test notifiche: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Errore test notifiche: {e}")
        return False

def main():
    """Test completo del sistema"""
    print("🚀 Test completo del sistema Pokemon Card Monitor")
    print("=" * 50)
    print(f"⏰ Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🌐 URL Base: {BASE_URL}")
    print()
    
    tests = [
        ("Health Check", test_health_endpoint),
        ("Aggiunta Carta 275762", lambda: test_add_card("275762", "Prime Catcher", "Prismatic Evolutions")),
        ("Aggiunta Carta 316749", lambda: test_add_card("316749", "Prime Catcher", "Prismatic Evolutions")),
        ("Recupero Carte Monitorate", test_get_monitored_cards),
        ("Controllo Prezzi", test_price_check),
        ("Test Notifiche Email", test_notifications)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        print("-" * 30)
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Errore inaspettato: {e}")
            results.append((test_name, False))
        
        time.sleep(1)  # Pausa tra i test
    
    # Riepilogo
    print("\n" + "=" * 50)
    print("📊 RIEPILOGO TEST")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Risultato: {passed}/{total} test superati")
    
    if passed == total:
        print("🎉 Tutti i test sono passati! Il sistema è pronto.")
    else:
        print("⚠️  Alcuni test sono falliti. Controlla la configurazione.")
    
    print("\n💡 Prossimi passi:")
    print("1. Verifica che UptimeRobot sia configurato")
    print("2. Controlla i log su Render Dashboard")
    print("3. Il sistema controllerà i prezzi ogni ora automaticamente")

if __name__ == "__main__":
    main() 