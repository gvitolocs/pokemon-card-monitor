# Pokemon Card Monitor

Un sistema di monitoraggio prezzi per carte Pokémon che utilizza le API di CardTrader per tracciare i prezzi minimi e inviare notifiche via Telegram/Email.

## Caratteristiche

- 🎯 Monitoraggio prezzi 24/7
- 📊 Tracciamento prezzi minimi
- 🔔 Notifiche Telegram/Email
- 💰 Completamente gratuito
- 🚀 Deploy automatico su Render

## Stack Tecnologico

- **Backend**: Python + FastAPI
- **Database**: SQLite
- **Scheduler**: APScheduler
- **Notifiche**: Telegram Bot + SMTP
- **Hosting**: Railway (gratuito)

## Setup Locale

1. Clona il repository
2. Copia `env.example` in `.env` e configura le variabili
3. Avvia l'applicazione:
   ```bash
   python run_local.py
   ```
   Oppure manualmente:
   ```bash
   cd backend
   pip install -r requirements.txt
   python -m uvicorn app.main:app --reload
   ```
4. Apri http://localhost:8000/docs per l'API documentation

## Deploy su Render

1. Fork questo repository
2. Vai su [Render.com](https://render.com) e registrati
3. Crea un nuovo "Web Service"
4. Connetti il tuo repository GitHub
5. Configura le variabili d'ambiente
6. Deploy automatico!

**Nota**: Render ha un limite di 15 minuti di inattività. Per mantenere l'app attiva 24/7, usa [UptimeRobot](https://uptimerobot.com) per pingare l'endpoint `/health` ogni 5 minuti.

### Setup UptimeRobot (Gratuito)

1. Vai su [uptimerobot.com](https://uptimerobot.com) e registrati
2. Clicca "Add New Monitor"
3. Configura:
   - **Monitor Type**: HTTP(s)
   - **URL**: `https://tuo-app.onrender.com/health`
   - **Monitoring Interval**: 5 minutes
   - **Name**: Pokemon Card Monitor
4. Salva e l'app rimarrà attiva 24/7!

## Configurazione

### 1. CardTrader API
1. Registrati su [CardTrader](https://www.cardtrader.com/)
2. Vai nelle impostazioni del tuo account
3. Genera una API key
4. Aggiungi `CARDTRADER_API_KEY=your_key` nel file `.env`

### 2. Telegram Bot (Raccomandato)
1. Crea un bot con [@BotFather](https://t.me/botfather) su Telegram
2. Ottieni il token del bot
3. Avvia una conversazione con il bot
4. Ottieni il tuo Chat ID da [@userinfobot](https://t.me/userinfobot)
5. Aggiungi nel `.env`:
   ```
   TELEGRAM_BOT_TOKEN=your_bot_token
   TELEGRAM_CHAT_ID=your_chat_id
   ```

### 3. Email (Opzionale)
1. Abilita l'autenticazione a 2 fattori su Gmail
2. Genera una password per le app
3. Aggiungi nel `.env`:
   ```
   EMAIL_USER=your_email@gmail.com
   EMAIL_PASSWORD=your_app_password
   EMAIL_RECIPIENT=recipient@email.com
   ```

## Variabili d'ambiente

Copia `env.example` in `.env` e configura:

```
# Database
DATABASE_URL=sqlite:///./data/cards.db

# CardTrader API
CARDTRADER_API_KEY=your_api_key
CARDTRADER_BASE_URL=https://api.cardtrader.com/api/v2

# Telegram Bot
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id

# Email Settings
EMAIL_SMTP_SERVER=smtp.gmail.com
EMAIL_SMTP_PORT=587
EMAIL_USER=your_email@gmail.com
EMAIL_PASSWORD=your_app_password
EMAIL_RECIPIENT=recipient@email.com

# Monitoring Settings
CHECK_INTERVAL_MINUTES=30
PRICE_THRESHOLD_PERCENT=5.0

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/monitor.log
```

## Struttura del Progetto

```
pokemon-card-monitor/
├── backend/
│   ├── app/
│   │   ├── models/          # Modelli database
│   │   ├── services/        # Servizi (CardTrader, notifiche)
│   │   ├── api/            # Endpoints API
│   │   └── main.py         # Entry point
│   ├── requirements.txt
│   └── config.py
├── data/
│   └── cards.db           # Database SQLite
├── logs/
└── README.md

## Uso dell'API

### Endpoints Principali

- `GET /api/v1/cards` - Lista tutte le carte
- `GET /api/v1/cards/monitored` - Solo carte monitorate
- `POST /api/v1/cards` - Aggiungi una carta
- `DELETE /api/v1/cards/{id}` - Rimuovi una carta
- `POST /api/v1/cards/{id}/toggle` - Attiva/disattiva monitoraggio
- `GET /api/v1/search?query=charizard` - Cerca carte su CardTrader
- `POST /api/v1/check-prices` - Controllo manuale prezzi
- `GET /health` - Stato del servizio

### Esempio: Aggiungere una carta

```bash
curl -X POST "http://localhost:8000/api/v1/cards" \
  -H "Content-Type: application/json" \
  -d '{
    "cardtrader_id": "12345",
    "name": "Charizard",
    "set_name": "Base Set",
    "rarity": "Holo Rare",
    "price_threshold": 5.0
  }'
```

### Esempio: Cercare carte

```bash
curl "http://localhost:8000/api/v1/search?query=charizard&limit=5"
``` 