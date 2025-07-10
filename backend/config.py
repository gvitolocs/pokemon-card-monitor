import os
from typing import Optional

class Settings:
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./data/cards.db")
    
    # CardTrader API
    CARDTRADER_API_KEY: str = os.getenv("CARDTRADER_API_KEY", "")
    CARDTRADER_BASE_URL: str = os.getenv("CARDTRADER_BASE_URL", "https://api.cardtrader.com/api/v2")
    
    # Resend Email Settings
    RESEND_API_KEY: str = os.getenv("RESEND_API_KEY", "***REMOVED***")
    EMAIL_FROM: str = os.getenv("EMAIL_FROM", "onboarding@resend.dev")
    EMAIL_TO: str = os.getenv("EMAIL_TO", "vitologiuseppe17@gmail.com")
    
    # Monitoring
    CHECK_INTERVAL_MINUTES: int = 60  # Controlla prezzi ogni 60 minuti (1 ora)
    PRICE_THRESHOLD_PERCENT: float = 5.0  # Notifica se prezzo scende del 5%
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "logs/monitor.log")

settings = Settings() 