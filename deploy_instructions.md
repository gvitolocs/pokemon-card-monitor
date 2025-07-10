# 🚀 Istruzioni Deploy Pokemon Card Monitor

## 📋 Prerequisiti
- Account GitHub
- Account Render.com (gratuito)
- Token CardTrader (già configurato)
- Account Resend (gratuito, 3,000 email/mese)

## 🔧 Setup Resend (Gratuito)

### 1. Registrati su Resend
1. Vai su [Resend.com](https://resend.com)
2. Clicca "Get Started"
3. **Registrati** con la tua email (dove riceverai le notifiche)
4. **Verifica la tua email** (controlla la casella di posta)

### 2. Genera API Key
1. Vai su **"API Keys"** nel menu laterale
2. Clicca **"Create API Key"**
3. Dai un nome (es. "Pokemon Card Monitor")
4. **Salva l'API Key** (inizia con `re_`)

### 3. Verifica il Dominio (Opzionale)
Per email più affidabili:
1. Vai su **"Domains"**
2. Clicca **"Add Domain"**
3. Aggiungi il tuo dominio (es. `tuodominio.com`)
4. Segui le istruzioni DNS

**Se non hai un dominio**, puoi usare `resend.dev` (gratuito).

## 🌐 Deploy su Render

### 1. Fork del Repository
1. Vai su [GitHub](https://github.com) e fai fork di questo repository
2. Clona il fork sul tuo computer (opzionale)

### 2. Crea il Servizio su Render
1. Vai su [Render.com](https://render.com) e registrati
2. Clicca "New +" → "Web Service"
3. Connetti il tuo repository GitHub
4. Configura il servizio:

**Configurazione Base:**
- **Name**: `pokemon-card-monitor`
- **Environment**: `Python 3`
- **Build Command**: `cd backend && pip install -r requirements.txt`
- **Start Command**: `cd backend && python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT`

### 3. Configura le Variabili d'Ambiente
Nella sezione "Environment Variables" aggiungi:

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

### 4. Deploy
1. Clicca "Create Web Service"
2. Aspetta che il deploy sia completato (circa 2-3 minuti)
3. Il servizio sarà disponibile su `https://tuo-app.onrender.com`

## 🔔 Setup UptimeRobot (Mantiene l'app attiva)

### 1. Crea Account UptimeRobot
1. Vai su [UptimeRobot.com](https://uptimerobot.com)
2. Registrati (gratuito)

### 2. Configura il Monitor
1. Clicca "Add New Monitor"
2. Configura:
   - **Monitor Type**: HTTP(s)
   - **URL**: `https://tuo-app.onrender.com/health`
   - **Monitoring Interval**: 5 minutes
   - **Name**: Pokemon Card Monitor
3. Clicca "Create Monitor"

## 📱 Test del Sistema

### 1. Verifica il Deploy
```bash
curl https://tuo-app.onrender.com/health
```
Dovrebbe restituire: `{"status": "healthy"}`

### 2. Test Notifiche Resend
```bash
curl -X POST https://tuo-app.onrender.com/api/v1/notifications/test
```

### 3. Aggiungi le Carte al Monitoraggio
```bash
curl -X POST "https://tuo-app.onrender.com/api/v1/cards" \
  -H "Content-Type: application/json" \
  -d '{
    "cardtrader_id": "275762",
    "name": "Prime Catcher",
    "set_name": "Prismatic Evolutions",
    "price_threshold": 1.0
  }'
```

```bash
curl -X POST "https://tuo-app.onrender.com/api/v1/cards" \
  -H "Content-Type: application/json" \
  -d '{
    "cardtrader_id": "316749",
    "name": "Prime Catcher",
    "set_name": "Prismatic Evolutions",
    "price_threshold": 1.0
  }'
```

### 4. Verifica le Carte Monitorate
```bash
curl https://tuo-app.onrender.com/api/v1/cards/monitored
```

## 🎯 Cosa Succede Ora

1. **Ogni ora** il sistema controllerà i prezzi delle carte
2. **Solo inserzioni CardTrader Zero** (`can_sell_via_hub = True`)
3. **Se trova prezzi ≤€1.00**, invierà notifica email via Resend
4. **UptimeRobot** manterrà l'app attiva 24/7

## 📊 Monitoraggio

- **Logs**: Disponibili su Render Dashboard
- **Status**: Endpoint `/health` per verificare lo stato
- **API Docs**: `https://tuo-app.onrender.com/docs`
- **Resend Dashboard**: Monitora le email inviate

## 🔧 Troubleshooting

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
4. Controlla il dashboard Resend

---

**🎉 Il tuo sistema di monitoraggio CardTrader Zero con Resend è pronto!** 