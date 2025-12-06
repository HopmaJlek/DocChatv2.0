from flask import Blueprint, request, jsonify, send_file
from ..services.document_service import DocumentService
from ..services.auth_service import AuthService
from ..utils.validators import validate_document_data
from ..utils.encryption import verify_token  # Импортируйте verify_token
import base64
import os
import logging

# Создаем логгер для этого модуля
logger = logging.getLogger(__name__)

document_bp = Blueprint('document', __name__)

@document_bp.route('', methods=['POST'])
def create_document():
    """Создание документа"""
    try:
        # Проверка авторизации
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'Требуется авторизация'}), 401
        
        # Извлекаем токен из заголовка "Bearer {token}"
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            return jsonify({'error': 'Неверный формат заголовка Authorization'}), 401
        
        token = parts[1]
        user_id = verify_token(token)
        if not user_id:
            return jsonify({'error': 'Неверный или просроченный токен'}), 401
        
        # Получение данных
        title = request.form.get('title')
        description = request.form.get('description', '')
        content = request.form.get('content', '')
        
        # Валидация
        error = validate_document_data(title, description)
        if error:
            return jsonify({'error': error}), 400
        
        # Обработка файла
        file_data = None
        file_name = None
        if 'file' in request.files:
            file = request.files['file']
            if file.filename:
                file_data = file.read()
                file_name = file.filename
        
        # Создание документа
        document, error = DocumentService.create_document(
            title=title,
            description=description,
            content=content,
            creator_id=user_id,
            file_data=file_data,
            file_name=file_name
        )
        
        if error:
            return jsonify({'error': error}), 400
        
        return jsonify({
            'message': 'Документ создан',
            'document': document.to_dict()
        }), 201
        
    except Exception as e:
        logger.error(f"Create document error: {str(e)}")
        return jsonify({'error': 'Внутренняя ошибка сервера'}), 500

@document_bp.route('/<int:doc_id>', methods=['GET'])
def get_document(doc_id):
    """Получение документа"""
    try:
        # Проверка авторизации
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'Требуется авторизация'}), 401
        
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            return jsonify({'error': 'Неверный формат заголовка Authorization'}), 401
        
        token = parts[1]
        user_id = verify_token(token)
        if not user_id:
            return jsonify({'error': 'Неверный или просроченный токен'}), 401
        
        from ..models.document import Document
        document = Document.query.get(doc_id)
        
        if not document:
            return jsonify({'error': 'Документ не найден'}), 404
        
        # Проверка прав доступа к документу
        if document.creator_id != user_id and document.recipient_id != user_id:
            return jsonify({'error': 'Доступ запрещен'}), 403
        
        return jsonify(document.to_dict()), 200
        
    except Exception as e:
        logger.error(f"Get document error: {str(e)}")
        return jsonify({'error': 'Внутренняя ошибка сервера'}), 500

@document_bp.route('', methods=['GET'])
def get_documents():
    """Получение списка документов пользователя"""
    try:
        # Проверка авторизации
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'Требуется авторизация'}), 401
        
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            return jsonify({'error': 'Неверный формат заголовка Authorization'}), 401
        
        token = parts[1]
        user_id = verify_token(token)
        if not user_id:
            return jsonify({'error': 'Неверный или просроченный токен'}), 401
        
        from ..models.document import Document
        
        # Получаем документы пользователя
        documents = Document.query.filter(
            (Document.creator_id == user_id) | (Document.recipient_id == user_id)
        ).all()
        
        return jsonify({
            'documents': [doc.to_dict() for doc in documents]
        }), 200
        
    except Exception as e:
        logger.error(f"Get documents error: {str(e)}")
        return jsonify({'error': 'Внутренняя ошибка сервера'}), 500

@document_bp.route('/<int:doc_id>/file', methods=['GET'])
def download_document_file(doc_id):
    """Скачивание файла документа"""
    try:
        # Проверка авторизации
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'Требуется авторизация'}), 401
        
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            return jsonify({'error': 'Неверный формат заголовка Authorization'}), 401
        
        token = parts[1]
        user_id = verify_token(token)
        if not user_id:
            return jsonify({'error': 'Неверный или просроченный токен'}), 401
        
        from ..models.document import Document
        document = Document.query.get(doc_id)
        
        if not document:
            return jsonify({'error': 'Документ не найден'}), 404
        
        # Проверка прав доступа
        if document.creator_id != user_id and document.recipient_id != user_id:
            return jsonify({'error': 'Доступ запрещен'}), 403
        
        # Проверка наличия файла
        if not document.file_path or not os.path.exists(document.file_path):
            return jsonify({'error': 'Файл не найден'}), 404
        
        return send_file(
            document.file_path,
            as_attachment=True,
            download_name=document.file_name
        )
        
    except Exception as e:
        logger.error(f"Download file error: {str(e)}")
        return jsonify({'error': 'Внутренняя ошибка сервера'}), 500

