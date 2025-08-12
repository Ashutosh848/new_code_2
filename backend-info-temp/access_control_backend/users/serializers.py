from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User
from roles.models import Role  # Adjust the import path if needed

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=False,  # For Google or external auth
        validators=[validate_password]
    )
    roles = serializers.StringRelatedField(many=True, read_only=True)
    role_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )

    class Meta:
        model = User
        fields = [
            'id', 'email', 'name', 'password', 'status', 'is_active',
            'last_login', 'created_at', 'updated_at', 'roles', 'role_ids'
        ]
        read_only_fields = ['id', 'last_login', 'created_at', 'updated_at']

    def create(self, validated_data):
        role_ids = validated_data.pop('role_ids', [])
        password = validated_data.pop('password', None)

        user = User(**validated_data)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()  # for social login users

        user.save()

        if role_ids:
            user.roles.set(role_ids)

            # Automatically assign related groups from the roles
            roles = Role.objects.filter(id__in=role_ids).prefetch_related('groups')
            group_ids = set()
            for role in roles:
                group_ids.update(role.groups.values_list('id', flat=True))

            # if group_ids:
            #     user.groups.set(group_ids)

        return user

    def update(self, instance, validated_data):
        role_ids = validated_data.pop('role_ids', None)
        password = validated_data.pop('password', None)

        if password:
            instance.set_password(password)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        if role_ids is not None:
            instance.roles.set(role_ids)

            # Recalculate and assign groups based on updated roles
            roles = Role.objects.filter(id__in=role_ids).prefetch_related('groups')
            group_ids = set()
            for role in roles:
                group_ids.update(role.groups.values_list('id', flat=True))
        return instance


class UserListSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'email', 'name', 'status', 'roles', 'created_at']

    def get_roles(self, obj):
        return [role.name for role in obj.roles.all()]
