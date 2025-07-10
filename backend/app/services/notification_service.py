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
            
            # Ottieni il prezzo minimo attuale
            try:
                from app.services.cardtrader_service import CardTraderService
                cardtrader = CardTraderService()
                
                min_prices = []
                for blueprint_id in [275762, 316749]:
                    try:
                        offers = cardtrader.get_marketplace_offers(blueprint_id)
                        if offers:
                            zero_offers = [offer for offer in offers if offer.get("user", {}).get("can_sell_via_hub")]
                            if zero_offers:
                                prices = [float(offer.get("price", 0)) for offer in zero_offers if offer.get("price")]
                                if prices:
                                    min_prices.append(min(prices))
                    except Exception as e:
                        logger.debug(f"Errore nel controllo prezzo per blueprint {blueprint_id}: {e}")
                
                current_min_price = f"€{min(min_prices):.2f}" if min_prices else "N/A"
            except Exception as e:
                logger.warning(f"Errore nel controllo prezzi per email avvio: {e}")
                current_min_price = "N/A"
            
            subject = f"🚀 Pokemon Card Monitor - Avviato - Prezzo min: {current_min_price}"
            html_content = f"""
            <h2>Pokemon Card Monitor</h2>
            <p>Il sistema di monitoraggio è stato avviato con successo!</p>
            <p><strong>💰 Prezzo minimo attuale:</strong> {current_min_price}</p>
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

    def send_price_report(self, results):
        """Invia report con i prezzi attuali delle carte"""
        try:
            from datetime import datetime
            
            # Calcola il prezzo minimo complessivo
            all_prices = []
            if results:
                for blueprint_id, data in results.items():
                    if data.get('offers'):
                        for offer in data['offers']:
                            price = offer.get('price')
                            if price and isinstance(price, (int, float)):
                                all_prices.append(float(price))
            
            min_price = f"€{min(all_prices):.2f}" if all_prices else "N/A"
            
            subject = f"📊 Report Prezzi Pokemon - {datetime.now().strftime('%Y-%m-%d %H:%M')} - Min: {min_price}"
            
            html_content = f"""
            <h2>📊 Report Prezzi Pokemon CardTrader Zero</h2>
            <p><strong>Data:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p><strong>💰 Prezzo minimo attuale:</strong> {min_price}</p>
            <p><strong>🎯 Soglia prezzo:</strong> 1.00€</p>
            <p><strong>🔍 Filtri:</strong> Solo CardTrader Zero, SP/NM, qualsiasi lingua</p>
            <hr>
            """
            
            if results:
                for blueprint_id, data in results.items():
                    html_content += f"""
                    <h3>🎴 Blueprint ID: {blueprint_id}</h3>
                    """
                    
                    if data.get('offers'):
                        offers = data['offers']
                        html_content += f"<p><strong>Offerte trovate:</strong> {len(offers)}</p>"
                        html_content += "<table border='1' style='border-collapse: collapse; width: 100%;'>"
                        html_content += "<tr><th>Prezzo</th><th>Venditore</th><th>Condizione</th><th>Lingua</th><th>Link</th></tr>"
                        
                        for offer in offers[:10]:  # Mostra solo le prime 10 offerte
                            price = offer.get('price', 'N/A')
                            seller = offer.get('user', {}).get('username', 'N/A')
                            condition = offer.get('condition', 'N/A')
                            language = offer.get('language', 'N/A')
                            product_id = offer.get('id', 'N/A')
                            
                            html_content += f"""
                            <tr>
                                <td>{price}€</td>
                                <td>{seller}</td>
                                <td>{condition}</td>
                                <td>{language}</td>
                                <td><a href="https://www.cardtrader.com/marketplace/products/{product_id}">Link</a></td>
                            </tr>
                            """
                        html_content += "</table>"
                    else:
                        html_content += "<p>❌ Nessuna offerta CardTrader Zero trovata</p>"
                    
                    html_content += "<hr>"
            else:
                html_content += "<p>❌ Nessun risultato disponibile</p>"
            
            html_content += """
            <p><small>Questo report è generato automaticamente dal sistema di monitoraggio Pokemon Card.</small></p>
            """
            
            response = resend.Emails.send({
                "from": self.email_from,
                "to": self.email_to,
                "subject": subject,
                "html": html_content
            })
            
            logger.info(f"Report prezzi inviato: {response['id']}")
            return True
            
        except Exception as e:
            logger.error(f"Errore nell'invio del report prezzi: {e}")
            return False 