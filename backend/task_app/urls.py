"""URL patterns for task app."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'tasks', views.TaskViewSet, basename='task')
router.register(r'documents', views.DocumentViewSet, basename='document')

urlpatterns = [
    path('auth/login/', views.login, name='login'),
    path('users/', views.get_users, name='users'),
    path('', include(router.urls)),
]
