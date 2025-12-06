from flask import Blueprint, request, jsonify
from ..services.chat_service import ChatService
import logging

logger = logging.getLogger(__name__)
chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/document/<int:doc_id>', methods=['GET'])
def get_document_chat(doc_id):
    """Получить историю чата по документу"""
    try:
        user1_id = int(request.args.get('user1_id'))
        user2_id = int(request.args.get('user2_id'))
    except (ValueError, TypeError):
        return jsonify({'error': 'user1_id и user2_id обязательны'}), 400
    
    messages, error = ChatService.get_document_chat(doc_id, user1_id, user2_id)
    
    if error:
        return jsonify({'error': error}), 500
    
    return jsonify({'messages': [msg.to_dict() for msg in messages]}), 200

@chat_bp.route('/document/<int:doc_id>/message', methods=['POST'])
def send_chat_message(doc_id):
    """Отправить сообщение в чат по документу"""
    try:
        data = request.get_json()
        sender_id = data.get('sender_id')
        recipient_id = data.get('recipient_id')
        content = data.get('content')
        
        if not all([sender_id, recipient_id, content]):
            return jsonify({'error': 'sender_id, recipient_id и content обязательны'}), 400
        
        message, error = ChatService.send_message(
            doc_id, sender_id, recipient_id, content
        )
        
        if error:
            return jsonify({'error': error}), 500
        
        return jsonify({'message': message.to_dict()}), 201
        
    except Exception as e:
        logger.error(f"Send chat message error: {str(e)}")
        return jsonify({'error': str(e)}), 500