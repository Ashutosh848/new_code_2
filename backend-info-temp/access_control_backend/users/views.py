from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from utils.permissions import RoleBasedPermission
from utils.mixins import BulkActionMixin, StatusToggleMixin
from .models import User
from .serializers import UserSerializer, UserListSerializer
from .filters import UserFilter
from django.db import transaction
from rest_framework.exceptions import ValidationError
from google.oauth2 import id_token
from google.auth.transport import requests
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import AllowAny
import os
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view, permission_classes

class UserViewSet(BulkActionMixin, StatusToggleMixin, viewsets.ModelViewSet):
    queryset = User.objects.all()
    permission_classes = [RoleBasedPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = UserFilter
    search_fields = ['email', 'name']
    ordering_fields = ['created_at', 'name', 'email']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'list':
            return UserListSerializer
        return UserSerializer

    def create(self, request, *args, **kwargs):
        try:
            with transaction.atomic():
                serializer = self.get_serializer(data=request.data)
                serializer.is_valid(raise_exception=True)
                self.perform_create(serializer)
                return Response(serializer.data, status=status.HTTP_201_CREATED)
        except ValidationError as e:
            return Response({'errors': e.detail}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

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
            return Response({'errors': e.detail}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def destroy(self, request, *args, **kwargs):
        try:
            user = self.get_object()
            user.delete()
            return Response({'message': 'User deleted successfully'}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['post'])
    def assign_roles(self, request, pk=None):
        try:
            user = self.get_object()
            role_ids = request.data.get('role_ids', [])
            user.roles.set(role_ids)
            return Response({'message': 'Roles assigned successfully'})
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['get'])
    def permissions(self, request, pk=None):
        try:
            user = self.get_object()
            permissions = [
                {
                    'id': p.id,
                    'name': p.name,
                    'codename': p.codename,
                    'role': r.name
                }
                for r in user.roles.all()
                for p in r.permissions.all()
            ]
            return Response({'permissions': permissions})
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

from rest_framework.authentication import SessionAuthentication, BasicAuthentication

class GoogleLoginView(APIView):
    authentication_classes = []  # <-- disable auth checks
    permission_classes = [AllowAny]  
    def post(self, request):
        token = request.data.get("token")
        try:
            idinfo = id_token.verify_oauth2_token(
                token,
                requests.Request(),
                os.getenv("GOOGLE_CLIENT_ID")
            )
            email = idinfo["email"]
            name = idinfo.get("name", "")
            user, created = User.objects.get_or_create(
                email=email,
                defaults={"name": name}
            )
            refresh = RefreshToken.for_user(user)
            return Response({
                "access": str(refresh.access_token),
                "refresh": str(refresh),
            })
        except Exception as e:
            return Response(
                {"error": "Invalid Token", "details": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

