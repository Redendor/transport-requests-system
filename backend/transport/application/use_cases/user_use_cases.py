from typing import Any, Dict, List, Tuple

from ...domain.shared_entities import UserEntity
from ...domain.shared_repositories import IUserRepository
from ..dtos import CreateUserDTO, UpdateUserDTO

class ListUsersUseCase:
    def __init__(self, user_repo: IUserRepository):
        self.user_repo = user_repo

    def execute(self) -> List[UserEntity]:
        return self.user_repo.list_all()

class CreateUserUseCase:
    def __init__(self, user_repo: IUserRepository):
        self.user_repo = user_repo

    def execute(self, executing_user: UserEntity, dto: CreateUserDTO) -> Tuple[bool, Any]:
        if not executing_user.is_admin():
            return False, "Apenas administradores podem criar novos usuários."
        
        user_data = {
            'username': dto.username,
            'email': dto.email,
            'password': dto.password,
            'first_name': dto.first_name,
            'last_name': dto.last_name,
            'department': dto.department,
            'cost_center': dto.cost_center,
            'role': dto.role,
        }
        new_user = self.user_repo.create_user(user_data)
        return True, new_user

class UpdateUserUseCase:
    def __init__(self, user_repo: IUserRepository):
        self.user_repo = user_repo

    def execute(self, executing_user: UserEntity, dto: UpdateUserDTO) -> Tuple[bool, Any]:
        if not executing_user.is_admin():
            return False, "Apenas administradores podem editar usuários."
        
        user_data = {}
        if dto.username is not None: user_data['username'] = dto.username
        if dto.email is not None: user_data['email'] = dto.email
        if dto.first_name is not None: user_data['first_name'] = dto.first_name
        if dto.last_name is not None: user_data['last_name'] = dto.last_name
        if dto.department is not None: user_data['department'] = dto.department
        if dto.cost_center is not None: user_data['cost_center'] = dto.cost_center
        if dto.role is not None: user_data['role'] = dto.role
        if dto.password: user_data['password'] = dto.password

        updated_user = self.user_repo.update_user(dto.user_id, user_data)
        return True, updated_user
