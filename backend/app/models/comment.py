from app import db
from datetime import datetime
from app.utils import ValidationError

class Comment(db.Model):
    __tablename__ = 'comments'
    
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=False, index=True)
    content = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(255), default='Anonymous')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def validate(self):
        """Validate comment data before save"""
        if not self.content or len(self.content.strip()) == 0:
            raise ValidationError('Content is required', 'content')
        
        if len(self.content) > 5000:
            raise ValidationError('Content must not exceed 5000 characters', 'content')
        
        if self.author and len(self.author) > 255:
            raise ValidationError('Author name must not exceed 255 characters', 'author')
    
    def to_dict(self):
        return {
            'id': self.id,
            'task_id': self.task_id,
            'content': self.content,
            'author': self.author,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Comment {self.id} on Task {self.task_id} by {self.author}>'
