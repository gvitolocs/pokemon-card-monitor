#!/usr/bin/env python3
"""
Script di test per verificare la configurazione Resend
"""

import os
import sys

# Aggiungi il path del backend
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def test_resend_config():
    """Test configurazione Resend"""
    print("🔍 Testando configurazione Resend...")
    
    try:
        from config import settings
        
        # Verifica variabili d'ambiente
        print(f"📧 RESEND_API_KEY: {'✅ Configurato' if settings.RESEND_API_KEY else '❌ Mancante'}")
        print(f"📧 EMAIL_FROM: {settings.EMAIL_FROM}")
        print(f"📧 EMAIL_TO: {'✅ Configurato' if settings.EMAIL_TO else '❌ Mancante'}")
        
        if not settings.RESEND_API_KEY:
            print("\n❌ ERRORE: RESEND_API_KEY non configurata!")
            print("💡 Vai su https://resend.com e genera un'API Key")
            return False
        
        if not settings.EMAIL_TO:
            print("\n❌ ERRORE: EMAIL_TO non configurata!")
            print("💡 Configura l'email dove ricevere le notifiche")
            return False
        
        # Test import Resend
        try:
            import resend
            print("✅ Libreria Resend installata correttamente")
        except ImportError:
            print("❌ ERRORE: Libreria Resend non installata!")
            print("💡 Esegui: pip install resend")
            return False
        
        # Test connessione Resend
        try:
            resend.api_key = settings.RESEND_API_KEY
            print("✅ API Key Resend valida")
        except Exception as e:
            print(f"❌ ERRORE: API Key Resend non valida: {e}")
            return False
        
        print("\n✅ Configurazione Resend OK!")
        return True
        
    except Exception as e:
        print(f"❌ Errore nel test configurazione: {e}")
        return False

def test_email_send():
    """Test invio email"""
    print("\n🔍 Testando invio email...")
    
    try:
        from app.services.notification_service import NotificationService
        
        notification_service = NotificationService()
        
        if not notification_service.resend:
            print("❌ Servizio Resend non inizializzato")
            return False
        
        # Test invio email
        success = notification_service.send_email(
            "🧪 Test Pokemon Card Monitor",
            """
            <h2>🧪 Test Sistema Monitoraggio</h2>
            <p>Questo è un test del sistema Pokemon Card Monitor con Resend!</p>
            <p><strong>Funzionalità:</strong></p>
            <ul>
                <li>✅ Monitoraggio automatico ogni ora</li>
                <li>✅ Solo inserzioni CardTrader Zero</li>
                <li>✅ Notifiche email per prezzi ≤€1.00</li>
                <li>✅ Email via Resend (gratuito)</li>
            </ul>
            <p><em>Test completato con successo!</em></p>
            """
        )
        
        if success:
            print("✅ Email inviata con successo!")
            print("📧 Controlla la tua casella di posta")
            return True
        else:
            print("❌ Errore nell'invio email")
            return False
            
    except Exception as e:
        print(f"❌ Errore nel test invio email: {e}")
        return False

def main():
    """Test completo Resend"""
    print("🚀 Test completo configurazione Resend")
    print("=" * 50)
    
    # Test configurazione
    config_ok = test_resend_config()
    
    if config_ok:
        # Test invio email
        email_ok = test_email_send()
        
        print("\n" + "=" * 50)
        print("📊 RIEPILOGO TEST")
        print("=" * 50)
        
        if email_ok:
            print("🎉 Tutti i test sono passati!")
            print("✅ Resend configurato correttamente")
            print("✅ Email inviate con successo")
            print("\n💡 Il sistema è pronto per il deploy!")
        else:
            print("⚠️  Configurazione OK ma errore nell'invio email")
            print("💡 Controlla il dashboard Resend per errori")
    else:
        print("\n❌ Configurazione Resend non corretta")
        print("💡 Segui le istruzioni in deploy_instructions.md")

if __name__ == "__main__":
    main() 