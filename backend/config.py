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
    
    # Telegram
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_CHAT_ID: str = ""
    
    # Email
    EMAIL_SMTP_SERVER: str = "smtp.gmail.com"
    EMAIL_SMTP_PORT: int = 587
    EMAIL_USER: str = ""
    EMAIL_PASSWORD: str = ""
    EMAIL_RECIPIENT: str = ""
    
    # Monitoring
    CHECK_INTERVAL_MINUTES: int = 30  # Controlla prezzi ogni 30 minuti
    PRICE_THRESHOLD_PERCENT: float = 5.0  # Notifica se prezzo scende del 5%
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/monitor.log"
    
    class Config:
        env_file = ".env"

settings = Settings() 