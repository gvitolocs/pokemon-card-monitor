#!/usr/bin/env python3
"""
Test semplice per l'invio email con prezzo minimo
"""

import requests
import os
from dotenv import load_dotenv

# Carica le variabili d'ambiente
load_dotenv()

# Configurazione Resend
RESEND_API_KEY = "***REMOVED***"
EMAIL_FROM = "onboarding@resend.dev"
EMAIL_TO = "vitologiuseppe17@gmail.com"

def send_test_email(min_price="€1.06"):
    """Invia email di test con prezzo minimo"""
    print(f"💌 Invio email di test con prezzo minimo: {min_price}")
    
    try:
        subject = f"🧪 Test Email - Prezzo min: {min_price}"
        
        html_content = f"""
        <h2>🧪 Test Email Pokemon Card Monitor</h2>
        <p>Questo è un test del sistema di monitoraggio.</p>
        <ul>
            <li>✅ Sistema funzionante</li>
            <li>💰 Prezzo minimo attuale: {min_price}</li>
            <li>🎴 Carte monitorate: 275762, 316749</li>
            <li>⏰ Controllo ogni 60 minuti</li>
        </ul>
        <p><strong>Status:</strong> Sistema operativo ✅</p>
        """
        
        response = requests.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {RESEND_API_KEY}"},
            json={
                "from": EMAIL_FROM,
                "to": EMAIL_TO,
                "subject": subject,
                "html": html_content
            }
        )
        
        if response.status_code == 200:
            result = response.json()
            email_id = result.get("id", "N/A")
            print(f"✅ Email inviata con successo! ID: {email_id}")
            return True
        else:
            print(f"❌ Errore nell'invio email: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Errore: {e}")
        return False

def main():
    """Test principale"""
    print("🧪 Test Invio Email")
    print("=" * 30)
    
    # Test con prezzo minimo
    success = send_test_email("€1.06")
    
    if success:
        print("\n✅ Test completato con successo!")
        print("📧 Controlla la tua email: vitologiuseppe17@gmail.com")
    else:
        print("\n❌ Test fallito!")
    
    print("=" * 30)

if __name__ == "__main__":
    main() 