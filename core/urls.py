from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    RegisterView, LoginView, LogoutView, 
    UserProfileView, AccessRuleViewSet, OrderMockView
)

router = DefaultRouter()
router.register(r'rules', AccessRuleViewSet, basename='access-rules')

urlpatterns = [
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/logout/', LogoutView.as_view(), name='logout'),
    
    path('profile/', UserProfileView.as_view(), name='profile'),
    
    path('orders/', OrderMockView.as_view(), name='mock-orders'),
    
    path('admin/', include(router.urls)),
]