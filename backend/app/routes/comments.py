"""Comment routes with improved error handling and validation"""
from flask import Blueprint, request
from app import db
from app.models import Comment, Task
from app.utils import ResponseFormatter, Validator, ValidationError, NotFoundError

comments_bp = Blueprint('comments', __name__, url_prefix='/api/tasks/<int:task_id>/comments')

@comments_bp.route('', methods=['GET'])
def get_comments(task_id):
    """Get all comments for a task"""
    try:
        task = Task.query.get(task_id)
        if not task:
            raise NotFoundError('Task', task_id)
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        comments_paginated = Comment.query.filter_by(task_id=task_id).order_by(
            Comment.created_at.desc()
        ).paginate(page=page, per_page=per_page)
        
        return ResponseFormatter.paginated(
            [comment.to_dict() for comment in comments_paginated.items],
            comments_paginated.total,
            page,
            per_page,
            'Comments retrieved successfully'
        )
    except NotFoundError as e:
        return ResponseFormatter.error(e.message, e.error_code, e.status_code)
    except Exception as e:
        return ResponseFormatter.error(str(e), 'FETCH_ERROR', 500)

@comments_bp.route('/<int:comment_id>', methods=['GET'])
def get_comment(task_id, comment_id):
    """Get a single comment"""
    try:
        task = Task.query.get(task_id)
        if not task:
            raise NotFoundError('Task', task_id)
        
        comment = Comment.query.filter_by(id=comment_id, task_id=task_id).first()
        if not comment:
            raise NotFoundError('Comment', comment_id)
        
        return ResponseFormatter.success(comment.to_dict(), 'Comment retrieved successfully')
    except NotFoundError as e:
        return ResponseFormatter.error(e.message, e.error_code, e.status_code)
    except Exception as e:
        return ResponseFormatter.error(str(e), 'FETCH_ERROR', 500)

@comments_bp.route('', methods=['POST'])
def create_comment(task_id):
    """Create a new comment"""
    try:
        task = Task.query.get(task_id)
        if not task:
            raise NotFoundError('Task', task_id)
        
        data = request.get_json() or {}
        
        # Validate input
        content = Validator.validate_string(
            data.get('content', ''),
            'content',
            min_length=1,
            max_length=5000,
            required=True
        )
        
        author = data.get('author', 'Anonymous')
        if author and len(author) > 255:
            raise ValidationError('Author must not exceed 255 characters', 'author')
        
        # Create comment
        comment = Comment(
            task_id=task_id,
            content=content,
            author=author
        )
        
        comment.validate()
        
        db.session.add(comment)
        db.session.commit()
        
        return ResponseFormatter.success(
            comment.to_dict(),
            'Comment created successfully',
            201
        )
    except NotFoundError as e:
        return ResponseFormatter.error(e.message, e.error_code, e.status_code)
    except ValidationError as e:
        return ResponseFormatter.error(
            e.message,
            e.error_code,
            e.status_code,
            {'field': e.field}
        )
    except Exception as e:
        db.session.rollback()
        return ResponseFormatter.error(str(e), 'CREATE_ERROR', 500)

@comments_bp.route('/<int:comment_id>', methods=['PUT'])
def update_comment(task_id, comment_id):
    """Update a comment"""
    try:
        task = Task.query.get(task_id)
        if not task:
            raise NotFoundError('Task', task_id)
        
        comment = Comment.query.filter_by(id=comment_id, task_id=task_id).first()
        if not comment:
            raise NotFoundError('Comment', comment_id)
        
        data = request.get_json() or {}
        
        # Update fields if provided
        if 'content' in data:
            comment.content = Validator.validate_string(
                data['content'],
                'content',
                min_length=1,
                max_length=5000,
                required=True
            )
        
        if 'author' in data:
            author = data['author']
            if author and len(author) > 255:
                raise ValidationError('Author must not exceed 255 characters', 'author')
            comment.author = author
        
        comment.validate()
        db.session.commit()
        
        return ResponseFormatter.success(
            comment.to_dict(),
            'Comment updated successfully'
        )
    except NotFoundError as e:
        return ResponseFormatter.error(e.message, e.error_code, e.status_code)
    except ValidationError as e:
        db.session.rollback()
        return ResponseFormatter.error(
            e.message,
            e.error_code,
            e.status_code,
            {'field': e.field}
        )
    except Exception as e:
        db.session.rollback()
        return ResponseFormatter.error(str(e), 'UPDATE_ERROR', 500)

@comments_bp.route('/<int:comment_id>', methods=['DELETE'])
def delete_comment(task_id, comment_id):
    """Delete a comment"""
    try:
        task = Task.query.get(task_id)
        if not task:
            raise NotFoundError('Task', task_id)
        
        comment = Comment.query.filter_by(id=comment_id, task_id=task_id).first()
        if not comment:
            raise NotFoundError('Comment', comment_id)
        
        db.session.delete(comment)
        db.session.commit()
        
        return ResponseFormatter.success(
            {'id': comment_id},
            'Comment deleted successfully'
        )
    except NotFoundError as e:
        return ResponseFormatter.error(e.message, e.error_code, e.status_code)
    except Exception as e:
        db.session.rollback()
        return ResponseFormatter.error(str(e), 'DELETE_ERROR', 500)
