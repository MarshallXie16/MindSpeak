import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

# backend/ directory (parent of config/)
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

DEFAULT_CORS_ORIGINS = 'http://localhost:3000,http://localhost:3001,http://127.0.0.1:3000,http://127.0.0.1:3001'


def _resolve_upload_folder(path):
    """Absolute upload dir; relative values are resolved against backend/."""
    return path if os.path.isabs(path) else os.path.join(BASE_DIR, path)


class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    # SQLAlchemy 2 rejects the legacy postgres:// scheme some hosts still emit
    SQLALCHEMY_DATABASE_URI = (os.environ.get('DATABASE_URL') or 'sqlite:///mindspeak.db').replace('postgres://', 'postgresql://', 1)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT settings
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'dev-jwt-secret'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(seconds=int(os.environ.get('JWT_ACCESS_TOKEN_EXPIRES', 86400)))
    JWT_ALGORITHM = 'HS256'
    
    # Frontend origin(s) allowed by CORS. FRONTEND_URL is the deployed frontend
    # (e.g. https://mindspeak.vercel.app); CORS_ORIGINS is a comma-separated list
    # that overrides the localhost defaults. Both may be set; they are merged.
    FRONTEND_URL = os.environ.get('FRONTEND_URL', 'http://localhost:3000')
    CORS_ORIGINS = [
        o.strip().rstrip('/')
        for o in ','.join([
            os.environ.get('CORS_ORIGINS') or DEFAULT_CORS_ORIGINS,
            os.environ.get('FRONTEND_URL', ''),
        ]).split(',')
        if o.strip()
    ]

    # File upload settings. In production point UPLOAD_FOLDER at a mounted
    # volume (e.g. /data/uploads on Railway) so audio survives redeploys.
    UPLOAD_FOLDER = _resolve_upload_folder(os.environ.get('UPLOAD_FOLDER', 'uploads'))
    MAX_CONTENT_LENGTH = int(os.environ.get('MAX_CONTENT_LENGTH', 10 * 1024 * 1024))  # 10MB
    ALLOWED_AUDIO_EXTENSIONS = {'wav', 'mp3', 'webm', 'm4a', 'ogg'}
    
    # API Keys (to be configured)
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
    ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY')

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SQLALCHEMY_ECHO = True

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SQLALCHEMY_ECHO = False

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}