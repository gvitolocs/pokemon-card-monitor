#!/usr/bin/env python3
"""
Test rapido per verificare la validità del token CardTrader
"""

import requests

# Token di autenticazione
TOKEN = "***REMOVED***"

BASE_URL = "https://api.cardtrader.com/api/v2"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

def test_token():
    """Testa la validità del token"""
    print("🔑 Test validità token CardTrader...")
    
    try:
        # Test endpoint info
        response = requests.get(f"{BASE_URL}/info", headers=HEADERS)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Token valido!")
            print(f"📱 App: {data.get('name', 'Unknown')}")
            print(f"🆔 App ID: {data.get('id', 'Unknown')}")
            return True
        else:
            print(f"❌ Token non valido: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Errore: {e}")
        return False

def test_marketplace():
    """Test endpoint marketplace"""
    print("\n🛒 Test endpoint marketplace...")
    
    try:
        # Test con un blueprint ID comune
        response = requests.get(f"{BASE_URL}/marketplace/products?blueprint_id=1", headers=HEADERS)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Endpoint marketplace funzionante")
            return True
        else:
            print(f"❌ Errore marketplace: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Errore: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Test Token CardTrader\n")
    
    token_ok = test_token()
    if token_ok:
        test_marketplace()
    
    print("\n✅ Test completato!") 