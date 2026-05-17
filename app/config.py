from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    DATABASE_URL: str
    JWT_KEY: str
    JWT_ISSUER: str
    JWT_AUDIENCE: str
    JWT_EXPIRE_HOURS: int = 1

    SMTP_SERVER: str
    SMTP_PORT: int
    SENDER_EMAIL: str
    SENDER_NAME: str
    SMTP_USERNAME: str
    SMTP_PASSWORD: str

    ALLOWED_ORIGINS: str = "http://localhost:4200"


settings = Settings()
