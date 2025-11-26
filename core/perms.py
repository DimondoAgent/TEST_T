from rest_framework import permissions
from .models import User, AccessRule, Role, BusinessElement

class RBACPermission(permissions.BasePermission):
    """
    Кастомный класс проверки прав на основе таблицы AccessRule.
    View должен содержать атрибут 'resource_slug', указывающий, 
    к какому BusinessElement идет обращение.
    """

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        resource_slug = getattr(view, 'resource_slug', None)
        if not resource_slug:
            
            return False
            
        
        if request.user.is_superuser:
            return True

        if not request.user.role:
            return False

        
        try:
            rule = request.user.role.rules.get(element__slug=resource_slug)
        except Exception:
            return False

        
        if request.method in permissions.SAFE_METHODS: # GET, HEAD, OPTIONS
            
            return rule.read_permission or rule.read_all_permission
            
        if request.method == 'POST':
            return rule.create_permission
            
        if request.method in ['PUT', 'PATCH']:
            return rule.update_permission or rule.update_all_permission
            
        if request.method == 'DELETE':
            return rule.delete_permission or rule.delete_all_permission

        return False

    def has_object_permission(self, request, view, obj):
        """
        Вызывается для GET, PUT, DELETE конкретного объекта (detail endpoints).
        Здесь мы различаем 'own' и 'all'.
        """
        if request.user.is_superuser:
            return True

        resource_slug = getattr(view, 'resource_slug', None)
        rule = request.user.role.rules.get(element__slug=resource_slug)

        is_owner = False
        if hasattr(obj, 'owner'):
            is_owner = obj.owner == request.user
        elif hasattr(obj, 'user'):
            is_owner = obj.user == request.user
        elif isinstance(obj, User):
            is_owner = obj == request.user

        if request.method in permissions.SAFE_METHODS:
            if rule.read_all_permission:
                return True
            return rule.read_permission and is_owner

        if request.method in ['PUT', 'PATCH']:
            if rule.update_all_permission:
                return True
            return rule.update_permission and is_owner

        if request.method == 'DELETE':
            if rule.delete_all_permission:
                return True
            return rule.delete_permission and is_owner

        return False