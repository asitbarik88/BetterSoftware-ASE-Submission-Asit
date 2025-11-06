"""Input validation utilities"""
import re
from app.utils.errors import ValidationError

class Validator:
    """Centralized validation logic"""
    
    @staticmethod
    def validate_string(value, field_name, min_length=1, max_length=255, required=True):
        """Validate string input"""
        if required and not value:
            raise ValidationError(f'{field_name} is required', field_name)
        
        if not isinstance(value, str):
            raise ValidationError(f'{field_name} must be a string', field_name)
        
        if len(value.strip()) < min_length:
            raise ValidationError(f'{field_name} must be at least {min_length} characters', field_name)
        
        if len(value) > max_length:
            raise ValidationError(f'{field_name} must not exceed {max_length} characters', field_name)
        
        return value.strip()
    
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            raise ValidationError('Invalid email format', 'email')
        return email.lower()
    
    @staticmethod
    def validate_integer(value, field_name, min_value=None, max_value=None, required=False):
        """Validate integer input"""
        if value is None and not required:
            return None
        
        try:
            int_value = int(value)
        except (ValueError, TypeError):
            raise ValidationError(f'{field_name} must be an integer', field_name)
        
        if min_value is not None and int_value < min_value:
            raise ValidationError(f'{field_name} must be at least {min_value}', field_name)
        
        if max_value is not None and int_value > max_value:
            raise ValidationError(f'{field_name} must not exceed {max_value}', field_name)
        
        return int_value
    
    @staticmethod
    def validate_enum(value, field_name, allowed_values):
        """Validate enum value"""
        if value not in allowed_values:
            raise ValidationError(
                f'{field_name} must be one of: {", ".join(allowed_values)}',
                field_name
            )
        return value
