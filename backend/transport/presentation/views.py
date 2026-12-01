from rest_framework import status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ..application.dtos import CreateUserDTO, UpdateUserDTO
from ..application.use_cases.user_use_cases import (
    CreateUserUseCase,
    ListUsersUseCase,
    UpdateUserUseCase,
)
from ..infrastructure.repositories.django_user_repository import DjangoUserRepository
from ..infrastructure.shared_mapper import SharedDataMapper
from ..models import CustomUser
from ..serializers import UserSerializer
from .crane_views import CraneRequestViewSet
from .transport_views import JointRequestViewSet, TransportRequestViewSet


class CustomAuthToken(ObtainAuthToken):
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user_id': user.pk,
            'username': user.username,
            'email': user.email or '',
            'role': user.role,
            'first_name': user.first_name,
            'last_name': user.last_name,
        })


class UserViewSet(viewsets.ModelViewSet):
    queryset = CustomUser.objects.all().order_by('-date_joined')
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user_repo = DjangoUserRepository()
        self.list_use_case = ListUsersUseCase(self.user_repo)
        self.create_use_case = CreateUserUseCase(self.user_repo)
        self.update_use_case = UpdateUserUseCase(self.user_repo)

    def create(self, request, *args, **kwargs):
        executing_user = SharedDataMapper.user_to_entity(request.user)
        dto = CreateUserDTO(
            username=request.data.get('username', ''),
            email=request.data.get('email', ''),
            password=request.data.get('password', ''),
            first_name=request.data.get('first_name', ''),
            last_name=request.data.get('last_name', ''),
            department=request.data.get('department', ''),
            cost_center=request.data.get('cost_center', ''),
            role=request.data.get('role', 'SOLICITANTE'),
        )
        success, result = self.create_use_case.execute(executing_user, dto)
        if not success:
            return Response({'error': result}, status=status.HTTP_403_FORBIDDEN)

        user_model = CustomUser.objects.get(pk=result.id)
        return Response(UserSerializer(user_model).data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        executing_user = SharedDataMapper.user_to_entity(request.user)
        user_obj = self.get_object()
        dto = UpdateUserDTO(
            user_id=user_obj.id,
            username=request.data.get('username'),
            email=request.data.get('email'),
            first_name=request.data.get('first_name'),
            last_name=request.data.get('last_name'),
            department=request.data.get('department'),
            cost_center=request.data.get('cost_center'),
            role=request.data.get('role'),
            password=request.data.get('password'),
        )
        success, result = self.update_use_case.execute(executing_user, dto)
        if not success:
            return Response({'error': result}, status=status.HTTP_403_FORBIDDEN)

        user_model = CustomUser.objects.get(pk=result.id)
        return Response(UserSerializer(user_model).data)


__all__ = [
    'CraneRequestViewSet',
    'CustomAuthToken',
    'JointRequestViewSet',
    'TransportRequestViewSet',
    'UserViewSet',
]
