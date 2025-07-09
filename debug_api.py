#!/usr/bin/env python3
"""
Debug script per vedere la risposta esatta dell'API CardTrader
"""
import requests
import json

# Il tuo token CardTrader
API_KEY = "***REMOVED***"

BASE_URL = "https://api.cardtrader.com/api/v2"
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def debug_response(endpoint):
    """Debug della risposta di un endpoint"""
    print(f"\n🔍 Debug endpoint: {endpoint}")
    print("=" * 50)
    
    try:
        response = requests.get(f"{BASE_URL}/{endpoint}", headers=HEADERS)
        response.raise_for_status()
        
        data = response.json()
        print(f"Status Code: {response.status_code}")
        print(f"Content-Type: {response.headers.get('content-type')}")
        print(f"Tipo di risposta: {type(data)}")
        print(f"Lunghezza: {len(data) if isinstance(data, (list, dict)) else 'N/A'}")
        print("\nRisposta completa:")
        print(json.dumps(data, indent=2, ensure_ascii=False))
        
    except Exception as e:
        print(f"❌ Errore: {e}")

if __name__ == "__main__":
    print("🚀 Debug API CardTrader\n")
    
    # Test 1: Info
    debug_response("info")
    
    # Test 2: Games
    debug_response("games")
    
    # Test 3: Expansions
    debug_response("expansions") 