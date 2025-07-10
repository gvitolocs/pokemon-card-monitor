# 🎴 Sistema di Monitoraggio Carte Pokemon - CardTrader Zero

Sistema semplice per monitorare i prezzi delle carte Pokemon su CardTrader Zero e ricevere notifiche email quando i prezzi scendono sotto una soglia specificata.

## ✨ Funzionalità

- 🔍 **Monitoraggio automatico** dei prezzi CardTrader Zero
- 📧 **Email riepilogative ogni minuto** con tutti i prezzi minimi
- 🚨 **Notifiche immediate** quando prezzi scendono sotto soglia
- ⏰ **Monitoraggio continuo** ogni minuto
- 🚀 **Email di avvio** con prezzi minimi attuali
- 🎯 **Configurazione semplice** per diverse carte

## 🚀 Installazione

1. **Installa le dipendenze:**
   ```bash
   pip install requests schedule
   ```

2. **Configura il token CardTrader:**
   - Modifica `TOKEN` nel file `pokemon_monitor.py`
   - Ottieni il token da [CardTrader Developer Portal](https://cardtrader.com/developer)

3. **Configura le email:**
   - Modifica `config.py` con le tue credenziali Resend
   - Ottieni la chiave API da [Resend](https://resend.com/api-keys)

## 📝 Configurazione

### Carte da monitorare
Modifica `BLUEPRINT_IDS` in `pokemon_monitor.py`:
```python
BLUEPRINT_IDS = ["275762", "316749"]  # Le tue carte
```

### Soglia di prezzo
Modifica `PRICE_THRESHOLD` in `pokemon_monitor.py`:
```python
PRICE_THRESHOLD = 1.0  # Soglia in euro
```

### Email
Modifica `config.py`:
```python
RESEND_API_KEY = "re_tua_chiave_api"
EMAIL_FROM = "noreply@tuodominio.com"
EMAIL_TO = "tuo@email.com"
```

## 🎯 Utilizzo

### Controllo singolo
```bash
python pokemon_monitor.py
```

### Monitoraggio continuo
```bash
python pokemon_monitor.py --start
```

## 📧 Email ricevute

### Email di avvio
- Prezzi minimi attuali per tutte le carte
- Link diretti alle carte

### Email riepilogative (ogni minuto)
- Prezzi minimi aggiornati per tutte le carte
- Numero di offerte sotto soglia
- Link diretti alle carte
- Evidenziazione se ci sono offerte sotto soglia

### Email di notifica immediata
- Inviata quando una carta scende sotto soglia
- Prezzo più basso trovato
- Link alla carta

## 🔧 Struttura del progetto

```
pokemon-card-monitor/
├── pokemon_monitor.py    # Script principale
├── config.py            # Configurazione email
├── requirements.txt     # Dipendenze
└── README.md           # Questo file
```

## 🐛 Risoluzione problemi

### "Email non configurata"
- Verifica che `config.py` sia configurato correttamente
- Controlla che la chiave API Resend sia valida

### "Token non valido"
- Verifica che il token CardTrader sia corretto
- Controlla che il token abbia i permessi necessari

### "Libreria schedule non installata"
```bash
pip install schedule
```

## 📋 Log

Il sistema mostra log dettagliati:
- ✅ Prodotti trovati
- 💰 Prezzi minimi
- 🚨 Offerte sotto soglia
- 📧 Invio email

## 🔒 Sicurezza

- Il token CardTrader è incluso nel codice (per semplicità)
- Per produzione, usa variabili d'ambiente
- Le chiavi API sono in `config.py` separato

## 📞 Supporto

Per problemi o domande:
1. Controlla i log a schermo
2. Verifica la configurazione
3. Controlla la documentazione CardTrader API 