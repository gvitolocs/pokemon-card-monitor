#!/usr/bin/env python3
"""
Cerca blueprint ID validi di carte Pokemon comuni
"""

import requests

# Token di autenticazione
TOKEN = "***REMOVED***"

BASE_URL = "https://api.cardtrader.com/api/v2"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

def get_expansions():
    """Ottiene le espansioni Pokemon"""
    print("🎴 Cercando espansioni Pokemon...")
    
    try:
        response = requests.get(f"{BASE_URL}/expansions?game_id=5", headers=HEADERS)
        if response.status_code == 200:
            expansions = response.json()
            print(f"✅ Trovate {len(expansions)} espansioni Pokemon")
            
            # Mostra le prime 10 espansioni
            for i, expansion in enumerate(expansions[:10], 1):
                print(f"   {i}. {expansion['name']} (ID: {expansion['id']}, Code: {expansion['code']})")
            
            return expansions
        else:
            print(f"❌ Errore: {response.status_code}")
            return []
    except Exception as e:
        print(f"❌ Errore: {e}")
        return []

def get_blueprints(expansion_id):
    """Ottiene i blueprint di un'espansione"""
    print(f"\n🔍 Cercando blueprint per espansione {expansion_id}...")
    
    try:
        response = requests.get(f"{BASE_URL}/blueprints/export?expansion_id={expansion_id}", headers=HEADERS)
        if response.status_code == 200:
            blueprints = response.json()
            print(f"✅ Trovati {len(blueprints)} blueprint")
            
            # Mostra i primi 5 blueprint
            for i, blueprint in enumerate(blueprints[:5], 1):
                print(f"   {i}. {blueprint['name']} (ID: {blueprint['id']})")
            
            return blueprints
        else:
            print(f"❌ Errore: {response.status_code}")
            return []
    except Exception as e:
        print(f"❌ Errore: {e}")
        return []

def test_blueprint_with_marketplace(blueprint_id):
    """Testa se un blueprint ha inserzioni nel marketplace"""
    try:
        response = requests.get(f"{BASE_URL}/marketplace/products?blueprint_id={blueprint_id}", headers=HEADERS)
        if response.status_code == 200:
            data = response.json()
            if str(blueprint_id) in data and data[str(blueprint_id)]:
                products = data[str(blueprint_id)]
                cardtrader_zero_count = sum(1 for p in products if p.get("user", {}).get("can_sell_via_hub", False))
                return len(products), cardtrader_zero_count
            else:
                return 0, 0
        else:
            return 0, 0
    except:
        return 0, 0

def main():
    print("🚀 Cerca Blueprint ID Validi\n")
    
    # Ottieni espansioni
    expansions = get_expansions()
    if not expansions:
        return
    
    # Testa le prime 3 espansioni
    for expansion in expansions[:3]:
        print(f"\n{'='*50}")
        print(f"🎴 ESPANSIONE: {expansion['name']} (ID: {expansion['id']})")
        print(f"{'='*50}")
        
        blueprints = get_blueprints(expansion['id'])
        if not blueprints:
            continue
        
        # Testa i primi 3 blueprint
        for blueprint in blueprints[:3]:
            print(f"\n📋 Test blueprint: {blueprint['name']} (ID: {blueprint['id']})")
            total_products, ct_zero_products = test_blueprint_with_marketplace(blueprint['id'])
            
            if total_products > 0:
                print(f"   ✅ {total_products} inserzioni totali")
                print(f"   🚚 {ct_zero_products} inserzioni CardTrader Zero")
                
                if ct_zero_products > 0:
                    print(f"   🎯 BLUEPRINT ID VALIDO: {blueprint['id']}")
                    print(f"   📝 Nome: {blueprint['name']}")
                    print(f"   🎴 Set: {expansion['name']}")
                    return blueprint['id']
            else:
                print(f"   ❌ Nessuna inserzione")
    
    print(f"\n❌ Nessun blueprint ID valido trovato")

if __name__ == "__main__":
    valid_blueprint_id = main()
    if valid_blueprint_id:
        print(f"\n✅ Usa questo Blueprint ID per i test: {valid_blueprint_id}") 