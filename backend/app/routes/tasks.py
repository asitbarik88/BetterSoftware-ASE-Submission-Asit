"""Task routes with improved error handling and validation"""
from flask import Blueprint, request
from app import db
from app.models import Task, Comment
from app.utils import ResponseFormatter, Validator, ValidationError, NotFoundError

tasks_bp = Blueprint('tasks', __name__, url_prefix='/api/tasks')

@tasks_bp.route('', methods=['GET'])
def get_tasks():
    """Get all tasks with pagination"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        status = request.args.get('status', None)
        priority = request.args.get('priority', None)
        
        query = Task.query
        
        if status:
            query = query.filter_by(status=status)
        
        if priority:
            query = query.filter_by(priority=priority)
        
        query = query.order_by(Task.created_at.desc())
        tasks = query.paginate(page=page, per_page=per_page)
        
        return ResponseFormatter.paginated(
            [task.to_dict() for task in tasks.items],
            tasks.total,
            page,
            per_page,
            'Tasks retrieved successfully'
        )
    except Exception as e:
        return ResponseFormatter.error(str(e), 'FETCH_ERROR', 500)

@tasks_bp.route('/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """Get single task with comments"""
    try:
        task = Task.query.get(task_id)
        if not task:
            raise NotFoundError('Task', task_id)
        
        return ResponseFormatter.success(
            task.to_dict(include_comments=True),
            'Task retrieved successfully'
        )
    except NotFoundError as e:
        return ResponseFormatter.error(e.message, e.error_code, e.status_code)
    except Exception as e:
        return ResponseFormatter.error(str(e), 'FETCH_ERROR', 500)

@tasks_bp.route('', methods=['POST'])
def create_task():
    """Create a new task"""
    try:
        data = request.get_json() or {}
        
        # Validate input
        title = Validator.validate_string(
            data.get('title', ''),
            'title',
            min_length=1,
            max_length=255,
            required=True
        )
        
        description = data.get('description', '')
        status = data.get('status', 'pending')
        priority = data.get('priority', 'medium')
        
        # Create task
        task = Task(
            title=title,
            description=description,
            status=status,
            priority=priority
        )
        
        task.validate()
        
        db.session.add(task)
        db.session.commit()
        
        return ResponseFormatter.success(
            task.to_dict(),
            'Task created successfully',
            201
        )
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

@tasks_bp.route('/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    """Update a task"""
    try:
        task = Task.query.get(task_id)
        if not task:
            raise NotFoundError('Task', task_id)
        
        data = request.get_json() or {}
        
        # Update fields if provided
        if 'title' in data:
            task.title = Validator.validate_string(data['title'], 'title')
        
        if 'description' in data:
            task.description = data.get('description', '')
        
        if 'status' in data:
            task.status = Validator.validate_enum(
                data['status'],
                'status',
                Task.VALID_STATUSES
            )
        
        if 'priority' in data:
            task.priority = Validator.validate_enum(
                data['priority'],
                'priority',
                ['low', 'medium', 'high']
            )
        
        task.validate()
        db.session.commit()
        
        return ResponseFormatter.success(
            task.to_dict(),
            'Task updated successfully'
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

@tasks_bp.route('/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Delete a task"""
    try:
        task = Task.query.get(task_id)
        if not task:
            raise NotFoundError('Task', task_id)
        
        db.session.delete(task)
        db.session.commit()
        
        return ResponseFormatter.success(
            {'id': task_id},
            'Task deleted successfully'
        )
    except NotFoundError as e:
        return ResponseFormatter.error(e.message, e.error_code, e.status_code)
    except Exception as e:
        db.session.rollback()
        return ResponseFormatter.error(str(e), 'DELETE_ERROR', 500)

@tasks_bp.route('/<int:task_id>/stats', methods=['GET'])
def get_task_stats(task_id):
    """Get task statistics"""
    try:
        task = Task.query.get(task_id)
        if not task:
            raise NotFoundError('Task', task_id)
        
        stats = {
            'id': task.id,
            'title': task.title,
            'comments_count': len(task.comments),
            'status': task.status,
            'priority': task.priority,
            'created_at': task.created_at.isoformat(),
            'updated_at': task.updated_at.isoformat()
        }
        
        return ResponseFormatter.success(stats, 'Task statistics retrieved')
    except NotFoundError as e:
        return ResponseFormatter.error(e.message, e.error_code, e.status_code)
    except Exception as e:
        return ResponseFormatter.error(str(e), 'FETCH_ERROR', 500)
