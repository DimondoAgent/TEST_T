import jwt
import datetime
from django.conf import settings
from django.contrib.auth import authenticate
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated

from .models import User, AccessRule, Role, BusinessElement
from .serializers import RegisterSerializer, LoginSerializer, UserUpdateSerializer, AccessRuleSerializer
from .perms import RBACPermission



class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"msg": "User created"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email = serializer.validated_data['email']
        password = serializer.validated_data['password']

        
        user = authenticate(username=email, password=password)

        if not user:
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
        
        if not user.is_active:
             return Response({"error": "Account disabled"}, status=status.HTTP_403_FORBIDDEN)

        
        payload = {
            'user_id': user.id,
            'role': user.role.slug if user.role else 'guest',
            'exp': datetime.datetime.utcnow() + datetime.timedelta(minutes=settings.ACCESS_TOKEN_LIFETIME_MINUTES),
            'iat': datetime.datetime.utcnow()
        }
        
        token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

        return Response({"token": token})


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        
        return Response({"msg": "Logged out successfully"})


class UserProfileView(APIView):
    permission_classes = [RBACPermission]
    resource_slug = 'users'  

    def get(self, request):
       
        serializer = UserUpdateSerializer(request.user)
        return Response(serializer.data)

    def put(self, request):
       
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request):
        
        user = request.user
        user.is_active = False
        user.save()
        return Response({"msg": "User deactivated"}, status=status.HTTP_204_NO_CONTENT)



class AccessRuleViewSet(viewsets.ModelViewSet):
    """
    CRUD для управления правилами доступа.
    Доступен только админам (или тем, у кого есть права на ресурс 'access_rules')
    """
    queryset = AccessRule.objects.all()
    serializer_class = AccessRuleSerializer
    permission_classes = [RBACPermission]
    resource_slug = 'access_rules'




class OrderMockView(APIView):
    permission_classes = [RBACPermission]
    resource_slug = 'orders'

    def get(self, request):
        data = [
            {"id": 1, "item": "Laptop", "owner_id": request.user.id},
            {"id": 2, "item": "Phone", "owner_id": request.user.id},
        ]
        return Response(data)

    def post(self, request):
        return Response({"msg": "Order created (mock)"}, status=status.HTTP_201_CREATED)