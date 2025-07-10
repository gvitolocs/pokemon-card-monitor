from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import sys
import os

# Aggiungi il path del backend al sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from app.models.database import get_db
from app.models.card import Card
from app.services.monitor_service import MonitorService
from app.services.cardtrader_service import CardTraderService

router = APIRouter()
monitor_service = MonitorService()
cardtrader_service = CardTraderService()

# Routes
@router.get("/", response_model=Dict[str, Any])
async def root():
    """Endpoint di benvenuto"""
    return {
        "message": "Pokemon Card Monitor API",
        "version": "1.0.0",
        "status": "active"
    }

@router.get("/cards", response_model=List[Dict[str, Any]])
async def get_cards(db: Session = Depends(get_db)):
    """Ottiene tutte le carte monitorate"""
    cards = db.query(Card).all()
    return [
        {
            "id": card.id,
            "cardtrader_id": card.cardtrader_id,
            "name": card.name,
            "set_name": card.set_name,
            "rarity": card.rarity,
            "condition": card.condition,
            "language": card.language,
            "current_price": card.current_price,
            "min_price": card.min_price,
            "max_price": card.max_price,
            "is_monitored": bool(card.is_monitored),
            "price_threshold": card.price_threshold
        }
        for card in cards
    ]

@router.get("/cards/monitored", response_model=List[Dict[str, Any]])
async def get_monitored_cards(db: Session = Depends(get_db)):
    """Ottiene solo le carte attualmente monitorate"""
    cards = db.query(Card).filter(Card.is_monitored.is_(True)).all()
    return [
        {
            "id": card.id,
            "cardtrader_id": card.cardtrader_id,
            "name": card.name,
            "set_name": card.set_name,
            "rarity": card.rarity,
            "condition": card.condition,
            "language": card.language,
            "current_price": card.current_price,
            "min_price": card.min_price,
            "max_price": card.max_price,
            "is_monitored": bool(card.is_monitored),
            "price_threshold": card.price_threshold
        }
        for card in cards
    ]

@router.post("/cards", response_model=Dict[str, Any])
async def add_card(card_data: Dict[str, Any], db: Session = Depends(get_db)):
    """Aggiunge una carta al monitoraggio"""
    success = monitor_service.add_card_to_monitor(
        cardtrader_id=card_data.get("cardtrader_id"),
        name=card_data.get("name"),
        set_name=card_data.get("set_name"),
        rarity=card_data.get("rarity", ""),
        condition=card_data.get("condition", "NM"),
        language=card_data.get("language", "English"),
        price_threshold=card_data.get("price_threshold", 5.0)
    )
    
    if not success:
        raise HTTPException(status_code=400, detail="Impossibile aggiungere la carta")
    
    # Restituisci la carta appena creata
    card = db.query(Card).filter(Card.cardtrader_id == card_data.get("cardtrader_id")).first()
    return {
        "id": card.id,
        "cardtrader_id": card.cardtrader_id,
        "name": card.name,
        "set_name": card.set_name,
        "rarity": card.rarity,
        "condition": card.condition,
        "language": card.language,
        "current_price": card.current_price,
        "min_price": card.min_price,
        "max_price": card.max_price,
        "is_monitored": bool(card.is_monitored),
        "price_threshold": card.price_threshold
    }

@router.delete("/cards/{card_id}")
async def remove_card(card_id: int, db: Session = Depends(get_db)):
    """Rimuove una carta dal monitoraggio"""
    success = monitor_service.remove_card_from_monitor(card_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Carta non trovata")
    
    return {"message": "Carta rimossa con successo"}

@router.post("/cards/{card_id}/toggle")
async def toggle_monitoring(card_id: int, db: Session = Depends(get_db)):
    """Attiva/disattiva il monitoraggio di una carta"""
    card = db.query(Card).filter(Card.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Carta non trovata")
    
    # Toggle del monitoraggio
    current_status = bool(card.is_monitored)
    card.is_monitored = not current_status
    db.commit()
    
    status = "attivato" if bool(card.is_monitored) else "disattivato"
    return {"message": f"Monitoraggio {status} per {card.name}"}

@router.get("/search")
async def search_cards(query: str, limit: int = 10):
    """Cerca carte su CardTrader"""
    cards = cardtrader_service.search_cards(query, limit)
    return {"cards": cards}

@router.post("/check-prices")
async def check_prices():
    """Avvia un controllo manuale dei prezzi"""
    try:
        result = monitor_service.check_card_prices()
        return {
            "message": "Controllo prezzi completato",
            "cards_checked": result.get("cards_checked", 0),
            "offers_found": result.get("offers_found", 0),
            "notifications_sent": result.get("notifications_sent", 0)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Errore nel controllo prezzi: {str(e)}")

@router.post("/notifications/test")
async def test_notifications():
    """Test invio notifiche email con Resend"""
    try:
        from app.services.notification_service import NotificationService
        notification_service = NotificationService()
        
        # Test Email con Resend
        email_result = "N/A"
        if notification_service.resend_api_key and notification_service.email_to:
            try:
                notification_service.send_email(
                    "🧪 Test Sistema Monitoraggio Pokemon Card Monitor",
                    """
                    <h2>🧪 Test Sistema Monitoraggio</h2>
                    <p>Il sistema Pokemon Card Monitor è attivo e funzionante!</p>
                    <p><strong>Funzionalità:</strong></p>
                    <ul>
                        <li>✅ Monitoraggio automatico ogni ora</li>
                        <li>✅ Solo inserzioni CardTrader Zero</li>
                        <li>✅ Notifiche email per prezzi ≤€1.00</li>
                        <li>✅ Uptime 24/7 con UptimeRobot</li>
                        <li>✅ Email via Resend (gratuito)</li>
                    </ul>
                    <p><em>Test completato con successo!</em></p>
                    """
                )
                email_result = "OK"
            except Exception as e:
                email_result = f"Errore: {str(e)}"
        else:
            email_result = "Configurazione Resend mancante"
        
        return {
            "message": "Test notifiche email completato",
            "email": email_result,
            "note": "Sistema configurato con Resend (gratuito)"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Errore nel test notifiche: {str(e)}")

@router.get("/health")
async def health_check():
    """Controllo dello stato del servizio"""
    return {
        "status": "healthy",
        "timestamp": "2024-01-01T00:00:00Z",
        "service": "pokemon-card-monitor"
    } 