from fastapi import APIRouter
from app.services.monitor_service import MonitorService
from app.services.notification_service import NotificationService

router = APIRouter()
monitor_service = MonitorService()
notification_service = NotificationService()

@router.post("/monitor/check-prices")
def check_prices():
    monitor_service.check_card_prices()
    return {"message": "Controllo prezzi completato"}

@router.post("/notifications/test")
def send_test_notification():
    notification_service.send_monitoring_started()
    return {"message": "Notifica di test inviata"} 