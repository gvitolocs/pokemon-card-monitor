import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # Database - usa percorso assoluto
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{os.path.join(os.path.dirname(__file__), 'data', 'cards.db')}")
    
    # CardTrader API
    CARDTRADER_API_KEY: str = os.getenv("CARDTRADER_API_KEY", "")
    CARDTRADER_BASE_URL: str = os.getenv("CARDTRADER_BASE_URL", "https://api.cardtrader.com/api/v2")
    
    # Resend Email Settings
    RESEND_API_KEY: str = os.getenv("RESEND_API_KEY", "***REMOVED***")
    EMAIL_FROM: str = os.getenv("EMAIL_FROM", "onboarding@resend.dev")
    EMAIL_TO: str = os.getenv("EMAIL_TO", "vitologiuseppe17@gmail.com")
    
    # Monitoring
    CHECK_INTERVAL_MINUTES: int = int(os.getenv("CHECK_INTERVAL_MINUTES", "60"))
    PRICE_THRESHOLD_PERCENT: float = float(os.getenv("PRICE_THRESHOLD_PERCENT", "5.0"))
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "logs/monitor.log")

settings = Settings() 