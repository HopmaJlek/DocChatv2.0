from ..models.user import User
from ..database import db
from ..utils.encryption import generate_token, verify_token  # Импортируйте отсюда
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class AuthService:
    @staticmethod
    def register_user(username, password, full_name=None, email=None, role='user', department_name=None):
        """Регистрация нового пользователя"""
        try:
            # Проверка существования пользователя
            existing_user = User.query.filter_by(username=username).first()
            if existing_user:
                return None, "Пользователь с таким логином уже существует"
            
            # Создание пользователя
            user = User(
                username=username,
                full_name=full_name,
                email=email,
                role=role
            )
            user.set_password(password)
            
            # Назначение отдела
            if department_name:
                from ..models.department import Department
                department = Department.query.filter_by(name=department_name).first()
                if department:
                    user.department = department
            
            db.session.add(user)
            db.session.commit()
            
            logger.info(f"User registered: {username} (ID: {user.id})")
            return user, None
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Registration failed: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def authenticate_user(username, password):
        """Аутентификация пользователя"""
        try:
            user = User.query.filter_by(username=username).first()
            if not user:
                return None, "Пользователь не найден"
            
            if not user.check_password(password):
                return None, "Неверный пароль"
            
            if not user.is_active:
                return None, "Пользователь деактивирован"
            
            # Обновляем время последнего входа
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            token = generate_token(user.id, user.role)
            
            logger.info(f"User authenticated: {username}")
            return {
                'user': user.to_dict(),
                'token': token
            }, None
            
        except Exception as e:
            logger.error(f"Authentication failed: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def get_user_by_id(user_id):
        """Получение пользователя по ID"""
        try:
            user = User.query.get(user_id)
            return user, None
        except Exception as e:
            logger.error(f"Failed to get user: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def verify_token(token):
        """Верификация токена"""
        return verify_token(token)