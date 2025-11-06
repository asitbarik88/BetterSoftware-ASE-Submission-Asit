"""Response formatting utilities"""
from flask import jsonify

class ResponseFormatter:
    """Centralized response formatting"""
    
    @staticmethod
    def success(data=None, message='Success', status_code=200):
        """Format successful response"""
        response = {
            'success': True,
            'message': message,
            'data': data
        }
        return jsonify(response), status_code
    
    @staticmethod
    def error(message, error_code='ERROR', status_code=400, details=None):
        """Format error response"""
        response = {
            'success': False,
            'message': message,
            'error_code': error_code,
        }
        if details:
            response['details'] = details
        return jsonify(response), status_code
    
    @staticmethod
    def paginated(items, total, page, per_page, message='Success'):
        """Format paginated response"""
        response = {
            'success': True,
            'message': message,
            'data': items,
            'pagination': {
                'total': total,
                'page': page,
                'per_page': per_page,
                'pages': (total + per_page - 1) // per_page
            }
        }
        return jsonify(response), 200
