from datetime import datetime
from ..models.chat import DocumentChat
from ..database import db
import logging

logger = logging.getLogger(__name__)

class ChatService:
    @staticmethod
    def get_document_chat(doc_id, user1_id, user2_id):
        """Получить чат между двумя пользователями по документу"""
        try:
            messages = DocumentChat.query.filter(
                DocumentChat.document_id == doc_id,
                (
                    (DocumentChat.sender_id == user1_id) & 
                    (DocumentChat.recipient_id == user2_id)
                ) | (
                    (DocumentChat.sender_id == user2_id) & 
                    (DocumentChat.recipient_id == user1_id)
                )
            ).order_by(DocumentChat.created_at.asc()).all()
            
            return messages, None
            
        except Exception as e:
            logger.error(f"Get document chat failed: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def send_message(doc_id, sender_id, recipient_id, content):
        """Отправить сообщение в чат"""
        try:
            message = DocumentChat(
                document_id=doc_id,
                sender_id=sender_id,
                recipient_id=recipient_id,
                content=content,
                created_at=datetime.utcnow()
            )
            
            db.session.add(message)
            db.session.commit()
            
            logger.info(f"Chat message sent: doc {doc_id}, from {sender_id} to {recipient_id}")
            return message, None
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Send message failed: {str(e)}")
            return None, str(e)