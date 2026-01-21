"""Flask application factory."""
from flask import Flask
from config import Config
from models import init_db


def create_app(config_class=Config):
    """Create and configure Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize database
    init_db(config_class.SQLALCHEMY_DATABASE_URI)
    
    # Register blueprints
    from routes import main_bp, api_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix='/api')
    
    return app
