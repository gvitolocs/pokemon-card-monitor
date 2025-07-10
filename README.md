# Pokemon Card Monitor

Sistema di monitoraggio automatico per carte Pokemon su CardTrader Zero con notifiche email.

## Funzionalità

- 🔍 Monitoraggio continuo dei prezzi CardTrader Zero
- 📧 Notifiche email ogni minuto con prezzi minimi
- 🚨 Avvisi automatici quando i prezzi scendono sotto €1.00
- 🔗 Link diretti alle carte monitorate
- 🤖 Funzione di acquisto automatico (opzionale)

## Carte Monitorate

1. **Prime Catcher 157/162** (Temporal Forces) - Blueprint ID: 275762
2. **Prime Catcher 119/131** (Prismatic Evolutions) - Blueprint ID: 316749

## Configurazione

### Variabili d'Ambiente

- `CARDTRADER_API_KEY`: Token API CardTrader
- `RESEND_API_KEY`: Chiave API Resend per le email
- `EMAIL_FROM`: Email mittente (default: onboarding@resend.dev)
- `EMAIL_TO`: Email destinatario
- `CHECK_INTERVAL_MINUTES`: Intervallo di controllo in minuti (default: 1)
- `PRICE_THRESHOLD`: Soglia prezzo in euro (default: 1.0)

### Locale

1. Installa le dipendenze:
   ```bash
   pip install -r requirements.txt
   ```

2. Configura il file `config.py` con le tue credenziali

3. Esegui il monitoraggio:
   ```bash
   python pokemon_monitor.py --continuous
   ```

### Render (Deployment)

1. Configura le variabili d'ambiente su Render
2. Il sistema si avvierà automaticamente con `python pokemon_monitor.py --continuous`

## Output

Il sistema invia email ogni minuto con:
- Prezzi minimi attuali per entrambe le carte
- Link diretti alle carte
- Timestamp dell'ultimo controllo

## Log

I log mostrano:
- Numero di inserzioni CardTrader Zero trovate
- Prezzi ordinati dal più basso
- Offerte sotto soglia (se presenti)
- Stato delle email inviate 