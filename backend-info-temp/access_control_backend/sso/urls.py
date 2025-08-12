from django.urls import path
from . import views

app_name = 'sso'

urlpatterns = [
    path('generate-token/', views.generate_sso_token_view, name='generate_token'),
    path('public-key/', views.get_public_key, name='public_key'),
]