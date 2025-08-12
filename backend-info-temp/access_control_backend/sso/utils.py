import jwt
import datetime
import os
from django.conf import settings
from cryptography.hazmat.primitives import serialization

def load_private_key():
    """Load RSA private key from file"""
    with open(settings.SSO_SETTINGS['PRIVATE_KEY_PATH'], 'rb') as f:
        private_key = serialization.load_pem_private_key(
            f.read(),
            password=None
        )
    return private_key

def generate_sso_token(user_id, email, target_url, first_name="", last_name=""):
    """Generate signed SSO JWT token"""
    private_key = load_private_key()
    
    # Create unique identifier to prevent replay attacks
    import time
    jti = f"{user_id}_{int(time.time() * 1000)}"
    
    # Token payload
    payload = {
        'user_id': user_id,
        'email': email,
        'first_name': first_name,
        'last_name': last_name,
        'aud': target_url,
        'iss': settings.SSO_SETTINGS['ISSUER'],
        'iat': datetime.datetime.utcnow(),
        'exp': datetime.datetime.utcnow() + datetime.timedelta(
            seconds=settings.SSO_SETTINGS['TOKEN_EXPIRY_SECONDS']
        ),
        'jti': jti  # Prevents replay attacks
    }
    
    # Sign token
    token = jwt.encode(
        payload,
        private_key,
        algorithm=settings.SSO_SETTINGS['ALGORITHM']
    )
    
    return token