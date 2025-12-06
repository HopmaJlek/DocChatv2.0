from datetime import datetime
from ..models.document import Document, DocumentRoute
from ..models.user import User
from ..database import db
from ..utils.file_storage import save_file, get_file_path, delete_file
import hashlib
import logging

logger = logging.getLogger(__name__)

class DocumentService:
    @staticmethod
    def create_document(title, description, content, creator_id, file_data=None, file_name=None):
        """Создание нового документа"""
        try:
            document = Document(
                title=title,
                description=description,
                content=content,
                creator_id=creator_id,
                status='draft'
            )
            
            if file_data and file_name:
                # Сохраняем файл и вычисляем хеш
                file_hash = hashlib.sha256(file_data).hexdigest()
                file_path = save_file(file_data, file_name)
                
                document.file_path = file_path
                document.file_name = file_name
                document.file_hash = file_hash
            
            db.session.add(document)
            db.session.commit()
            
            logger.info(f"Document created: {title} (ID: {document.id})")
            return document, None
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Document creation failed: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def update_document(doc_id, title=None, description=None, content=None, file_data=None, file_name=None):
        """Обновление документа"""
        try:
            document = Document.query.get(doc_id)
            if not document:
                return None, "Документ не найден"
            
            if title:
                document.title = title
            if description:
                document.description = description
            if content:
                document.content = content
            
            if file_data and file_name:
                # Удаляем старый файл если есть
                if document.file_path:
                    delete_file(document.file_path)
                
                # Сохраняем новый файл
                file_hash = hashlib.sha256(file_data).hexdigest()
                file_path = save_file(file_data, file_name)
                
                document.file_path = file_path
                document.file_name = file_name
                document.file_hash = file_hash
            
            document.updated_at = datetime.utcnow()
            db.session.commit()
            
            logger.info(f"Document updated: ID {doc_id}")
            return document, None
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Document update failed: {str(e)}")
            return None, str(e)
    
    @staticmethod
    def send_document(doc_id, sender_id, recipient_id=None, department_name=None):
        """Отправка документа"""
        try:
            document = Document.query.get(doc_id)
            if not document:
                return None, "Документ не найден"
            
            if document.creator_id != sender_id:
                return None, "Только автор может отправлять документ"
            
            recipients = []
            
            if department_name:
                # Отправка отделу
                from ..models.department import Department
                department = Department.query.filter_by(name=department_name).first()
                if not department:
                    return None, f"Отдел {department_name} не найден"
                
                recipients = User.query.filter_by(department_id=department.id).all()
                
                for recipient in recipients:
                    route = DocumentRoute(
                        document_id=doc_id,
                        sender_id=sender_id,
                        recipient_id=recipient.id
                    )
                    db.session.add(route)
            else:
                # Отправка конкретному пользователю
                if not recipient_id:
                    return None, "Не указан получатель"
                
                recipient = User.query.get(recipient_id)
                if not recipient:
                    return None, "Получатель не найден"
                
                recipients = [recipient]
                
                route = DocumentRoute(
                    document_id=doc_id,
                    sender_id=sender_id,
                    recipient_id=recipient_id
                )
                db.session.add(route)
                document.recipient_id = recipient_id
            
            document.status = 'sent'
            document.updated_at = datetime.utcnow()
            db.session.commit()
            
            logger.info(f"Document sent: ID {doc_id} to {len(recipients)} recipients")
            return document, recipients, None
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Document send failed: {str(e)}")
            return None, None, str(e)