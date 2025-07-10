import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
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
    
    # Auto-purchase settings
    AUTO_PURCHASE_ENABLED: bool = os.getenv("AUTO_PURCHASE_ENABLED", "true").lower() == "true"
    SHIPPING_ADDRESS: dict = {
        "name": os.getenv("SHIPPING_NAME", "Giuseppe Vitolo"),
        "address": os.getenv("SHIPPING_ADDRESS", ""),
        "city": os.getenv("SHIPPING_CITY", ""),
        "postal_code": os.getenv("SHIPPING_POSTAL_CODE", ""),
        "country": os.getenv("SHIPPING_COUNTRY", "IT")
    }
    
    # Logging solo su console
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

settings = Settings() 