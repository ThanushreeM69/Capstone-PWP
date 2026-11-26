import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    # Replace this with a long random value before deploying publicly.
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-this-anvaya-secret")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{BASE_DIR / 'anvaya.db'}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
