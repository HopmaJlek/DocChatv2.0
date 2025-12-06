from flask import Flask
from flask_socketio import SocketIO
from flask_bcrypt import Bcrypt
from .config import Config
from .database import db, init_db
from .utils.encryption import token_manager  # Добавьте этот импорт

socketio = SocketIO(cors_allowed_origins="*")
bcrypt = Bcrypt()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Инициализация расширений
    socketio.init_app(app)
    bcrypt.init_app(app)
    db.init_app(app)
    
    # Регистрация API endpoints
    from .api.auth_api import auth_bp
    from .api.document_api import document_bp
    from .api.chat_api import chat_bp
    from .api.user_api import user_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(document_bp, url_prefix='/api/documents')
    app.register_blueprint(chat_bp, url_prefix='/api/chat')
    app.register_blueprint(user_bp, url_prefix='/api/users')
    
    # WebSocket handlers
    from .api.websocket_handler import register_websocket_handlers
    register_websocket_handlers(socketio)
    
    return app