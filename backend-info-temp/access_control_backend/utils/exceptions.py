from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ValidationError
from django.db import IntegrityError

def custom_exception_handler(exc, context):
    """Custom exception handler for better error responses."""
    response = exception_handler(exc, context)
    
    if response is not None:
        custom_response_data = {
            'error': True,
            'message': 'An error occurred',
            'details': response.data
        }
        
        if hasattr(exc, 'detail'):
            if isinstance(exc.detail, dict):
                custom_response_data['message'] = 'Validation error'
            else:
                custom_response_data['message'] = str(exc.detail)
        
        response.data = custom_response_data
    
    # Handle database integrity errors
    if isinstance(exc, IntegrityError):
        return Response({
            'error': True,
            'message': 'Database integrity error',
            'details': str(exc)
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Handle validation errors
    if isinstance(exc, ValidationError):
        return Response({
            'error': True,
            'message': 'Validation error',
            'details': exc.message_dict if hasattr(exc, 'message_dict') else str(exc)
        }, status=status.HTTP_400_BAD_REQUEST)
    
    return response