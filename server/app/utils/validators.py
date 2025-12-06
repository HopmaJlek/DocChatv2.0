import re
import logging

logger = logging.getLogger(__name__)

def validate_document_data(title, description=None):
    """Валидация данных документа"""
    if not title or not title.strip():
        return "Заголовок документа не может быть пустым"
    
    if len(title.strip()) > 200:
        return "Заголовок документа слишком длинный (максимум 200 символов)"
    
    if description and len(description) > 1000:
        return "Описание слишком длинное (максимум 1000 символов)"
    
    return None

def validate_user_data(username, password, email=None):
    """Валидация данных пользователя"""
    if not username or not username.strip():
        return "Имя пользователя не может быть пустым"
    
    if len(username.strip()) < 3:
        return "Имя пользователя должно содержать минимум 3 символа"
    
    if len(username.strip()) > 50:
        return "Имя пользователя слишком длинное (максимум 50 символов)"
    
    if not password:
        return "Пароль не может быть пустым"
    
    if len(password) < 6:
        return "Пароль должен содержать минимум 6 символов"
    
    if email:
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            return "Неверный формат email"
    
    return None

def validate_comment_data(content):
    """Валидация комментария"""
    if not content or not content.strip():
        return "Комментарий не может быть пустым"
    
    if len(content.strip()) > 1000:
        return "Комментарий слишком длинный (максимум 1000 символов)"
    
    return None