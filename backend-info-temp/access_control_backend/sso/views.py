from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from .utils import generate_sso_token
from .serializers import SSOTokenSerializer
import logging

logger = logging.getLogger(__name__)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_sso_token_view(request):
    """Generate SSO token for authenticated user"""
    serializer = SSOTokenSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    target_url = serializer.validated_data['target_url']
    
    # Verify target_url is in trusted apps
    if not any(target_url.startswith(trusted_url) for trusted_url in settings.TRUSTED_CHILD_APPS):
        return Response(
            {'error': 'Untrusted target URL'}, 
            status=status.HTTP_403_FORBIDDEN
        )
        
    try:
        token = generate_sso_token(
            user_id=request.user.id,
            email=request.user.email,
            target_url=target_url,
            first_name=getattr(request.user, 'first_name', ''),
            last_name=getattr(request.user, 'last_name', '')
        )
        
        logger.info(f"SSO token generated for user {request.user.id} targeting {target_url}")
        
        return Response({
            'sso_token': token,
            'expires_in': settings.SSO_SETTINGS['TOKEN_EXPIRY_SECONDS']
        })
        
    except Exception as e:
        logger.error(f"Failed to generate SSO token: {str(e)}")
        return Response(
            {'error': 'Token generation failed'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
def get_public_key(request):
    """Endpoint for child apps to fetch public key"""
    try:
        with open(settings.SSO_SETTINGS['PUBLIC_KEY_PATH'], 'r') as f:
            public_key = f.read()
        return Response({'public_key': public_key})
    except Exception as e:
        logger.error(f"Failed to fetch public key: {str(e)}")
        return Response(
            {'error': 'Public key not available'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )