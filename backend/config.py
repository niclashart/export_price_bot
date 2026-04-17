import os
from pathlib import Path


class Settings:
    INVENTORY_DB_URL: str = os.getenv("INVENTORY_DB_URL", "sqlite:///./inventory.db")
    LOCAL_DB_URL: str = os.getenv("LOCAL_DB_URL", "sqlite:///./local.db")
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    TELEGRAM_WEBHOOK_URL: str | None = os.getenv("TELEGRAM_WEBHOOK_URL")
    CORS_ORIGINS: list[str] = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
    UPLOAD_DIR: Path = Path(os.getenv("UPLOAD_DIR", "./uploads"))
    MAX_UPLOAD_SIZE_MB: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "10"))

    def __init__(self):
        self.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


settings = Settings()
