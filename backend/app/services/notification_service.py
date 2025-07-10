import logging
import resend
from config import settings

logger = logging.getLogger(__name__)

class NotificationService:
    def __init__(self):
        self.resend_api_key = settings.RESEND_API_KEY
        self.email_from = settings.EMAIL_FROM
        self.email_to = settings.EMAIL_TO
        
        # Configura Resend
        resend.api_key = self.resend_api_key
        logger.info("Resend configurato correttamente")

    def send_monitoring_started(self):
        """Invia notifica di avvio del monitoraggio"""
        try:
            from config import settings
            
            logger.info("Preparando email di avvio...")
            logger.info(f"Email FROM: {self.email_from}")
            logger.info(f"Email TO: {self.email_to}")
            logger.info(f"Intervallo controllo: {settings.CHECK_INTERVAL_MINUTES} minuti")
            
            subject = "🚀 Pokemon Card Monitor - Avviato"
            html_content = f"""
            <h2>Pokemon Card Monitor</h2>
            <p>Il sistema di monitoraggio è stato avviato con successo!</p>
            <ul>
                <li>✅ Monitoraggio attivo per blueprint IDs: 275762, 316749</li>
                <li>✅ Controllo ogni {settings.CHECK_INTERVAL_MINUTES} minuti</li>
                <li>✅ Soglia prezzo: 1.00€</li>
                <li>✅ Solo offerte CardTrader Zero</li>
                <li>✅ Condizioni: SP (Slightly Played) o NM (Near Mint)</li>
                <li>✅ Lingua: qualsiasi</li>
                <li>✅ Acquisto automatico: ABILITATO</li>
                <li>✅ Spedizione: CardTrader Zero (magazzino)</li>
            </ul>
            <p>Riceverai notifiche quando troverà offerte o completerà acquisti.</p>
            """
            
            logger.info("Invio email tramite Resend...")
            response = resend.Emails.send({
                "from": self.email_from,
                "to": self.email_to,
                "subject": subject,
                "html": html_content
            })
            
            logger.info(f"Email inviata con successo: {response['id']}")
            return True
            
        except Exception as e:
            logger.error(f"Errore nell'invio dell'email: {e}")
            return False

    def send_price_alert(self, blueprint_id, offers):
        """Invia notifica di offerte trovate (senza acquisto automatico)"""
        try:
            subject = f"💰 Offerta trovata! Blueprint {blueprint_id}"
            
            offers_html = ""
            for offer in offers:
                price = offer.get("price", "N/A")
                seller = offer.get("user", {}).get("username", "Unknown")
                condition = offer.get("condition", "N/A")
                language = offer.get("language", "N/A")
                offers_html += f"<li>Prezzo: {price}€ - Venditore: {seller} - Condizione: {condition} - Lingua: {language}</li>"
            
            html_content = f"""
            <h2>🎯 Offerta CardTrader Zero trovata!</h2>
            <p><strong>Blueprint ID:</strong> {blueprint_id}</p>
            <p><strong>Filtri applicati:</strong> SP/NM, sotto 1€, CardTrader Zero</p>
            <p><strong>Offerte trovate:</strong></p>
            <ul>{offers_html}</ul>
            <p>Vai su CardTrader per acquistare manualmente.</p>
            """
            
            response = resend.Emails.send({
                "from": self.email_from,
                "to": self.email_to,
                "subject": subject,
                "html": html_content
            })
            
            logger.info(f"Notifica offerta inviata: {response['id']}")
            return True
            
        except Exception as e:
            logger.error(f"Errore nell'invio della notifica offerta: {e}")
            return False

    def send_purchase_notification(self, blueprint_id, price, seller, order_id, product_id):
        """Invia notifica di acquisto completato"""
        try:
            subject = f"✅ ACQUISTO COMPLETATO! Blueprint {blueprint_id}"
            
            html_content = f"""
            <h2>🎉 Acquisto Automatico Completato!</h2>
            <p><strong>Blueprint ID:</strong> {blueprint_id}</p>
            <p><strong>Prezzo:</strong> {price}€</p>
            <p><strong>Venditore:</strong> {seller}</p>
            <p><strong>Order ID:</strong> {order_id}</p>
            <p><strong>Product ID:</strong> {product_id}</p>
            <p><strong>Filtri applicati:</strong> SP/NM, sotto 1€, CardTrader Zero</p>
            <p>La carta è stata acquistata automaticamente e verrà inviata al magazzino CardTrader Zero!</p>
            <p>Controlla il tuo account CardTrader per gestire la spedizione quando vuoi.</p>
            """
            
            response = resend.Emails.send({
                "from": self.email_from,
                "to": self.email_to,
                "subject": subject,
                "html": html_content
            })
            
            logger.info(f"Notifica acquisto inviata: {response['id']}")
            return True
            
        except Exception as e:
            logger.error(f"Errore nell'invio della notifica acquisto: {e}")
            return False

    def send_purchase_error_notification(self, blueprint_id, price, seller, error):
        """Invia notifica di errore nell'acquisto"""
        try:
            subject = f"❌ ERRORE ACQUISTO! Blueprint {blueprint_id}"
            
            html_content = f"""
            <h2>⚠️ Errore nell'Acquisto Automatico</h2>
            <p><strong>Blueprint ID:</strong> {blueprint_id}</p>
            <p><strong>Prezzo:</strong> {price}€</p>
            <p><strong>Venditore:</strong> {seller}</p>
            <p><strong>Errore:</strong> {error}</p>
            <p>L'acquisto automatico è fallito. Controlla manualmente su CardTrader.</p>
            """
            
            response = resend.Emails.send({
                "from": self.email_from,
                "to": self.email_to,
                "subject": subject,
                "html": html_content
            })
            
            logger.info(f"Notifica errore acquisto inviata: {response['id']}")
            return True
            
        except Exception as e:
            logger.error(f"Errore nell'invio della notifica errore: {e}")
            return False 