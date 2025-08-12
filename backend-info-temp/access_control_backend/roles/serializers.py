from rest_framework import serializers
from django.contrib.auth.models import Permission
from .models import Role
from groups.models import Group  # Import your custom Group model

class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ['id', 'name', 'codename', 'content_type']

class RoleSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True, read_only=True)
    permission_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )
    group_names = serializers.ListField(
        child=serializers.CharField(max_length=255),  # Updated to match your model's max_length
        write_only=True,
        required=False,
        help_text="List of group names to associate with this role"
    )
    groups = serializers.SerializerMethodField(read_only=True)
    users_count = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = [
            'id', 'name', 'description', 'created_at', 'updated_at',
            'permissions', 'permission_ids', 'groups', 'group_names', 'users_count'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_users_count(self, obj):
        return obj.users.count()

    def get_groups(self, obj):
        """Return list of group objects with id and name"""
        return [{'id': group.id, 'name': group.name} for group in obj.groups.all()]

    def validate_group_names(self, value):
        """Validate that all provided group names exist"""
        if not value:
            return value
            
        # Check if all group names exist using your custom Group model
        existing_groups = Group.objects.filter(name__in=value)
        existing_group_names = set(existing_groups.values_list('name', flat=True))
        provided_group_names = set(value)
        
        missing_groups = provided_group_names - existing_group_names
        if missing_groups:
            raise serializers.ValidationError(
                f"The following groups do not exist: {', '.join(missing_groups)}"
            )
            
        return value

    def _get_group_ids_from_names(self, group_names):
        """Convert group names to group IDs"""
        if not group_names:
            return []
            
        groups = Group.objects.filter(name__in=group_names)
        return list(groups.values_list('id', flat=True))

    def create(self, validated_data):
        permission_ids = validated_data.pop('permission_ids', [])
        group_names = validated_data.pop('group_names', [])

        role = Role.objects.create(**validated_data)

        if permission_ids:
            role.permissions.set(permission_ids)
            
        if group_names:
            group_ids = self._get_group_ids_from_names(group_names)
            role.groups.set(group_ids)

        return role

    def update(self, instance, validated_data):
        permission_ids = validated_data.pop('permission_ids', None)
        group_names = validated_data.pop('group_names', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        if permission_ids is not None:
            instance.permissions.set(permission_ids)
            
        if group_names is not None:
            group_ids = self._get_group_ids_from_names(group_names)
            instance.groups.set(group_ids)

        return instance