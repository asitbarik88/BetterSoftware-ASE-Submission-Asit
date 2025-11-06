import pytest
import json
from app import db
from app.models import Task, Comment

class TestCommentsCRUD:
    """Test suite for Comments CRUD API endpoints"""
    
    @pytest.fixture
    def sample_task(self, app):
        """Create a sample task for testing"""
        with app.app_context():
            task = Task(
                title='Test Task',
                description='A task for testing',
                status='pending'
            )
            db.session.add(task)
            db.session.commit()
            return task.id
    
    def test_create_comment(self, client, sample_task):
        """Test creating a new comment"""
        payload = {
            'content': 'This is a test comment',
            'author': 'Test User'
        }
        response = client.post(
            f'/api/tasks/{sample_task}/comments',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 201
        response_data = json.loads(response.data)
        assert response_data['success'] == True
        data = response_data['data']
        assert data['content'] == 'This is a test comment'
        assert data['author'] == 'Test User'
        assert data['task_id'] == sample_task
    
    def test_create_comment_missing_content(self, client, sample_task):
        """Test creating a comment without content"""
        payload = {
            'author': 'Test User'
        }
        response = client.post(
            f'/api/tasks/{sample_task}/comments',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        response_data = json.loads(response.data)
        assert response_data['success'] == False
        assert 'error_code' in response_data
    
    def test_create_comment_invalid_task(self, client):
        """Test creating a comment for non-existent task"""
        payload = {
            'content': 'This is a test comment',
            'author': 'Test User'
        }
        response = client.post(
            '/api/tasks/9999/comments',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 404
    
    def test_get_all_comments(self, client, app, sample_task):
        """Test retrieving all comments for a task"""
        with app.app_context():
            comment1 = Comment(task_id=sample_task, content='Comment 1', author='User 1')
            comment2 = Comment(task_id=sample_task, content='Comment 2', author='User 2')
            db.session.add_all([comment1, comment2])
            db.session.commit()
        
        response = client.get(f'/api/tasks/{sample_task}/comments')
        
        assert response.status_code == 200
        response_data = json.loads(response.data)
        assert response_data['success'] == True
        data = response_data['data']
        assert len(data) == 2
        assert data[0]['content'] == 'Comment 1'
        assert data[1]['content'] == 'Comment 2'
    
    def test_get_single_comment(self, client, app, sample_task):
        """Test retrieving a single comment"""
        with app.app_context():
            comment = Comment(task_id=sample_task, content='Test Comment', author='Test User')
            db.session.add(comment)
            db.session.commit()
            comment_id = comment.id
        
        response = client.get(f'/api/tasks/{sample_task}/comments/{comment_id}')
        
        assert response.status_code == 200
        response_data = json.loads(response.data)
        assert response_data['success'] == True
        data = response_data['data']
        assert data['id'] == comment_id
        assert data['content'] == 'Test Comment'
    
    def test_get_nonexistent_comment(self, client, sample_task):
        """Test retrieving a non-existent comment"""
        response = client.get(f'/api/tasks/{sample_task}/comments/9999')
        
        assert response.status_code == 404
    
    def test_update_comment(self, client, app, sample_task):
        """Test updating a comment"""
        with app.app_context():
            comment = Comment(task_id=sample_task, content='Original', author='User')
            db.session.add(comment)
            db.session.commit()
            comment_id = comment.id
        
        payload = {
            'content': 'Updated comment',
            'author': 'Updated User'
        }
        response = client.put(
            f'/api/tasks/{sample_task}/comments/{comment_id}',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        response_data = json.loads(response.data)
        assert response_data['success'] == True
        data = response_data['data']
        assert data['content'] == 'Updated comment'
        assert data['author'] == 'Updated User'
    
    def test_update_nonexistent_comment(self, client, sample_task):
        """Test updating a non-existent comment"""
        payload = {
            'content': 'Updated comment'
        }
        response = client.put(
            f'/api/tasks/{sample_task}/comments/9999',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 404
    
    def test_delete_comment(self, client, app, sample_task):
        """Test deleting a comment"""
        with app.app_context():
            comment = Comment(task_id=sample_task, content='To be deleted', author='User')
            db.session.add(comment)
            db.session.commit()
            comment_id = comment.id
        
        response = client.delete(f'/api/tasks/{sample_task}/comments/{comment_id}')
        
        assert response.status_code == 200
        response_data = json.loads(response.data)
        assert response_data['success'] == True
        
        # Verify comment is actually deleted
        verify_response = client.get(f'/api/tasks/{sample_task}/comments/{comment_id}')
        assert verify_response.status_code == 404
    
    def test_delete_nonexistent_comment(self, client, sample_task):
        """Test deleting a non-existent comment"""
        response = client.delete(f'/api/tasks/{sample_task}/comments/9999')
        
        assert response.status_code == 404
