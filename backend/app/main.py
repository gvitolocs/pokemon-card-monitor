import logging
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
import sys

# Aggiungi il path del backend al sys.path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from config import settings
from app.api.routes import router
from app.services.monitor_service import MonitorService
from app.services.notification_service import NotificationService

# Configurazione logging solo su console
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)

# Riduci il livello di log per uvicorn per evitare duplicati
logging.getLogger("uvicorn.error").setLevel(logging.WARNING)
logging.getLogger("uvicorn.access").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)

# Crea l'app FastAPI
app = FastAPI(
    title="Pokemon Card Monitor",
    description="API per monitorare i prezzi delle carte Pokémon su CardTrader",
    version="1.0.0"
)

# Configurazione CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In produzione, specifica i domini
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Includi le routes
app.include_router(router, prefix="/api/v1")

# Scheduler per il monitoraggio automatico
scheduler = BackgroundScheduler()
monitor_service = MonitorService()
notification_service = NotificationService()

def ensure_scheduler_running():
    """Assicura che lo scheduler sia sempre attivo"""
    try:
        if not scheduler.running:
            logger.info("Scheduler non attivo, riavvio...")
            scheduler.start()
            
            # Aggiungi il job per il controllo prezzi
            scheduler.add_job(
                func=monitor_service.check_card_prices,
                trigger=IntervalTrigger(minutes=settings.CHECK_INTERVAL_MINUTES),
                id="price_checker",
                name="Controllo prezzi carte",
                replace_existing=True
            )
            logger.info(f"Scheduler riavviato, controllo ogni {settings.CHECK_INTERVAL_MINUTES} minuti")
        else:
            logger.info("Scheduler già attivo")
    except Exception as e:
        logger.error(f"Errore nel riavvio dello scheduler: {e}")

@app.on_event("startup")
async def startup_event():
    """Evento di avvio dell'applicazione"""
    try:
        logger.info("=== AVVIO APPLICAZIONE ===")
        logger.info("Avvio scheduler...")
        
        # Avvia lo scheduler
        scheduler.start()
        
        # Aggiungi il job per il controllo prezzi
        scheduler.add_job(
            func=monitor_service.check_card_prices,
            trigger=IntervalTrigger(minutes=settings.CHECK_INTERVAL_MINUTES),
            id="price_checker",
            name="Controllo prezzi carte",
            replace_existing=True
        )
        
        logger.info("Scheduler avviato con successo")
        logger.info(f"Controllo prezzi programmato ogni {settings.CHECK_INTERVAL_MINUTES} minuti")
        
        # Invia email con prezzi attuali all'avvio
        logger.info("Invio email con prezzi attuali all'avvio...")
        try:
            results = monitor_service.check_card_prices()
            notification_service.send_price_report(results)
            logger.info("Email con prezzi inviata all'avvio")
        except Exception as e:
            logger.error(f"Errore nell'invio email prezzi all'avvio: {e}")
        
    except Exception as e:
        logger.error(f"Errore nell'avvio dell'applicazione: {e}")
        logger.exception("Dettagli errore:")

@app.on_event("shutdown")
async def shutdown_event():
    """Evento di chiusura dell'applicazione"""
    try:
        scheduler.shutdown()
        logger.info("Scheduler fermato")
    except Exception as e:
        logger.error(f"Errore nella chiusura dell'applicazione: {e}")

@app.get("/")
async def root():
    """Endpoint principale"""
    return {
        "message": "Pokemon Card Monitor",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }

@app.head("/")
async def root_head():
    """Health check endpoint per UptimeRobot (HEAD method)"""
    return {"status": "healthy"}

@app.get("/health")
async def health():
    """Health check endpoint"""
    # Assicura che lo scheduler sia attivo ad ogni health check
    ensure_scheduler_running()
    
    return {
        "status": "healthy",
        "scheduler_running": scheduler.running,
        "jobs_count": len(scheduler.get_jobs())
    }

@app.head("/health")
async def health_head():
    """Health check endpoint per UptimeRobot (HEAD method)"""
    return {"status": "healthy"}

@app.get("/api/v1/monitoring-status")
async def monitoring_status():
    """Endpoint per controllare lo stato del monitoraggio"""
    try:
        # Assicura che lo scheduler sia attivo
        ensure_scheduler_running()
        
        jobs = scheduler.get_jobs()
        job_info = []
        
        for job in jobs:
            job_info.append({
                "id": job.id,
                "name": job.name,
                "next_run": str(job.next_run_time) if job.next_run_time else "None",
                "trigger": str(job.trigger)
            })
        
        return {
            "status": "success",
            "scheduler_running": scheduler.running,
            "jobs_count": len(jobs),
            "jobs": job_info,
            "check_interval_minutes": settings.CHECK_INTERVAL_MINUTES
        }
        
    except Exception as e:
        logger.error(f"Errore nel controllo dello stato: {e}")
        return {"status": "error", "message": str(e)}

@app.post("/api/v1/test-email")
async def test_email():
    """Endpoint per testare l'invio email con prezzi attuali"""
    try:
        logger.info("Test invio email con prezzi attuali richiesto...")
        
        # Esegui un controllo prezzi e invia email con i risultati
        results = monitor_service.check_card_prices()
        
        # Invia email con i prezzi trovati
        success = notification_service.send_price_report(results)
        
        if success:
            return {"status": "success", "message": "Email con prezzi attuali inviata"}
        else:
            return {"status": "error", "message": "Errore nell'invio email"}
    except Exception as e:
        logger.error(f"Errore nel test email: {e}")
        return {"status": "error", "message": str(e)}

