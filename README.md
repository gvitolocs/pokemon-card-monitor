# 🎴 Pokemon Card Monitor

Sistema di monitoraggio automatico per carte Pokémon su CardTrader, specializzato in **CardTrader Zero** (spedizione consolidata).

## 🚀 Caratteristiche

- ✅ **Monitoraggio automatico** ogni ora
- ✅ **Solo inserzioni CardTrader Zero** (`can_sell_via_hub = True`)
- ✅ **Notifiche Telegram** in tempo reale
- ✅ **Notifiche Email** opzionali
- ✅ **Soglia prezzo personalizzabile** (default ≤€1.00)
- ✅ **API REST** completa
- ✅ **Deploy automatico** su Render
- ✅ **Uptime 24/7** con UptimeRobot

## 📋 Prerequisiti

- Account GitHub
- Account Render.com (gratuito)
- Token CardTrader (già configurato)
- Account Resend (gratuito, 3,000 email/mese)

## 🔧 Setup Rapido

### 1. Deploy su Render

1. **Fork** questo repository su GitHub
2. Vai su [Render.com](https://render.com) e registrati
3. Clicca "New +" → "Web Service"
4. Connetti il tuo repository GitHub
5. Configura:

```bash
# Build Command
cd backend && pip install -r requirements.txt

# Start Command  
cd backend && python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### 2. Variabili d'Ambiente

Aggiungi queste variabili su Render:

```bash
# Database
DATABASE_URL=sqlite:///./data/cards.db

# CardTrader API (già configurato)
CARDTRADER_API_KEY=***REMOVED***
CARDTRADER_BASE_URL=https://api.cardtrader.com/api/v2

# Resend Email Settings (già configurato)
RESEND_API_KEY=***REMOVED***
EMAIL_FROM=onboarding@resend.dev
EMAIL_TO=vitologiuseppe17@gmail.com

# Monitoring Settings
CHECK_INTERVAL_MINUTES=60
PRICE_THRESHOLD_PERCENT=5.0

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/monitor.log
```

### 3. Configura Resend

1. **Registrati** su [Resend.com](https://resend.com) (gratuito)
2. **Genera API Key** nelle impostazioni
3. **Sostituisci** i valori nelle variabili d'ambiente:
   - `RESEND_API_KEY`: La tua API Key Resend (inizia con `re_`)
   - `EMAIL_FROM`: `noreply@resend.dev` (o il tuo dominio)
   - `EMAIL_TO`: L'email dove ricevere le notifiche

### 4. Setup UptimeRobot

1. Registrati su [UptimeRobot.com](https://uptimerobot.com)
2. Clicca "Add New Monitor"
3. Configura:
   - **Monitor Type**: HTTP(s)
   - **URL**: `https://tuo-app.onrender.com/health`
   - **Monitoring Interval**: 5 minutes
   - **Name**: Pokemon Card Monitor

## 📱 Utilizzo

### Aggiungere Carte al Monitoraggio

```bash
# Carta 1: Prime Catcher (275762)
curl -X POST "https://tuo-app.onrender.com/api/v1/cards" \
  -H "Content-Type: application/json" \
  -d '{
    "cardtrader_id": "275762",
    "name": "Prime Catcher",
    "set_name": "Prismatic Evolutions",
    "price_threshold": 1.0
  }'

# Carta 2: Prime Catcher (316749)
curl -X POST "https://tuo-app.onrender.com/api/v1/cards" \
  -H "Content-Type: application/json" \
  -d '{
    "cardtrader_id": "316749",
    "name": "Prime Catcher", 
    "set_name": "Prismatic Evolutions",
    "price_threshold": 1.0
  }'
```

### Verificare le Carte Monitorate

```bash
curl https://tuo-app.onrender.com/api/v1/cards/monitored
```

### Test Manuale Controllo Prezzi

```bash
curl -X POST https://tuo-app.onrender.com/api/v1/monitor/check-prices
```

### Test Notifiche Resend

```bash
curl -X POST https://tuo-app.onrender.com/api/v1/notifications/test
```

## 🎯 Come Funziona

1. **Ogni ora** il sistema controlla automaticamente i prezzi
2. **Solo inserzioni CardTrader Zero** vengono considerate
3. **Se trova prezzi ≤€1.00**, invia notifica email via Resend
4. **UptimeRobot** mantiene l'app attiva 24/7

## 📊 API Endpoints

| Endpoint | Metodo | Descrizione |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/v1/cards` | GET | Lista tutte le carte |
| `/api/v1/cards/monitored` | GET | Carte monitorate |
| `/api/v1/cards` | POST | Aggiungi carta |
| `/api/v1/cards/{id}` | DELETE | Rimuovi carta |
| `/api/v1/cards/{id}/toggle` | POST | Toggle monitoraggio |
| `/api/v1/monitor/check-prices` | POST | Controllo manuale prezzi |
| `/api/v1/notifications/test` | POST | Test notifiche |

## 🔍 Monitoraggio

- **Logs**: Disponibili su Render Dashboard
- **Status**: Endpoint `/health` per verificare lo stato
- **API Docs**: `https://tuo-app.onrender.com/docs`

## 🛠️ Sviluppo Locale

```bash
# Clona il repository
git clone https://github.com/tuo-username/pokemon-card-monitor.git
cd pokemon-card-monitor

# Installa dipendenze
cd backend
pip install -r requirements.txt

# Avvia il server
python -m uvicorn app.main:app --reload
```

## 📝 Configurazione

Il file `backend/config.py` contiene tutte le impostazioni:

```python
# Intervallo di controllo (minuti)
CHECK_INTERVAL_MINUTES = 60

# Soglia prezzo per notifiche (euro)
PRICE_THRESHOLD = 1.0

# Logging
LOG_LEVEL = "INFO"
```

## 🚨 Troubleshooting

### App non si avvia
- Controlla i log su Render Dashboard
- Verifica che tutte le variabili d'ambiente siano configurate

### Non ricevi notifiche
- Verifica che l'API Key Resend sia corretta
- Controlla che l'email destinatario sia configurata
- Testa le notifiche con l'endpoint `/api/v1/notifications/test`
- Controlla il dashboard Resend per errori

### App si ferma dopo 15 minuti
- UptimeRobot dovrebbe mantenerla attiva
- Se continua, aumenta l'intervallo di UptimeRobot a 3 minuti

## 📞 Supporto

Se hai problemi:
1. Controlla i log su Render
2. Verifica le variabili d'ambiente
3. Testa gli endpoint manualmente
4. Controlla la documentazione API su `/docs`

---

**🎉 Il tuo sistema di monitoraggio CardTrader Zero è pronto!** 