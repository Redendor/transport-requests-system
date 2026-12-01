from typing import Any, Dict, List, Optional
from django.contrib.auth import get_user_model

from ...domain.shared_entities import UserEntity
from ...domain.shared_repositories import IUserRepository
from ..shared_mapper import SharedDataMapper as DataMapper

User = get_user_model()

class DjangoUserRepository(IUserRepository):
    def get_by_id(self, user_id: int) -> Optional[UserEntity]:
        try:
            user_model = User.objects.get(pk=user_id)
            return DataMapper.user_to_entity(user_model)
        except User.DoesNotExist:
            return None

    def list_all(self) -> List[UserEntity]:
        users = User.objects.all().order_by('-date_joined')
        return [DataMapper.user_to_entity(u) for u in users]

    def create_user(self, user_data: Dict[str, Any]) -> UserEntity:
        user = User.objects.create_user(
            username=user_data.get('username'),
            email=user_data.get('email', ''),
            password=user_data.get('password'),
            first_name=user_data.get('first_name', ''),
            last_name=user_data.get('last_name', '')
        )
        user.department = user_data.get('department', '')
        user.cost_center = user_data.get('cost_center', '')
        user.role = user_data.get('role', 'SOLICITANTE')
        user.save()
        return DataMapper.user_to_entity(user)

    def update_user(self, user_id: int, user_data: Dict[str, Any]) -> UserEntity:
        user = User.objects.get(pk=user_id)
        if 'username' in user_data: user.username = user_data['username']
        if 'email' in user_data: user.email = user_data['email']
        if 'first_name' in user_data: user.first_name = user_data['first_name']
        if 'last_name' in user_data: user.last_name = user_data['last_name']
        if 'department' in user_data: user.department = user_data['department']
        if 'cost_center' in user_data: user.cost_center = user_data['cost_center']
        if 'role' in user_data: user.role = user_data['role']
        if user_data.get('password'): user.set_password(user_data['password'])
        user.save()
        return DataMapper.user_to_entity(user)