@app.post("/api/v1/start-monitoring")
async def start_monitoring():
    """Endpoint per avviare manualmente il monitoraggio"""
    try:
        logger.info("Avvio manuale del monitoraggio...")
        
        # Avvia lo scheduler se non è già attivo
        if not scheduler.running:
            scheduler.start()
            logger.info("Scheduler avviato")
        
        # Aggiungi il job per il controllo prezzi
        scheduler.add_job(
            func=monitor_service.check_card_prices,
            trigger=IntervalTrigger(minutes=settings.CHECK_INTERVAL_MINUTES),
            id="price_checker",
            name="Controllo prezzi carte",
            replace_existing=True
        )
        
        logger.info(f"Controllo prezzi programmato ogni {settings.CHECK_INTERVAL_MINUTES} minuti")
        
        # Invia notifica di avvio
        notification_service.send_monitoring_started()
        
        return {
            "status": "success", 
            "message": "Monitoraggio avviato",
            "scheduler_running": scheduler.running,
            "jobs_count": len(scheduler.get_jobs())
        }
        
    except Exception as e:
        logger.error(f"Errore nell'avvio del monitoraggio: {e}")
        return {"status": "error", "message": str(e)}

@app.post("/api/v1/restart-monitoring")
async def restart_monitoring():
    """Endpoint per riavviare il monitoraggio"""
    try:
        logger.info("Riavvio del monitoraggio...")
        
        # Ferma lo scheduler se è attivo
        if scheduler.running:
            scheduler.shutdown()
            logger.info("Scheduler fermato")
        
        # Riavvia lo scheduler
        scheduler.start()
        logger.info("Scheduler riavviato")
        
        # Aggiungi il job per il controllo prezzi
        scheduler.add_job(
            func=monitor_service.check_card_prices,
            trigger=IntervalTrigger(minutes=settings.CHECK_INTERVAL_MINUTES),
            id="price_checker",
            name="Controllo prezzi carte",
            replace_existing=True
        )
        
        logger.info(f"Controllo prezzi riprogrammato ogni {settings.CHECK_INTERVAL_MINUTES} minuti")
        
        return {
            "status": "success", 
            "message": "Monitoraggio riavviato",
            "scheduler_running": scheduler.running,
            "jobs_count": len(scheduler.get_jobs())
        }
        
    except Exception as e:
        logger.error(f"Errore nel riavvio del monitoraggio: {e}")
        return {"status": "error", "message": str(e)}

@app.post("/api/v1/send-startup-email")
async def send_startup_email():
    """Endpoint per inviare email con prezzi all'avvio"""
    try:
        logger.info("Invio email con prezzi all'avvio richiesto...")
        
        # Esegui controllo prezzi
        results = monitor_service.check_card_prices()
        
        # Invia email con i prezzi
        success = notification_service.send_price_report(results)
        
        if success:
            return {
                "status": "success", 
                "message": "Email con prezzi inviata all'avvio",
                "results_count": len(results) if results else 0
            }
        else:
            return {"status": "error", "message": "Errore nell'invio email"}
        
    except Exception as e:
        logger.error(f"Errore nell'invio email all'avvio: {e}")
        return {"status": "error", "message": str(e)}

@app.get("/api/v1/keep-alive")
async def keep_alive():
    """Endpoint per mantenere il monitoraggio attivo"""
    try:
        logger.info("Keep-alive richiesto...")
        
        # Assicura che lo scheduler sia attivo
        ensure_scheduler_running()
        
        # Esegui un controllo prezzi immediato
        results = monitor_service.check_card_prices()
        
        return {
            "status": "success",
            "message": "Monitoraggio mantenuto attivo",
            "scheduler_running": scheduler.running,
            "jobs_count": len(scheduler.get_jobs()),
            "check_performed": True,
            "results_count": len(results) if results else 0
        }
        
    except Exception as e:
        logger.error(f"Errore nel keep-alive: {e}")
        return {"status": "error", "message": str(e)}

@app.head("/api/v1/keep-alive")
async def keep_alive_head():
    """Endpoint keep-alive per UptimeRobot (HEAD method)"""
    try:
        # Assicura che lo scheduler sia attivo
        ensure_scheduler_running()
        
        # Ottieni il prezzo minimo attuale (semplice controllo)
        try:
            from app.services.cardtrader_service import CardTraderService
            cardtrader = CardTraderService()
            
            min_prices = []
            for blueprint_id in [275762, 316749]:  # Blueprint IDs monitorati
                try:
                    offers = cardtrader.get_marketplace_offers(blueprint_id)
                    if offers:
                        # Filtra solo CardTrader Zero
                        zero_offers = [offer for offer in offers if offer.get("user", {}).get("can_sell_via_hub")]
                        if zero_offers:
                            # Trova il prezzo minimo
                            prices = [float(offer.get("price", 0)) for offer in zero_offers if offer.get("price")]
                            if prices:
                                min_prices.append(min(prices))
                except Exception as e:
                    logger.debug(f"Errore nel controllo prezzo per blueprint {blueprint_id}: {e}")
            
            if min_prices:
                overall_min = min(min_prices)
                return {
                    "status": "healthy",
                    "min_price": f"€{overall_min:.2f}",
                    "cards_checked": len([275762, 316749])
                }
            else:
                return {
                    "status": "healthy",
                    "min_price": "N/A",
                    "cards_checked": len([275762, 316749])
                }
        except Exception as price_error:
            logger.warning(f"Errore nel controllo prezzi per HEAD: {price_error}")
            return {"status": "healthy"}
        
    except Exception as e:
        logger.error(f"Errore nel keep-alive HEAD: {e}")
        return {"status": "error"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    ) 