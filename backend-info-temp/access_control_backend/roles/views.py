from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from django.contrib.auth.models import Permission
from django.db import transaction
from rest_framework.exceptions import ValidationError
from users.serializers import UserListSerializer
from utils.permissions import RoleBasedPermission
from utils.mixins import BulkActionMixin
from .models import Role
from .serializers import RoleSerializer, PermissionSerializer
from .filters import RoleFilter

class RoleViewSet(BulkActionMixin, viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [RoleBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = RoleFilter
    search_fields = ['name', 'description']
    ordering_fields = ['created_at', 'name']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        return RoleSerializer

    def create(self, request, *args, **kwargs):
        try:
            with transaction.atomic():
                serializer = self.get_serializer(data=request.data)
                serializer.is_valid(raise_exception=True)
                self.perform_create(serializer)
                
                # Return response with group information
                response_data = serializer.data
                return Response(response_data, status=status.HTTP_201_CREATED)
                
        except ValidationError as e:
            # Handle validation errors with better structure
            error_response = {'errors': {}}
            
            if hasattr(e, 'detail') and isinstance(e.detail, dict):
                for field, messages in e.detail.items():
                    if isinstance(messages, list):
                        error_response['errors'][field] = messages[0] if messages else 'Invalid value'
                    else:
                        error_response['errors'][field] = str(messages)
            else:
                error_response['errors']['non_field_errors'] = str(e)
                
            return Response(error_response, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response({
                'errors': {'submit': f'An unexpected error occurred: {str(e)}'}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def update(self, request, *args, **kwargs):
        try:
            with transaction.atomic():
                partial = kwargs.pop('partial', False)
                instance = self.get_object()
                serializer = self.get_serializer(instance, data=request.data, partial=partial)
                serializer.is_valid(raise_exception=True)
                self.perform_update(serializer)
                
                return Response(serializer.data)
                
        except ValidationError as e:
            # Handle validation errors with better structure
            error_response = {'errors': {}}
            
            if hasattr(e, 'detail') and isinstance(e.detail, dict):
                for field, messages in e.detail.items():
                    if isinstance(messages, list):
                        error_response['errors'][field] = messages[0] if messages else 'Invalid value'
                    else:
                        error_response['errors'][field] = str(messages)
            else:
                error_response['errors']['non_field_errors'] = str(e)
                
            return Response(error_response, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response({
                'errors': {'submit': f'An unexpected error occurred: {str(e)}'}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            instance.delete()
            return Response({'message': 'Role deleted successfully'}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def available_permissions(self, request):
        try:
            permissions = Permission.objects.all()
            serializer = PermissionSerializer(permissions, many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['get'])
    def users(self, request, pk=None):
        try:
            role = self.get_object()
            users = role.users.all()
            
            serializer = UserListSerializer(users, many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)