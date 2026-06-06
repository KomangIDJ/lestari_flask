import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv(override=True)


@dataclass(frozen=True)
class BaseConfig:
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-me-in-production")
    APP_NAME: str = os.getenv("APP_NAME", "Lestari Flask")
    DB_CONNECTION: str = os.getenv("DB_CONNECTION", "mysql")
    DB_HOST: str = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_DATABASE: str = os.getenv("DB_DATABASE", "database_erp")
    DB_USERNAME: str = os.getenv("DB_USERNAME", "laravel")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "damedane098")
    DB_SOCKET: str = os.getenv("DB_SOCKET", "")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")
    TEMPLATES_AUTO_RELOAD: bool = True


@dataclass(frozen=True)
class DevelopmentConfig(BaseConfig):
    DEBUG: bool = True


@dataclass(frozen=True)
class ProductionConfig(BaseConfig):
    DEBUG: bool = False


def get_config(name: str | None = None):
    config_map = {
        "development": DevelopmentConfig,
        "production": ProductionConfig,
    }
    return config_map.get((name or os.getenv("FLASK_ENV", "development")).lower(), DevelopmentConfig)
