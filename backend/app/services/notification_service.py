import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
import sys
import os

# Aggiungi il path del backend al sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config import settings

logger = logging.getLogger(__name__)

class NotificationService:
    def __init__(self):
        self.telegram_token = settings.TELEGRAM_BOT_TOKEN
        self.telegram_chat_id = settings.TELEGRAM_CHAT_ID
        
        # Email settings
        self.smtp_server = settings.EMAIL_SMTP_SERVER
        self.smtp_port = settings.EMAIL_SMTP_PORT
        self.email_user = settings.EMAIL_USER
        self.email_password = settings.EMAIL_PASSWORD
        self.email_recipient = settings.EMAIL_RECIPIENT
    
    def send_telegram_message(self, message: str) -> bool:
        """Invia un messaggio su Telegram"""
        if not self.telegram_token or not self.telegram_chat_id:
            logger.warning("Token Telegram o Chat ID non configurati")
            return False
        
        try:
            import requests
            
            url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
            data = {
                "chat_id": self.telegram_chat_id,
                "text": message,
                "parse_mode": "HTML"
            }
            
            response = requests.post(url, data=data)
            response.raise_for_status()
            
            logger.info("Messaggio Telegram inviato con successo")
            return True
            
        except Exception as e:
            logger.error(f"Errore nell'invio messaggio Telegram: {e}")
            return False
    
    def send_email(self, subject: str, message: str) -> bool:
        """Invia un'email"""
        if not all([self.email_user, self.email_password, self.email_recipient]):
            logger.warning("Configurazione email incompleta")
            return False
        
        try:
            # Crea il messaggio
            msg = MIMEMultipart()
            msg['From'] = self.email_user
            msg['To'] = self.email_recipient
            msg['Subject'] = subject
            
            # Aggiungi il corpo del messaggio
            msg.attach(MIMEText(message, 'html'))
            
            # Invia l'email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email_user, self.email_password)
            
            text = msg.as_string()
            server.sendmail(self.email_user, self.email_recipient, text)
            server.quit()
            
            logger.info("Email inviata con successo")
            return True
            
        except Exception as e:
            logger.error(f"Errore nell'invio email: {e}")
            return False
    
    def send_price_alert(self, card_name: str, old_price: float, new_price: float, 
                        set_name: str = "", percentage_change: float = 0) -> None:
        """Invia un alert per cambio prezzo"""
        subject = f"🚨 Alert Prezzo: {card_name}"
        
        message = f"""
        <h2>🚨 Alert Prezzo Carta Pokémon</h2>
        <p><strong>Carta:</strong> {card_name}</p>
        <p><strong>Set:</strong> {set_name}</p>
        <p><strong>Prezzo Precedente:</strong> €{old_price:.2f}</p>
        <p><strong>Prezzo Attuale:</strong> €{new_price:.2f}</p>
        <p><strong>Variazione:</strong> {percentage_change:+.1f}%</p>
        <p><strong>Risparmio:</strong> €{old_price - new_price:.2f}</p>
        """
        
        # Invia su Telegram
        telegram_message = f"""
🚨 <b>Alert Prezzo Carta Pokémon</b>

📋 <b>Carta:</b> {card_name}
🎴 <b>Set:</b> {set_name}
💰 <b>Prezzo Precedente:</b> €{old_price:.2f}
💵 <b>Prezzo Attuale:</b> €{new_price:.2f}
📈 <b>Variazione:</b> {percentage_change:+.1f}%
💸 <b>Risparmio:</b> €{old_price - new_price:.2f}
        """
        
        self.send_telegram_message(telegram_message)
        self.send_email(subject, message)
    
    def send_monitoring_started(self) -> None:
        """Notifica che il monitoraggio è iniziato"""
        message = "🟢 <b>Pokemon Card Monitor</b>\n\nIl monitoraggio prezzi è attivo! 🎯"
        self.send_telegram_message(message)
    
    def send_monitoring_error(self, error: str) -> None:
        """Notifica un errore nel monitoraggio"""
        message = f"🔴 <b>Errore Monitoraggio</b>\n\n{error}"
        self.send_telegram_message(message) 