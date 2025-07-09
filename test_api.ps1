# Test API CardTrader con PowerShell
$API_KEY = "***REMOVED***"
$BASE_URL = "https://api.cardtrader.com/api/v2"

$headers = @{
    "Authorization" = "Bearer $API_KEY"
    "Content-Type" = "application/json"
}

Write-Host "🚀 Test API CardTrader con PowerShell`n"

# Test 1: Connessione
Write-Host "🔗 Test connessione CardTrader..."
try {
    $response = Invoke-RestMethod -Uri "$BASE_URL/info" -Headers $headers -Method Get
    Write-Host "✅ Connessione OK!"
    Write-Host "📱 App: $($response.name)"
    Write-Host "🆔 App ID: $($response.id)"
} catch {
    Write-Host "❌ Errore connessione: $($_.Exception.Message)"
    exit
}

# Test 2: Giochi
Write-Host "`n🎮 Test recupero giochi..."
try {
    $response = Invoke-RestMethod -Uri "$BASE_URL/games" -Headers $headers -Method Get
    Write-Host "✅ Trovati $($response.Count) giochi:"
    
    $pokemonGame = $response | Where-Object { $_.name -eq "Pokemon" }
    if ($pokemonGame) {
        Write-Host "🎴 Pokemon (ID: $($pokemonGame.id)) - $($pokemonGame.display_name)"
        $gameId = $pokemonGame.id
    } else {
        Write-Host "❌ Pokemon non trovato"
        exit
    }
} catch {
    Write-Host "❌ Errore recupero giochi: $($_.Exception.Message)"
    exit
}

# Test 3: Espansioni
Write-Host "`n📦 Test recupero espansioni Pokemon..."
try {
    $response = Invoke-RestMethod -Uri "$BASE_URL/expansions" -Headers $headers -Method Get
    $pokemonExpansions = $response | Where-Object { $_.game_id -eq $gameId }
    
    Write-Host "✅ Trovate $($pokemonExpansions.Count) espansioni Pokemon:"
    
    $count = [Math]::Min(5, $pokemonExpansions.Count)
    for ($i = 0; $i -lt $count; $i++) {
        $exp = $pokemonExpansions[$i]
        Write-Host "  📋 $($exp.name) (ID: $($exp.id), Code: $($exp.code))"
    }
    
    if ($pokemonExpansions.Count -gt 0) {
        $expansionId = $pokemonExpansions[0].id
    } else {
        Write-Host "❌ Nessuna espansione Pokemon trovata"
        exit
    }
} catch {
    Write-Host "❌ Errore recupero espansioni: $($_.Exception.Message)"
    exit
}

# Test 4: Blueprints
Write-Host "`n🃏 Test recupero carte per espansione $expansionId..."
try {
    $params = @{expansion_id = $expansionId}
    $response = Invoke-RestMethod -Uri "$BASE_URL/blueprints/export" -Headers $headers -Method Get -Body $params
    
    Write-Host "✅ Trovate $($response.Count) carte:"
    
    $count = [Math]::Min(3, $response.Count)
    for ($i = 0; $i -lt $count; $i++) {
        $card = $response[$i]
        Write-Host "  🎴 $($card.name) (ID: $($card.id))"
    }
    
    if ($response.Count -gt 0) {
        $blueprintId = $response[0].id
    } else {
        Write-Host "❌ Nessuna carta trovata"
        exit
    }
} catch {
    Write-Host "❌ Errore recupero carte: $($_.Exception.Message)"
    exit
}

Write-Host "`n🎉 Tutti i test completati con successo!"
Write-Host "📊 Dati di test:"
Write-Host "   - Game ID: $gameId"
Write-Host "   - Expansion ID: $expansionId"
Write-Host "   - Blueprint ID: $blueprintId" 