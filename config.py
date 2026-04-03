import os
from dotenv import load_dotenv

# Load all variables from .env file
load_dotenv()

class Config:
    # Database connection
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT secret key for signing tokens
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")