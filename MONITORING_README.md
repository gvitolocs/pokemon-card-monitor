# 🎴 Monitoraggio Continuo CardTrader Zero

Sistema di monitoraggio automatico che controlla i prezzi delle carte Pokémon su CardTrader Zero ogni ora e invia notifiche email.

## 🚀 Funzionalità

- ✅ **Monitoraggio automatico** ogni ora
- ✅ **Email di avvio** con i prezzi attuali
- ✅ **Solo inserzioni CardTrader Zero** (`can_sell_via_hub = True`)
- ✅ **Notifiche email** via Resend (gratuito)
- ✅ **Soglia prezzo personalizzabile** (default ≤€1.00)
- ✅ **Monitoraggio di più blueprint** contemporaneamente
- ✅ **Log dettagliati** con timestamp

## 📋 Carte Monitorate

Attualmente monitora questi blueprint:
- **275762**: Prime Catcher (Prismatic Evolutions)
- **316749**: Prime Catcher (Prismatic Evolutions)

## 🔧 Setup

### 1. Installazione Dipendenze

```bash
pip install requests schedule
```

### 2. Configurazione Email (Resend)

Il sistema usa Resend per l'invio delle email (gratuito, 3,000 email/mese).

**Se non hai già configurato Resend:**

1. Registrati su [Resend.com](https://resend.com)
2. Genera un'API Key
3. Configura le variabili nel file `backend/config.py`:

```python
RESEND_API_KEY = "re_tua_api_key_qui"
EMAIL_FROM = "onboarding@resend.dev"
EMAIL_TO = "tua_email@gmail.com"
```

## 📱 Utilizzo

### Test Singolo

Per un controllo una tantum:

```bash
python test_cardtrader_zero_monitor.py
```

### Monitoraggio Continuo

Per avviare il monitoraggio ogni 30 minuti:

```bash
python monitor_continuous.py
```

**Oppure:**

```bash
python test_cardtrader_zero_monitor.py --continuous
```

## 📧 Notifiche Email

### Quando vengono inviate

Le email vengono inviate quando:
- Il prezzo più basso di CardTrader Zero è **≤€1.00**
- Il sistema rileva una nuova offerta sotto soglia

### Contenuto Email

Ogni email contiene:
- **Blueprint ID** della carta
- **Prezzo più basso** trovato
- **Nome del venditore**
- **Timestamp** del controllo
- **Link diretto** al marketplace CardTrader

### Esempio Email

```
Oggetto: 💰 CardTrader Zero - Prezzo 0.98€ (Blueprint 316749)

🎴 Monitoraggio CardTrader Zero

Blueprint ID: 316749
Prezzo più basso: €0.98
Venditore: Timetwistergames
Timestamp: 2025-07-10 15:30:00
Link: https://www.cardtrader.com/marketplace/products/316749

Monitoraggio automatico ogni 30 minuti
```

## ⏰ Schedulazione

Il sistema controlla i prezzi:
- **Immediatamente** all'avvio
- **Ogni 30 minuti** automaticamente
- **24/7** finché il processo è attivo

## 🔍 Log e Output

Il sistema mostra:
- Timestamp di ogni controllo
- Prezzo più basso per ogni blueprint
- Venditore della carta
- Status delle notifiche email
- Riepilogo finale

### Esempio Output

```
🕐 Controllo prezzi alle 2025-07-10 15:30:00
============================================================

🔍 Controllando Blueprint ID: 275762
   💰 Prezzo più basso: €1.58 - WaferTCG

🔍 Controllando Blueprint ID: 316749
   💰 Prezzo più basso: €1.06 - Loopgames

📊 RIEPILOGO:
   ✅ Blueprint 275762: €1.58 - WaferTCG
   ✅ Blueprint 316749: €1.06 - Loopgames
============================================================
```

## 🛠️ Personalizzazione

### Modificare i Blueprint

Modifica la lista `blueprint_ids` nel file `