import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite:///./data/cards.db"
    
    # CardTrader API
    CARDTRADER_API_KEY: str = ""
    CARDTRADER_BASE_URL: str = "https://api.cardtrader.com/api/v2"
    
    # Resend Email Settings
    RESEND_API_KEY: str = "***REMOVED***"
    EMAIL_FROM: str = "onboarding@resend.dev"
    EMAIL_TO: str = "vitologiuseppe17@gmail.com"
    
    # Monitoring
    CHECK_INTERVAL_MINUTES: int = 60  # Controlla prezzi ogni 60 minuti (1 ora)
    PRICE_THRESHOLD_PERCENT: float = 5.0  # Notifica se prezzo scende del 5%
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/monitor.log"
    
    class Config:
        env_file = ".env"

settings = Settings() 