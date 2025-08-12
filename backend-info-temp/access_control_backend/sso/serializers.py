from rest_framework import serializers

class SSOTokenSerializer(serializers.Serializer):
    target_url = serializers.URLField(required=True)
    
    def validate_target_url(self, value):
        """Ensure target_url is properly formatted"""
        if not value.startswith(('http://', 'https://')):
            raise serializers.ValidationError("Target URL must include protocol (http/https)")
        return value