#!/usr/bin/env python3
"""
Test rapido per verificare Resend
"""

import resend

# Configurazione
resend.api_key = "***REMOVED***"

def test_resend():
    """Test invio email con Resend"""
    print("🧪 Test invio email con Resend...")
    
    try:
        r = resend.Emails.send({
            "from": "onboarding@resend.dev",
            "to": "vitologiuseppe17@gmail.com",
            "subject": "🎴 Pokemon Card Monitor - Test Sistema",
            "html": """
            <h2>🎴 Pokemon Card Monitor</h2>
            <p>Il sistema è configurato correttamente con Resend!</p>
            <p><strong>Funzionalità:</strong></p>
            <ul>
                <li>✅ Monitoraggio automatico ogni ora</li>
                <li>✅ Solo inserzioni CardTrader Zero</li>
                <li>✅ Notifiche email per prezzi ≤€1.00</li>
                <li>✅ Email via Resend (gratuito)</li>
            </ul>
            <p><em>Test completato con successo!</em></p>
            """
        })
        
        print(f"✅ Email inviata con successo!")
        print(f"📧 ID: {r['id']}")
        print("📧 Controlla la tua casella di posta (vitologiuseppe17@gmail.com)")
        return True
        
    except Exception as e:
        print(f"❌ Errore nell'invio email: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Test Rapido Resend")
    print("=" * 40)
    test_resend() 