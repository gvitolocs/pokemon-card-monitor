#!/usr/bin/env python3
"""
Script di test per l'API CardTrader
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

def test_connection():
    """Testa la connessione all'API"""
    print("🔗 Test connessione CardTrader...")
    
    try:
        response = requests.get(f"{BASE_URL}/info", headers=HEADERS)
        response.raise_for_status()
        
        data = response.json()
        print(f"✅ Connessione OK!")
        print(f"📱 App: {data.get('name', 'Unknown')}")
        print(f"🆔 App ID: {data.get('id', 'Unknown')}")
        return True
        
    except Exception as e:
        print(f"❌ Errore connessione: {e}")
        return False

def test_games():
    """Testa il recupero dei giochi"""
    print("\n🎮 Test recupero giochi...")
    
    try:
        response = requests.get(f"{BASE_URL}/games", headers=HEADERS)
        response.raise_for_status()
        
        games = response.json()
        print(f"✅ Trovati {len(games)} giochi:")
        
        # Gestisci sia lista che dizionario
        if isinstance(games, list):
            for game in games:
                if game.get('name') == 'Pokemon':
                    print(f"🎴 Pokemon (ID: {game.get('id')}) - {game.get('display_name')}")
                    return game.get('id')
        else:
            print(f"🎴 {games.get('name', 'Unknown')} (ID: {games.get('id')})")
            return games.get('id')
        
        return None
        
    except Exception as e:
        print(f"❌ Errore recupero giochi: {e}")
        return None

def test_expansions(game_id=5):
    """Testa il recupero delle espansioni Pokemon"""
    print(f"\n📦 Test recupero espansioni Pokemon (Game ID: {game_id})...")
    
    try:
        response = requests.get(f"{BASE_URL}/expansions", headers=HEADERS)
        response.raise_for_status()
        
        expansions = response.json()
        pokemon_expansions = [exp for exp in expansions if exp.get('game_id') == game_id]
        
        print(f"✅ Trovate {len(pokemon_expansions)} espansioni Pokemon:")
        
        for exp in pokemon_expansions[:5]:  # Mostra solo le prime 5
            print(f"  📋 {exp.get('name')} (ID: {exp.get('id')}, Code: {exp.get('code')})")
        
        return pokemon_expansions[0].get('id') if pokemon_expansions else None
        
    except Exception as e:
        print(f"❌ Errore recupero espansioni: {e}")
        return None

def test_blueprints(expansion_id):
    """Testa il recupero dei blueprints (carte)"""
    print(f"\n🃏 Test recupero carte per espansione {expansion_id}...")
    
    try:
        response = requests.get(f"{BASE_URL}/blueprints/export", 
                              headers=HEADERS, 
                              params={"expansion_id": expansion_id})
        response.raise_for_status()
        
        blueprints = response.json()
        print(f"✅ Trovate {len(blueprints)} carte:")
        
        for card in blueprints[:3]:  # Mostra solo le prime 3
            print(f"  🎴 {card.get('name')} (ID: {card.get('id')})")
        
        return blueprints[0].get('id') if blueprints else None
        
    except Exception as e:
        print(f"❌ Errore recupero carte: {e}")
        return None

def main():
    print("🚀 Test API CardTrader\n")
    
    # Test 1: Connessione
    if not test_connection():
        return
    
    # Test 2: Giochi
    game_id = test_games()
    if not game_id:
        return
    
    # Test 3: Espansioni
    expansion_id = test_expansions(game_id)
    if not expansion_id:
        return
    
    # Test 4: Blueprints
    blueprint_id = test_blueprints(expansion_id)
    if not blueprint_id:
        return
    
    print(f"\n🎉 Tutti i test completati con successo!")
    print(f"📊 Dati di test:")
    print(f"   - Game ID: {game_id}")
    print(f"   - Expansion ID: {expansion_id}")
    print(f"   - Blueprint ID: {blueprint_id}")

if __name__ == "__main__":
    main() 