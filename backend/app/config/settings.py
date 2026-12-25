from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "FaceAttend API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    API_PREFIX: str = "/api"
    DATABASE_URL: str
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    FACE_ENCRYPTION_KEY: str
    FACE_STORAGE_DIR: str = "storage/face_samples"
    FACE_MODEL_NAME: str = "face_recognition"
    FACE_MODEL_VERSION: str = "1.0"
    FACE_CONSENT_VERSION: str = "1.0"
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()


