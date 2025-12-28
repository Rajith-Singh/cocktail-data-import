# config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Database configuration
    DB_HOST = os.getenv('DB_HOST', '185.187.241.1')
    DB_USER = os.getenv('DB_USER', 'u974801020_cocktailadmin')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'error404@PHP')
    DB_NAME = os.getenv('DB_NAME', 'u974801020_cocktaildb')
    
    # Flask configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-here')
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'csv'}