#!/usr/bin/env python3
"""
Verifica se i blueprint ID sono ancora validi
"""

import requests

# Token di autenticazione
TOKEN = "***REMOVED***"

# Configurazione
BASE_URL = "https://api.cardtrader.com/api/v2"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

def verify_blueprint_id(blueprint_id):
    """Verifica se un blueprint ID è ancora valido"""
    print(f"🔍 Verificando blueprint ID: {blueprint_id}")
    
    try:
        # Prova endpoint marketplace
        url = f"{BASE_URL}/marketplace/products"
        params = {"blueprint_id": blueprint_id}
        
        response = requests.get(url, headers=HEADERS, params=params)
        print(f"   📊 Marketplace API: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, dict) and str(blueprint_id) in data:
                products = data[str(blueprint_id)]
                print(f"   ✅ Trovati {len(products)} prodotti")
                return True
            else:
                print(f"   ❌ Nessun prodotto trovato")
                return False
        else:
            print(f"   ❌ Errore {response.status_code}: {response.text}")
            
            # Prova endpoint catalog
            url = f"{BASE_URL}/catalog/blueprints/{blueprint_id}"
            response = requests.get(url, headers=HEADERS)
            print(f"   📚 Catalog API: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                name = data.get("name", "N/A")
                expansion = data.get("expansion", {}).get("name", "N/A")
                print(f"   ✅ Carta trovata: {name} - {expansion}")
                return True
            else:
                print(f"   ❌ Carta non trovata nel catalog")
                return False
            
    except Exception as e:
        print(f"   ❌ Errore: {e}")
        return False

def search_prime_catcher():
    """Cerca Prime Catcher per nome"""
    print(f"\n🔍 Cercando Prime Catcher per nome...")
    
    try:
        url = f"{BASE_URL}/catalog/blueprints"
        params = {
            "q": "Prime Catcher",
            "limit": 10
        }
        
        response = requests.get(url, headers=HEADERS, params=params)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Trovati {len(data)} risultati")
            
            for i, card in enumerate(data, 1):
                name = card.get("name", "N/A")
                blueprint_id = card.get("id")
                expansion = card.get("expansion", {}).get("name", "N/A")
                number = card.get("number", "N/A")
                total = card.get("total", "N/A")
                
                print(f"   {i}. {name} ({number}/{total}) - {expansion}")
                print(f"      🆔 Blueprint ID: {blueprint_id}")
                
                # Se è Prime Catcher di Prismatic Evolutions
                if ("prime catcher" in name.lower() and 
                    "prismatic evolutions" in expansion.lower()):
                    print(f"      🎯 TROVATA PRIME CATCHER!")
                    return blueprint_id
            
            print(f"   ❌ Prime Catcher non trovata")
            return None
        else:
            print(f"❌ Errore {response.status_code}: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Errore: {e}")
        return None

def main():
    """Test principale"""
    print("🚀 Verifica Blueprint ID")
    print("=" * 50)
    
    blueprint_ids = ["275762", "316749"]
    
    for blueprint_id in blueprint_ids:
        print(f"\n--- Blueprint ID: {blueprint_id} ---")
        is_valid = verify_blueprint_id(blueprint_id)
        print(f"   📋 Risultato: {'✅ VALIDO' if is_valid else '❌ NON VALIDO'}")
    
    # Cerca Prime Catcher
    prime_catcher_id = search_prime_catcher()
    
    if prime_catcher_id:
        print(f"\n🎯 NUOVO BLUEPRINT ID PER PRIME CATCHER: {prime_catcher_id}")
        print(f"   🔗 URL: https://www.cardtrader.com/cards/{prime_catcher_id}")
    
    print("\n✅ Verifica completata!")

if __name__ == "__main__":
    main() 