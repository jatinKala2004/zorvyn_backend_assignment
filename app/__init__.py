from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from config import Config

# Initialize extensions (without app for now)
db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    
    # Load config
    app.config.from_object(Config)

    # Connect extensions to app
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    # Register route blueprints
    from app.routes.auth import auth_bp
    from app.routes.users import users_bp
    from app.routes.financial import financial_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(users_bp, url_prefix="/users")
    app.register_blueprint(financial_bp, url_prefix="/financial")

    return app