from datetime import datetime
from ..database import db

class Document(db.Model):
    __tablename__ = 'documents'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    content = db.Column(db.Text)
    file_path = db.Column(db.String(500))
    file_name = db.Column(db.String(255))
    file_hash = db.Column(db.String(64))  # SHA256 для проверки целостности
    status = db.Column(db.String(20), default='draft')  # draft, sent, read, signed, archived
    creator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'))
    signature = db.Column(db.Text)  # ЭЦП в base64
    signed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Отношения
    recipient = db.relationship('User', foreign_keys=[recipient_id], backref='received_documents')
    department = db.relationship('Department', backref='documents')
    comments = db.relationship('Comment', backref='document', cascade='all, delete-orphan')
    chat_messages = db.relationship('DocumentChat', backref='document', cascade='all, delete-orphan')
    routes = db.relationship('DocumentRoute', backref='document', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'creator_id': self.creator_id,
            'recipient_id': self.recipient_id,
            'creator_name': self.creator.username if self.creator else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'file_name': self.file_name,
            'file_hash': self.file_hash
        }

class DocumentRoute(db.Model):
    __tablename__ = 'document_routes'
    
    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id'), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    read_at = db.Column(db.DateTime)
    
    sender = db.relationship('User', foreign_keys=[sender_id], backref='sent_routes')
    recipient = db.relationship('User', foreign_keys=[recipient_id], backref='received_routes')