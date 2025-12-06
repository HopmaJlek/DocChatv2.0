from ..models.user import User
from ..database import db
import logging

logger = logging.getLogger(__name__)

class UserService:
    @staticmethod
    def get_all_users():
        """Получить всех пользователей"""
        try:
            users = User.query.filter_by(is_active=True).all()
            return users, None
        except Exception as e:
            logger.error(f"Get all users failed: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def get_user_by_id(user_id):
        """Получить пользователя по ID"""
        try:
            user = User.query.get(user_id)
            if not user:
                return None, "Пользователь не найден"
            return user, None
        except Exception as e:
            logger.error(f"Get user by id failed: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def update_user_profile(user_id, data):
        """Обновить профиль пользователя"""
        try:
            user = User.query.get(user_id)
            if not user:
                return None, "Пользователь не найден"
            
            if 'full_name' in data:
                user.full_name = data['full_name']
            if 'email' in data:
                user.email = data['email']
            
            db.session.commit()
            return user, None
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Update user profile failed: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def get_online_users():
        """Получить список онлайн пользователей (заглушка)"""
        # Здесь нужно реализовать логику получения онлайн пользователей
        # Например, из WebSocket соединений или из кэша
        return []