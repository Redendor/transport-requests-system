from typing import Any, Dict

from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ..application.services.payload_cleaner import CranePayloadCleaner
from ..application.use_cases.crane_request_use_cases import (
    CreateCraneRequestUseCase,
    ListCraneRequestsUseCase,
    UpdateCraneRequestUseCase,
)
from ..infrastructure.repositories.django_crane_request_repository import (
    DjangoCraneRequestRepository,
)
from ..infrastructure.shared_mapper import SharedDataMapper
from ..models import CraneRequest
from ..serializers import CraneRequestSerializer


class CraneRequestViewSet(viewsets.ModelViewSet):
    """REST API ViewSet dedicated to Munck / Guindaste (CraneRequest) operations."""

    queryset = CraneRequest.objects.all().order_by('-created_at')
    serializer_class = CraneRequestSerializer
    permission_classes = [IsAuthenticated]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.repo = DjangoCraneRequestRepository()
        self.payload_cleaner = CranePayloadCleaner()
        self.list_use_case = ListCraneRequestsUseCase(self.repo)
        self.create_use_case = CreateCraneRequestUseCase(self.repo)
        self.update_use_case = UpdateCraneRequestUseCase(self.repo)

    def get_queryset(self):
        qs = (
            CraneRequest.objects.select_related('requester')
            .prefetch_related('attachments__uploaded_by')
            .order_by('-created_at')
        )
        params = getattr(self.request, 'query_params', getattr(self.request, 'GET', {}))
        equipment_type = params.get('equipment_type')
        if equipment_type and equipment_type.strip():
            qs = qs.filter(equipment_type__icontains=equipment_type.strip())
        return qs

    def _prepare_request_data(self, request) -> Dict[str, Any]:
        data = self.payload_cleaner.clean(request.data)
        quote_file = request.FILES.get('quote_attachment')
        if quote_file is not None:
            data['quote_attachment'] = quote_file
        elif 'quote_attachment' in data and isinstance(data['quote_attachment'], str):
            data.pop('quote_attachment', None)
        return data

    def _get_serialized_instance(self, request_id: int) -> CraneRequestSerializer:
        model_instance = (
            CraneRequest.objects.select_related('requester')
            .prefetch_related('attachments__uploaded_by')
            .get(pk=request_id)
        )
        return self.get_serializer(model_instance)

    def create(self, request, *args, **kwargs):
        data = self._prepare_request_data(request)
        executing_user = SharedDataMapper.user_to_entity(request.user)
        files = request.FILES.getlist('attachments')

        created_entity = self.create_use_case.execute(
            request_data=data,
            attachments_files=files,
            executing_user=executing_user,
        )

        serializer = self._get_serialized_instance(created_entity.id)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        data = self._prepare_request_data(request)
        executing_user = SharedDataMapper.user_to_entity(request.user)
        files = request.FILES.getlist('attachments')

        updated_entity = self.update_use_case.execute(
            request_id=instance.id,
            request_data=data,
            partial=partial,
            attachments_files=files,
            executing_user=executing_user,
        )

        serializer = self._get_serialized_instance(updated_entity.id)
        return Response(serializer.data)
