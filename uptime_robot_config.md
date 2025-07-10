# Configurazione UptimeRobot per Pokemon Card Monitor

## 🎯 **Obiettivo**
Mantenere il monitoraggio attivo chiamando l'endpoint `/api/v1/keep-alive` ogni 5 minuti.

## 📋 **Configurazione UptimeRobot**

### 1. **Crea un nuovo monitor**
- **Monitor Type**: HTTP(s)
- **URL**: `https://pokemon-card-monitor.onrender.com/api/v1/keep-alive`
- **Method**: HEAD (UptimeRobot supporta solo HEAD)
- **Interval**: 5 minutes

### 2. **Impostazioni avanzate**
- **Timeout**: 30 seconds
- **Retry**: 3 times
- **Alert**: Only when down

### 3. **Cosa fa questo endpoint**
- ✅ **Riavvia automaticamente** lo scheduler se si è fermato
- ✅ **Mantiene il monitoraggio attivo** 24/7
- ✅ **Non esegue controllo prezzi** (solo HEAD per UptimeRobot)
- ✅ **Per controllo completo usa GET** manualmente

### 4. **Note importanti**
- **UptimeRobot**: Usa solo HEAD (più veloce, solo keep-alive)
- **Test manuale**: Usa GET per controllo prezzi completo
- **Endpoint GET**: `https://pokemon-card-monitor.onrender.com/api/v1/keep-alive`

## 🔄 **Alternativa: Cron Job**

Se non vuoi usare UptimeRobot, puoi usare un servizio cron:

```bash
# Chiama l'endpoint ogni 5 minuti
*/5 * * * * curl -X GET https://pokemon-card-monitor.onrender.com/api/v1/keep-alive
```

## 📊 **Monitoraggio dello Stato**

Puoi anche controllare lo stato del monitoraggio:
```
GET https://pokemon-card-monitor.onrender.com/api/v1/monitoring-status
```

## 🎉 **Risultato**
Con questa configurazione, il sistema rimarrà attivo 24/7 e controllerà i prezzi ogni ora automaticamente! 