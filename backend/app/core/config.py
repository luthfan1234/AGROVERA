import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME: str = "Plant Classification API"
    PROJECT_VERSION: str = "1.0.0"

    # Database
    MYSQL_USER: str = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD: str = os.getenv("MYSQL_PASSWORD", "")  # kosong
    MYSQL_HOST: str = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_DB: str = os.getenv("MYSQL_DB", "plantdb")

    # JWT
    SECRET_KEY: str = os.getenv("SECRET_KEY", "supersecretkey")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

settings = Settings()