@document_bp.route('/<int:doc_id>/send', methods=['POST'])
def send_document(doc_id):
    """Отправка документа получателю"""
    try:
        # Проверка авторизации
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'Требуется авторизация'}), 401
        
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            return jsonify({'error': 'Неверный формат заголовка Authorization'}), 401
        
        token = parts[1]
        user_id = verify_token(token)
        if not user_id:
            return jsonify({'error': 'Неверный или просроченный токен'}), 401
        
        data = request.get_json()
        recipient_id = data.get('recipient_id')
        department_name = data.get('department_name')
        
        if not recipient_id and not department_name:
            return jsonify({'error': 'Укажите получателя или отдел'}), 400
        
        # Отправка документа
        document, recipients, error = DocumentService.send_document(
            doc_id=doc_id,
            sender_id=user_id,
            recipient_id=recipient_id,
            department_name=department_name
        )
        
        if error:
            return jsonify({'error': error}), 400
        
        return jsonify({
            'message': 'Документ отправлен',
            'document': document.to_dict(),
            'recipients_count': len(recipients) if recipients else 0
        }), 200
        
    except Exception as e:
        logger.error(f"Send document error: {str(e)}")
        return jsonify({'error': 'Внутренняя ошибка сервера'}), 500

@document_bp.route('/<int:doc_id>/sign', methods=['POST'])
def sign_document(doc_id):
    """Подписание документа"""
    try:
        # Проверка авторизации
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'Требуется авторизация'}), 401
        
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            return jsonify({'error': 'Неверный формат заголовка Authorization'}), 401
        
        token = parts[1]
        user_id = verify_token(token)
        if not user_id:
            return jsonify({'error': 'Неверный или просроченный токен'}), 401
        
        from ..models.document import Document
        from datetime import datetime
        
        document = Document.query.get(doc_id)
        if not document:
            return jsonify({'error': 'Документ не найден'}), 404
        
        # Проверка прав на подписание (только получатель)
        if document.recipient_id != user_id:
            return jsonify({'error': 'Только получатель может подписать документ'}), 403
        
        # Проверка статуса документа
        if document.status not in ['sent', 'read']:
            return jsonify({'error': 'Документ не может быть подписан в текущем статусе'}), 400
        
        # Обновление статуса и подписи
        document.status = 'signed'
        document.signed_at = datetime.utcnow()
        document.updated_at = datetime.utcnow()
        
        from ..database import db
        db.session.commit()
        
        return jsonify({
            'message': 'Документ подписан',
            'document': document.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"Sign document error: {str(e)}")
        return jsonify({'error': 'Внутренняя ошибка сервера'}), 500

@document_bp.route('/<int:doc_id>/comments', methods=['GET'])
def get_document_comments(doc_id):
    """Получение комментариев к документу"""
    try:
        # Проверка авторизации
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'Требуется авторизация'}), 401
        
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            return jsonify({'error': 'Неверный формат заголовка Authorization'}), 401
        
        token = parts[1]
        user_id = verify_token(token)
        if not user_id:
            return jsonify({'error': 'Неверный или просроченный токен'}), 401
        
        from ..models.document import Document
        document = Document.query.get(doc_id)
        
        if not document:
            return jsonify({'error': 'Документ не найден'}), 404
        
        # Проверка прав доступа
        if document.creator_id != user_id and document.recipient_id != user_id:
            return jsonify({'error': 'Доступ запрещен'}), 403
        
        comments = [comment.to_dict() for comment in document.comments]
        
        return jsonify({
            'comments': comments
        }), 200
        
    except Exception as e:
        logger.error(f"Get comments error: {str(e)}")
        return jsonify({'error': 'Внутренняя ошибка сервера'}), 500

# Декоратор для проверки токена (можно вынести в отдельный модуль)
def token_required(f):
    """Декоратор для проверки JWT токена"""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            auth_header = request.headers.get('Authorization')
            if not auth_header:
                return jsonify({'error': 'Требуется авторизация'}), 401
            
            parts = auth_header.split()
            if len(parts) != 2 or parts[0].lower() != 'bearer':
                return jsonify({'error': 'Неверный формат заголовка Authorization'}), 401
            
            token = parts[1]
            user_id = verify_token(token)
            if not user_id:
                return jsonify({'error': 'Неверный или просроченный токен'}), 401
            
            # Добавляем user_id в kwargs для использования в функции
            kwargs['user_id'] = user_id
            return f(*args, **kwargs)
            
        except Exception as e:
            logger.error(f"Token validation error: {str(e)}")
            return jsonify({'error': 'Ошибка проверки токена'}), 401
    
    return decorated_function

# Пример использования декоратора
@document_bp.route('/<int:doc_id>/read', methods=['POST'])
@token_required
def mark_document_read(doc_id, user_id):
    """Отметка документа как прочитанного"""
    try:
        from ..models.document import Document
        from datetime import datetime
        
        document = Document.query.get(doc_id)
        if not document:
            return jsonify({'error': 'Документ не найден'}), 404
        
        # Проверка, что пользователь - получатель
        if document.recipient_id != user_id:
            return jsonify({'error': 'Только получатель может отмечать документ как прочитанный'}), 403
        
        # Обновление статуса
        document.status = 'read'
        document.updated_at = datetime.utcnow()
        
        from ..database import db
        db.session.commit()
        
        return jsonify({
            'message': 'Документ отмечен как прочитанный',
            'document': document.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"Mark document read error: {str(e)}")
        return jsonify({'error': 'Внутренняя ошибка сервера'}), 500