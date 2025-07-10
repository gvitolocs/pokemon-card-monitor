#!/usr/bin/env python3
"""
Script di test per gli endpoint del Pokemon Card Monitor
"""

import requests
import json

# URL base del servizio su Render
BASE_URL = "https://pokemon-card-monitor.onrender.com"

def test_endpoint(endpoint, method="GET", data=None):
    """Testa un endpoint e mostra il risultato"""
    url = f"{BASE_URL}{endpoint}"
    
    print(f"\n🔍 Testando: {method} {url}")
    print("=" * 50)
    
    try:
        if method == "GET":
            response = requests.get(url, timeout=30)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=30)
        else:
            print(f"❌ Metodo {method} non supportato")
            return
        
        print(f"📊 Status Code: {response.status_code}")
        print(f"⏱️  Tempo risposta: {response.elapsed.total_seconds():.2f}s")
        
        if response.status_code == 200:
            print("✅ Successo!")
            try:
                json_response = response.json()
                print("📄 Risposta JSON:")
                print(json.dumps(json_response, indent=2, ensure_ascii=False))
            except:
                print("📄 Risposta testo:")
                print(response.text[:500])
        else:
            print("❌ Errore!")
            print(f"📄 Risposta: {response.text}")
            
    except requests.exceptions.Timeout:
        print("⏰ Timeout - Il servizio non risponde")
    except requests.exceptions.ConnectionError:
        print("🔌 Errore di connessione - Il servizio non è raggiungibile")
    except Exception as e:
        print(f"❌ Errore generico: {e}")

def main():
    """Test principale"""
    print("🚀 Test Pokemon Card Monitor Endpoints")
    print("=" * 60)
    
    # Test 1: Health check
    test_endpoint("/health")
    
    # Test 2: Root endpoint
    test_endpoint("/")
    
    # Test 3: Test email
    print("\n" + "=" * 60)
    print("📧 TEST INVIO EMAIL")
    print("=" * 60)
    test_endpoint("/api/v1/test-email", method="POST")
    
    # Test 4: Avvio monitoraggio
    print("\n" + "=" * 60)
    print("🔄 TEST AVVIO MONITORAGGIO")
    print("=" * 60)
    test_endpoint("/api/v1/start-monitoring", method="POST")
    
    # Test 5: Stato monitoraggio
    print("\n" + "=" * 60)
    print("📊 STATO MONITORAGGIO")
    print("=" * 60)
    test_endpoint("/api/v1/monitoring-status")
    
    # Test 6: Riavvio monitoraggio
    print("\n" + "=" * 60)
    print("🔄 TEST RIAVVIO MONITORAGGIO")
    print("=" * 60)
    test_endpoint("/api/v1/restart-monitoring", method="POST")
    
    print("\n" + "=" * 60)
    print("✅ Test completati!")
    print("=" * 60)

if __name__ == "__main__":
    main() 