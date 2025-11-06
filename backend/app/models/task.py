from app import db
from datetime import datetime
from app.utils import Validator, ValidationError

class Task(db.Model):
    __tablename__ = 'tasks'
    
    VALID_STATUSES = ['pending', 'in_progress', 'completed']
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default='pending', index=True)  # pending, in_progress, completed
    priority = db.Column(db.String(20), default='medium')  # low, medium, high
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    comments = db.relationship('Comment', backref='task', lazy=True, cascade='all, delete-orphan')
    
    def validate(self):
        """Validate task data before save"""
        if not self.title or len(self.title.strip()) == 0:
            raise ValidationError('Title is required', 'title')
        
        if len(self.title) > 255:
            raise ValidationError('Title must not exceed 255 characters', 'title')
        
        if self.status not in self.VALID_STATUSES:
            raise ValidationError(f'Status must be one of: {", ".join(self.VALID_STATUSES)}', 'status')
        
        if self.priority not in ['low', 'medium', 'high']:
            raise ValidationError('Priority must be one of: low, medium, high', 'priority')
    
    def to_dict(self, include_comments=False):
        data = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'comments_count': len(self.comments)
        }
        
        if include_comments:
            data['comments'] = [comment.to_dict() for comment in self.comments]
        
        return data
    
    def __repr__(self):
        return f'<Task {self.id}: {self.title} ({self.status})>'
