from rest_framework import serializers
from .models import Application

class ApplicationSerializer(serializers.ModelSerializer):
    groups_count = serializers.SerializerMethodField()

    class Meta:
        model = Application
        fields = [
            'id', 'name', 'description', 'url', 'status',
            'created_at', 'updated_at', 'groups_count'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_groups_count(self, obj):
        return obj.groups.count()
 