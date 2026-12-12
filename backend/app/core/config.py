from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    PROJECT_NAME: str = "CampusFix"
    TAGLINE: str = "One Campus. One Platform. Smarter JNNCE."
    VERSION: str = "1.0.0"

    DATABASE_URL: str = "sqlite:///./campusfix.db"
    SECRET_KEY: str = "campusfix-jnnce-dev-secret-key-change-in-prod"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    INSTITUTION_NAME: str = "Jawaharlal Nehru New College of Engineering (JNNCE)"
    INSTITUTION_SHORT_NAME: str = "JNNCE"
    INSTITUTION_CITY: str = "Shivamogga, Karnataka, India"
    ALLOWED_EMAIL_DOMAIN: str = "jnnce.ac.in"

    GEMINI_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    GOOGLE_MAPS_API_KEY: Optional[str] = None
    FCM_SERVER_KEY: Optional[str] = None
    CLOUDINARY_URL: Optional[str] = None
    JAMS_BASE_URL: Optional[str] = None
    JAMS_API_KEY: Optional[str] = None
    SMTP_EMAIL: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None

    UPLOAD_DIR: str = "./uploads"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
