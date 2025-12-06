from flask_socketio import emit, join_room, leave_room
from flask import request
from ..services.auth_service import AuthService
from ..utils.encryption import verify_token  # Импортируйте verify_token
import logging

logger = logging.getLogger(__name__)
connected_users = {}

def register_websocket_handlers(socketio):
    
    @socketio.on('connect')
    def handle_connect():
        logger.info("WebSocket client connected")
    
    @socketio.on('authenticate')
    def handle_auth(data):
        """Аутентификация WebSocket соединения"""
        token = data.get('token')
        if not token:
            emit('error', {'message': 'Требуется токен'})
            return
        
        user_id = verify_token(token)
        if not user_id:
            emit('error', {'message': 'Неверный токен'})
            return
        
        join_room(f'user_{user_id}')
        connected_users[user_id] = request.sid
        
        # Получаем информацию о пользователе
        user, error = AuthService.get_user_by_id(user_id)
        if user:
            emit('authenticated', {
                'user_id': user_id,
                'user': user.to_dict()
            })
            
            # Уведомляем всех о новом онлайн пользователе
            emit('user_online', {
                'user_id': user_id,
                'username': user.username
            }, broadcast=True)
    
    @socketio.on('disconnect')
    def handle_disconnect():
        """Обработка отключения клиента"""
        for user_id, sid in list(connected_users.items()):
            if sid == request.sid:
                del connected_users[user_id]
                
                # Уведомляем о выходе пользователя
                emit('user_offline', {
                    'user_id': user_id
                }, broadcast=True)
                
                logger.info(f"User disconnected: ID {user_id}")
                break
    
    @socketio.on('document_status_update')
    def handle_document_status_update(data):
        """Обновление статуса документа"""
        doc_id = data.get('document_id')
        status = data.get('status')
        user_id = data.get('user_id')
        
        # Здесь логика обновления статуса документа
        # и уведомление заинтересованных пользователей
        
        emit('document_status_changed', {
            'document_id': doc_id,
            'status': status,
            'updated_by': user_id
        }, broadcast=True)