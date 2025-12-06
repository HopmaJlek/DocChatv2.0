from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def init_db(app):
    """Инициализация базы данных"""
    with app.app_context():
        db.create_all()