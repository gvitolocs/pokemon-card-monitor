"""
Configurazione Email per il Sistema di Monitoraggio Pokemon
==========================================================

Sostituisci i valori con le tue credenziali Resend:
- RESEND_API_KEY: La tua chiave API Resend
- EMAIL_FROM: L'email del mittente (deve essere verificata su Resend)
- EMAIL_TO: L'email del destinatario
"""

class settings:
    # Chiave API Resend (ottieni da https://resend.com/api-keys)
    RESEND_API_KEY = "re_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
    
    # Email del mittente (deve essere verificata su Resend)
    EMAIL_FROM = "noreply@tuodominio.com"
    
    # Email del destinatario
    EMAIL_TO = "tuo@email.com" 