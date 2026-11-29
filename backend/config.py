import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "pricepulse-secret-key-change-in-production")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "pricepulse-jwt-secret-change-in-production")
    JWT_ACCESS_TOKEN_EXPIRES = 86400  # 24 hours in seconds

    DATABASE_PATH = os.path.join(BASE_DIR, "database", "pricepulse.db")
    MODEL_PATH = os.path.join(BASE_DIR, "..", "models", "pricing_model.pkl")
    SCALER_PATH = os.path.join(BASE_DIR, "..", "models", "scaler.pkl")

    CORS_ORIGINS = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]

    DEBUG = os.environ.get("FLASK_DEBUG", "true").lower() == "true"


class ProductionConfig(Config):
    DEBUG = False
    SECRET_KEY = os.environ.get("SECRET_KEY", Config.SECRET_KEY)
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", Config.JWT_SECRET_KEY)


class DevelopmentConfig(Config):
    DEBUG = True


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
