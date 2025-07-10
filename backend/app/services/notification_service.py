import logging
from typing import Optional
import sys
import os

# Aggiungi il path del backend al sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config import settings

logger = logging.getLogger(__name__)

class NotificationService:
    def __init__(self):
        self.resend_api_key = settings.RESEND_API_KEY
        self.email_from = settings.EMAIL_FROM
        self.email_to = settings.EMAIL_TO
        
        # Inizializza Resend
        if self.resend_api_key:
            try:
                import resend
                resend.api_key = self.resend_api_key
                self.resend = resend
                logger.info("Resend configurato correttamente")
            except Exception as e:
                logger.error(f"Errore nell'inizializzazione Resend: {e}")
                self.resend = None
        else:
            logger.warning("API Key Resend non configurata")
            self.resend = None
    
    def send_email(self, subject: str, message: str) -> bool:
        """Invia un'email usando Resend"""
        if not self.resend or not self.email_to:
            logger.warning("Resend non configurato o destinatario mancante")
            return False
        
        try:
            # Invia email con Resend
            response = self.resend.Emails.send({
                "from": self.email_from,
                "to": self.email_to,
                "subject": subject,
                "html": message
            })
            
            logger.info(f"Email inviata con successo: {response['id']}")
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
        
        self.send_email(subject, message)
    
    def send_monitoring_started(self) -> None:
        """Notifica che il monitoraggio è iniziato"""
        subject = "🟢 Pokemon Card Monitor - Avviato"
        message = """
        <h2>🟢 Pokemon Card Monitor</h2>
        <p>Il monitoraggio prezzi è attivo! 🎯</p>
        <p>Il sistema controllerà i prezzi delle carte ogni ora e ti invierà notifiche email per le offerte CardTrader Zero sotto soglia.</p>
        """
        self.send_email(subject, message)
    
    def send_monitoring_error(self, error: str) -> None:
        """Notifica un errore nel monitoraggio"""
        subject = "🔴 Errore Monitoraggio Pokemon Card Monitor"
        message = f"""
        <h2>🔴 Errore Monitoraggio</h2>
        <p><strong>Errore:</strong> {error}</p>
        <p>Il sistema ha riscontrato un problema durante il controllo dei prezzi.</p>
        """
        self.send_email(subject, message)
    
    def send_cardtrader_zero_alert(self, card_name: str, price: float, seller: str, 
                                  set_name: str = "", condition: str = "N/A", 
                                  language: str = "N/A", foil: bool = False, 
                                  graded: bool = False, product_id: str = "") -> None:
        """Invia un alert per offerta CardTrader Zero sotto soglia"""
        subject = f"🚚 OFFERTA CARDTRADER ZERO: {card_name} - €{price:.2f}"
        
        # Messaggio Email
        email_message = f"""
        <h2>🚚 Nuova Offerta CardTrader Zero!</h2>
        <p><strong>Carta:</strong> {card_name}</p>
        <p><strong>Set:</strong> {set_name}</p>
        <p><strong>Prezzo:</strong> €{price:.2f}</p>
        <p><strong>Venditore:</strong> {seller}</p>
        <p><strong>Condizione:</strong> {condition}</p>
        <p><strong>Lingua:</strong> {language}</p>
        <p><strong>Foil:</strong> {'Sì' if foil else 'No'}</p>
        <p><strong>Graded:</strong> {'Sì' if graded else 'No'}</p>
        <p><strong>Link diretto:</strong> <a href="https://www.cardtrader.com/marketplace/products/{product_id}">Vai all'inserzione</a></p>
        """
        
        self.send_email(subject, email_message) 