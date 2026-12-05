# Pokemon Card Monitor

Monitor continuo per i prezzi delle carte Pokemon su CardTrader Zero con notifiche email.

## Caratteristiche

- 🔍 Monitoraggio automatico dei prezzi CardTrader Zero
- 📧 Notifiche email quando i prezzi scendono sotto soglia
- 🌐 Health check endpoint per UptimeRobot
- ⏰ Controlli programmati ogni 60 minuti (configurabile)
- 🚀 Pronto per il deployment su Render

## Carte Monitorate

- **Prime Catcher 157/162** (Blueprint ID: 275762)
- **Prime Catcher 119/131** (Blueprint ID: 316749)

## Configurazione

### Variabili d'Ambiente

```bash
# Obbligatorie per le email
RESEND_API_KEY=your_resend_api_key
EMAIL_TO=your_email@example.com

# Opzionali
EMAIL_FROM=onboarding@resend.dev  # Default
PRICE_THRESHOLD=1.0               # Default: €1.00
CHECK_INTERVAL_MINUTES=60         # Default: 60 minuti
CARDTRADER_TOKEN=your_cardtrader_token  # Obbligatoria: letta solo dall'ambiente
```

### Installazione Locale

1. Clona il repository
2. Installa le dipendenze:
   ```bash
   pip install -r requirements.txt
   ```
3. Imposta le variabili d'ambiente:

   **Windows PowerShell:**
   ```powershell
   $env:RESEND_API_KEY="your_resend_api_key"
   $env:EMAIL_TO="owner@example.com"
   ```

   **Windows CMD:**
   ```cmd
   set RESEND_API_KEY=your_resend_api_key
   set EMAIL_TO=your_email@example.com
   ```

   **Linux/Mac:**
   ```bash
   export RESEND_API_KEY="your_resend_api_key"
   export EMAIL_TO="your_email@example.com"
   ```

4. Esegui:
   ```bash
   python monitor_continuous.py
   ```

## Deployment su Render

1. Crea un nuovo account su [Render](https://render.com)
2. Connetti il repository GitHub
3. Crea un nuovo **Web Service**
4. Configura le variabili d'ambiente:
   - `CARDTRADER_TOKEN`
   - `RESEND_API_KEY`
   - `EMAIL_TO`
5. Deploy!

Il file `render.yaml` è già configurato per il deployment automatico.

## Endpoint Health Check

- `GET /` - Health check principale
- `GET /api/v1/keep-alive` - Keep-alive per UptimeRobot
- `GET /status` - Status dettagliato

## Funzionamento

1. **Avvio**: Il monitor controlla immediatamente i prezzi e invia un'email di riepilogo
2. **Monitoraggio**: Controlla i prezzi ogni 60 minuti (configurabile)
3. **Notifiche**: Invia email quando trova prezzi sotto la soglia di €1.00
4. **Health Check**: Mantiene attivo l'endpoint per UptimeRobot
5. **Heartbeat**: Log ogni 10 minuti per verificare che il servizio sia attivo

## Logs

Il monitor mostra:
- Prezzi trovati per ogni blueprint
- Prime 3 offerte CardTrader Zero
- Stato delle email inviate
- Timestamp di ogni controllo

## Troubleshooting

### Email non inviate
- Verifica che `RESEND_API_KEY` e `EMAIL_TO` siano impostati
- Controlla i logs per errori di invio

### Prezzi non aggiornati
- CardTrader API ha rate limiting
- I dati potrebbero essere cache per alcuni minuti
- Il monitor include delay tra le richieste

### Health check fallisce
- Verifica che il servizio sia in esecuzione
- Controlla i logs per errori
- L'endpoint `/` dovrebbe restituire status 200 