from rest_framework import serializers
from django.core.exceptions import ValidationError
from .models import Group
from applications.models import Application  # adjust import if needed


class GroupSerializer(serializers.ModelSerializer):
    application_names = serializers.ListField(
        child=serializers.CharField(),
        required=False
    )
    # roles_count = serializers.SerializerMethodField()

    class Meta:
        model = Group
        fields = [
            'id', 'name', 'description', 'created_at', 'updated_at',
            'application_names'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    # def get_roles_count(self, obj):
    #     return obj.roles.count()

    def create(self, validated_data):
        application_names = validated_data.pop('application_names', [])
        group = Group.objects.create(**validated_data)

        if application_names:
            applications = Application.objects.filter(name__in=application_names)
            if applications.count() != len(application_names):
                missing = set(application_names) - set(applications.values_list('name', flat=True))
                raise ValidationError(f"Applications not found: {', '.join(missing)}")
            group.applications.set(applications)

        return group

    def update(self, instance, validated_data):
        application_names = validated_data.pop('application_names', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if application_names is not None:
            applications = Application.objects.filter(name__in=application_names)
            if applications.count() != len(application_names):
                missing = set(application_names) - set(applications.values_list('name', flat=True))
                raise ValidationError(f"Applications not found: {', '.join(missing)}")
            instance.applications.set(applications)

        return instance

    def to_representation(self, instance):
        """Return application names in the response."""
        data = super().to_representation(instance)
        data['application_names'] = list(instance.applications.values_list('name', flat=True))
        return data
