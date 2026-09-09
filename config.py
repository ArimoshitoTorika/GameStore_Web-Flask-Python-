from datetime import timedelta
import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "torika_game_store_admin_secret_key_2026")
    PERMANENT_SESSION_LIFETIME = timedelta(days=1)
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URI", "sqlite:///mydb.sqlite3")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
