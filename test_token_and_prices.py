#!/usr/bin/env python3
"""
Test semplice per verificare il token CardTrader e ottenere prezzi reali
"""

import requests

TOKEN = "***REMOVED***"
BASE_URL = "https://api.cardtrader.com/api/v2"
headers = {"Authorization": f"Bearer {TOKEN}"}

print("🔍 Cercando giochi disponibili...")
response = requests.get(f"{BASE_URL}/games", headers=headers)
print(f"Status: {response.status_code}")

if response.status_code == 200:
    data = response.json()
    games = data.get('array', [])
    print(f"Trovati {len(games)} giochi")
    
    pokemon_game = None
    for game in games:
        print(f"   {game.get('id', 'N/A')}: {game.get('name', 'N/A')} ({game.get('display_name', 'N/A')})")
        if game.get('name', '').lower() == 'pokémon':
            pokemon_game = game
    
    if pokemon_game:
        print(f"\n✅ Trovato gioco Pokémon: ID {pokemon_game['id']}")
        
        print(f"\n🔍 Cercando espansioni Pokémon...")
        expansions_response = requests.get(f"{BASE_URL}/expansions", headers=headers)
        if expansions_response.status_code == 200:
            expansions = expansions_response.json()
            pokemon_expansions = [exp for exp in expansions if exp.get('game_id') == pokemon_game['id']]
            
            print(f"📦 Trovate {len(pokemon_expansions)} espansioni Pokémon:")
            for exp in pokemon_expansions[:10]:  # Mostra solo le prime 10
                print(f"   {exp.get('id', 'N/A')}: {exp.get('code', 'N/A')} - {exp.get('name', 'N/A')}")
            
            if pokemon_expansions:
                # Testa la prima espansione per trovare blueprint
                test_expansion = pokemon_expansions[0]
                print(f"\n🔍 Cercando blueprint per espansione: {test_expansion.get('name', 'N/A')} (ID: {test_expansion.get('id', 'N/A')})")
                
                blueprints_response = requests.get(f"{BASE_URL}/blueprints/export?expansion_id={test_expansion['id']}", headers=headers)
                if blueprints_response.status_code == 200:
                    blueprints = blueprints_response.json()
                    print(f"📋 Trovati {len(blueprints)} blueprint")
                    
                    if blueprints:
                        # Testa i primi 3 blueprint per vedere se sono disponibili nel marketplace
                        for i, blueprint in enumerate(blueprints[:3]):
                            print(f"\n🔍 Test blueprint {i+1}: {blueprint.get('name', 'N/A')} (ID: {blueprint.get('id', 'N/A')})")
                            
                            marketplace_response = requests.get(f"{BASE_URL}/marketplace/products?blueprint_id={blueprint['id']}", headers=headers)
                            if marketplace_response.status_code == 200:
                                marketplace_data = marketplace_response.json()
                                if str(blueprint['id']) in marketplace_data:
                                    products = marketplace_data[str(blueprint['id'])]
                                    print(f"   ✅ Disponibile nel marketplace: {len(products)} prodotti")
                                    
                                    # Mostra i primi 3 prodotti con prezzi
                                    for j, product in enumerate(products[:3]):
                                        price_cents = product.get('price', {}).get('cents', 0)
                                        price_euros = price_cents / 100.0
                                        seller = product.get('user', {}).get('username', 'N/A')
                                        can_sell_via_hub = product.get('user', {}).get('can_sell_via_hub', False)
                                        print(f"      {j+1}. €{price_euros:.2f} - {seller} (CT Zero: {can_sell_via_hub})")
                                else:
                                    print(f"   ❌ Non disponibile nel marketplace")
                            else:
                                print(f"   ❌ Errore API: {marketplace_response.status_code}")
                else:
                    print(f"❌ Errore nel recupero blueprint: {blueprints_response.status_code}")
        else:
            print(f"❌ Errore nel recupero espansioni: {expansions_response.status_code}")
    else:
        print("❌ Gioco Pokémon non trovato")
else:
    print(f"❌ Errore nel recupero giochi: {response.status_code}") 