from django.conf import settings
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ..application.dtos import SendEmailDTO
from ..application.services.payload_cleaner import TransportPayloadCleaner
from ..application.use_cases.joint_request_use_cases import (
    CreateJointRequestUseCase,
    ListJointRequestsUseCase,
    UpdateJointRequestUseCase,
)
from ..application.use_cases.transport_request_use_cases import (
    CreateTransportRequestUseCase,
    ListTransportRequestsUseCase,
    SendCarrierDispatchEmailUseCase,
    UpdateTransportRequestUseCase,
    VerifyLisUseCase,
)
from ..infrastructure.repositories.django_joint_request_repository import (
    DjangoJointRequestRepository,
)
from ..infrastructure.repositories.django_transport_request_repository import (
    DjangoTransportRequestRepository,
)
from ..infrastructure.services.django_email_service import DjangoEmailService
from ..infrastructure.shared_mapper import SharedDataMapper
from ..models import CraneRequest, JointRequest, TransportRequest
from ..serializers import JointRequestSerializer, TransportRequestSerializer
from .crane_views import CraneRequestViewSet


class TransportRequestViewSet(viewsets.ModelViewSet):
    """REST ViewSet managing cargo transport requests (Fracionado, Dedicado, and Frota)."""

    queryset = TransportRequest.objects.all().order_by('-created_at')
    serializer_class = TransportRequestSerializer
    permission_classes = [IsAuthenticated]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.repo = DjangoTransportRequestRepository()
        self.email_service = DjangoEmailService()
        self.payload_cleaner = TransportPayloadCleaner()
        self.list_use_case = ListTransportRequestsUseCase(self.repo)
        self.create_use_case = CreateTransportRequestUseCase(self.repo)
        self.update_use_case = UpdateTransportRequestUseCase(self.repo, self.email_service)
        self.send_email_use_case = SendCarrierDispatchEmailUseCase(self.repo, self.email_service)
        self.verify_lis_use_case = VerifyLisUseCase(self.repo)

    def _is_crane_request(self, request) -> bool:
        params = getattr(request, 'query_params', getattr(request, 'GET', {}))
        if params.get('system') == 'guindaste' or params.get('request_type') == 'GUINDASTE':
            return True
        if request.method in ('POST', 'PUT', 'PATCH'):
            try:
                return request.data.get('request_type') == 'GUINDASTE'
            except Exception:
                return False
        return False

    def _is_crane_detail_target(self, request, pk) -> bool:
        if self._is_crane_request(request):
            return True
        if pk is not None and str(pk).isdigit():
            pk_int = int(pk)
            if not TransportRequest.objects.filter(pk=pk_int).exists():
                return CraneRequest.objects.filter(pk=pk_int).exists()
        return False

    def _delegate_to_crane(self, action_name: str, request, *args, **kwargs):
        crane_view = CraneRequestViewSet()
        crane_view.request = request
        crane_view.args = args
        crane_view.kwargs = kwargs
        crane_view.format_kwarg = getattr(self, 'format_kwarg', None)
        crane_view.action = action_name
        crane_view.action_map = {request.method.lower(): action_name}
        return getattr(crane_view, action_name)(request, *args, **kwargs)

    def get_queryset(self):
        qs = TransportRequest.objects.all().order_by('-created_at')
        params = getattr(self.request, 'query_params', getattr(self.request, 'GET', {}))
        req_type = params.get('request_type')
        if req_type:
            qs = qs.filter(request_type=req_type)
        return qs

    def list(self, request, *args, **kwargs):
        if self._is_crane_request(request):
            return self._delegate_to_crane('list', request, *args, **kwargs)
        return super().list(request, *args, **kwargs)

    def retrieve(self, request, *args, **kwargs):
        if self._is_crane_detail_target(request, kwargs.get('pk')):
            return self._delegate_to_crane('retrieve', request, *args, **kwargs)
        return super().retrieve(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        if self._is_crane_request(request):
            return self._delegate_to_crane('create', request, *args, **kwargs)

        cargo_items_data = request.data.get('cargo_items')
        data = self.payload_cleaner.clean(request.data)

        executing_user = SharedDataMapper.user_to_entity(request.user)
        files = request.FILES.getlist('attachments')

        created_entity = self.create_use_case.execute(
            request_data=data,
            cargo_items_raw=cargo_items_data,
            attachments_files=files,
            executing_user=executing_user,
        )

        model_instance = TransportRequest.objects.get(pk=created_entity.id)
        serializer = self.get_serializer(model_instance)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def update(self, request, *args, **kwargs):
        if self._is_crane_detail_target(request, kwargs.get('pk')):
            partial = kwargs.get('partial', False)
            action_name = 'partial_update' if partial else 'update'
            return self._delegate_to_crane(action_name, request, *args, **kwargs)

        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        executing_user = SharedDataMapper.user_to_entity(request.user)
        files = request.FILES.getlist('attachments')

        cargo_items_data = request.data.get('cargo_items')
        data = self.payload_cleaner.clean(request.data)

        updated_entity = self.update_use_case.execute(
            request_id=instance.id,
            request_data=data,
            partial=partial,
            cargo_items_raw=cargo_items_data,
            attachments_files=files,
            executing_user=executing_user,
        )

        model_instance = TransportRequest.objects.get(pk=updated_entity.id)
        if getattr(model_instance, '_prefetched_objects_cache', None):
            model_instance._prefetched_objects_cache = {}

        serializer = self.get_serializer(model_instance)
        res_data = dict(serializer.data)
        if hasattr(updated_entity, 'email_dispatch_result') and updated_entity.email_dispatch_result is not None:
            email_ok, email_msg = updated_entity.email_dispatch_result
            res_data['email_dispatched'] = email_ok
            res_data['email_message'] = email_msg
            res_data['email_backend'] = getattr(settings, 'EMAIL_BACKEND', '')
        return Response(res_data)

    def destroy(self, request, *args, **kwargs):
        if self._is_crane_detail_target(request, kwargs.get('pk')):
            return self._delegate_to_crane('destroy', request, *args, **kwargs)
        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=['post'])
    def send_email(self, request, pk=None):
        dto = SendEmailDTO(
            request_id=int(pk),
            email_to=request.data.get('email_to', ''),
            email_cc=request.data.get('email_cc'),
            email_notes=request.data.get('email_notes', ''),
        )
        success, msg = self.send_email_use_case.execute(dto)
        if success:
            return Response({'status': 'ok', 'message': msg})
        return Response({'status': 'error', 'message': msg}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def verify_lis(self, request):
        lis_number = request.query_params.get('lis_number', '')
        raw_exclude_id = request.query_params.get('exclude_id')
        exclude_id = int(raw_exclude_id) if raw_exclude_id and raw_exclude_id.isdigit() else None
        http_status, payload = self.verify_lis_use_case.execute(
            lis_number=lis_number,
            exclude_id=exclude_id,
        )
        return Response(payload, status=http_status)


class JointRequestViewSet(viewsets.ModelViewSet):
    """REST ViewSet managing joint/shared cargo requests linked to a transport route."""

    queryset = JointRequest.objects.all().order_by('created_at')
    serializer_class = JointRequestSerializer
    permission_classes = [IsAuthenticated]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.repo = DjangoJointRequestRepository()
        self.list_use_case = ListJointRequestsUseCase(self.repo)
        self.create_use_case = CreateJointRequestUseCase(self.repo)
        self.update_use_case = UpdateJointRequestUseCase(self.repo)
