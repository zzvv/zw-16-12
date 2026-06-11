import os
from typing import Optional

class Settings:
    PROJECT_NAME: str = "智能仓储 WMS"
    VERSION: str = "1.0.0"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "wms-secret-key-2024-change-in-prod")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://wms_user:wms_pass@localhost/wms_db?charset=utf8mb4"
    )

settings = Settings()
