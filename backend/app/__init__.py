from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from config import config
from app.models import db

migrate = Migrate()
jwt = JWTManager()

def create_app(config_name='default'):
    """Application factory pattern"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": app.config['CORS_ORIGINS']}})
    
    # Register blueprints
    from app.routes import auth, entries, user, analytics, entities
    app.register_blueprint(auth.bp, url_prefix='/api/auth')
    app.register_blueprint(entries.bp, url_prefix='/api/entries')
    app.register_blueprint(user.bp, url_prefix='/api/user')
    app.register_blueprint(analytics.bp, url_prefix='/api/analytics')
    app.register_blueprint(entities.bp, url_prefix='/api/entities')
    
    # Create upload directory
    import os
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    return app