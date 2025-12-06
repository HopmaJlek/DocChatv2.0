import jwt
import datetime
from ..config import Config
import logging

logger = logging.getLogger(__name__)

class TokenManager:
    def __init__(self, secret_key=None, algorithm='HS256'):
        self.secret_key = secret_key or Config.SECRET_KEY
        self.algorithm = algorithm
    
    def generate_token(self, user_id, role, expires_in=86400):  # 24 часа
        """Генерация JWT токена"""
        try:
            payload = {
                'user_id': user_id,
                'role': role,
                'exp': datetime.datetime.utcnow() + datetime.timedelta(seconds=expires_in),
                'iat': datetime.datetime.utcnow()
            }
            token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
            return token
        except Exception as e:
            logger.error(f"Token generation failed: {str(e)}")
            return None
    
    def verify_token(self, token):
        """Верификация JWT токена"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload.get('user_id')
        except jwt.ExpiredSignatureError:
            logger.warning("Token expired")
            return None
        except jwt.InvalidTokenError as e:
            logger.warning(f"Invalid token: {str(e)}")
            return None
    
    def decode_token(self, token):
        """Декодирование токена без проверки срока действия"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm], options={'verify_exp': False})
            return payload
        except jwt.InvalidTokenError as e:
            logger.warning(f"Token decode failed: {str(e)}")
            return None

# Создаем экземпляр для удобного использования
token_manager = TokenManager()

# Алиасы для совместимости
generate_token = token_manager.generate_token
verify_token = token_manager.verify_token
decode_token = token_manager.decode_token