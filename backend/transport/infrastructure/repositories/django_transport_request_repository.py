from typing import Any, Dict, List, Optional
from django.contrib.auth import get_user_model

from ...domain.shared_entities import AttachmentEntity, UserEntity
from ...domain.transport_entities import CargoItemEntity, TransportRequestEntity
from ...domain.transport_repositories import ITransportRequestRepository
from ...models import CargoItem, TransportAttachment, TransportRequest
from ...serializers import TransportRequestSerializer
from ..shared_mapper import SharedDataMapper
from ..transport_mapper import TransportDataMapper

User = get_user_model()


def _clean_decimal_value(value: Any) -> Any:
    return None if value == '' else value


class DjangoTransportRequestRepository(ITransportRequestRepository):
    """Django ORM implementation of ITransportRequestRepository."""

    def get_by_id(self, request_id: int) -> Optional[TransportRequestEntity]:
        try:
            req_model = TransportRequest.objects.get(pk=request_id)
            return TransportDataMapper.transport_request_to_entity(req_model)
        except TransportRequest.DoesNotExist:
            return None

    def list_all(self) -> List[TransportRequestEntity]:
        requests = TransportRequest.objects.all().order_by('-created_at')
        return [TransportDataMapper.transport_request_to_entity(r) for r in requests]

    def save(
        self,
        data: Dict[str, Any],
        partial: bool = False,
        instance_id: Optional[int] = None,
    ) -> TransportRequestEntity:
        if instance_id:
            instance = TransportRequest.objects.get(pk=instance_id)
            serializer = TransportRequestSerializer(instance, data=data, partial=partial)
        else:
            serializer = TransportRequestSerializer(data=data)

        serializer.is_valid(raise_exception=True)
        req_model = serializer.save()
        return TransportDataMapper.transport_request_to_entity(req_model)

    def add_cargo_items(
        self,
        transport_request_id: int,
        items_data: List[Dict[str, Any]],
    ) -> List[CargoItemEntity]:
        req_model = TransportRequest.objects.get(pk=transport_request_id)
        created_items = []
        for item in items_data:
            c_item = CargoItem.objects.create(
                transport_request=req_model,
                description=item.get('description'),
                height=_clean_decimal_value(item.get('height')),
                width=_clean_decimal_value(item.get('width')),
                length=_clean_decimal_value(item.get('length')),
                weight=_clean_decimal_value(item.get('weight')),
            )
            created_items.append(TransportDataMapper.cargo_item_to_entity(c_item))
        return created_items

    def replace_cargo_items(
        self,
        transport_request_id: int,
        items_data: List[Dict[str, Any]],
    ) -> List[CargoItemEntity]:
        req_model = TransportRequest.objects.get(pk=transport_request_id)
        req_model.cargo_items.all().delete()
        return self.add_cargo_items(transport_request_id, items_data)

    def add_attachments(
        self,
        request_id: int,
        files: list,
        uploaded_by_user: Optional[UserEntity],
    ) -> List[AttachmentEntity]:
        req_model = TransportRequest.objects.get(pk=request_id)
        user_model = (
            User.objects.get(pk=uploaded_by_user.id)
            if uploaded_by_user and uploaded_by_user.id
            else None
        )

        created_attachments = []
        for f in files:
            att = TransportAttachment.objects.create(
                transport_request=req_model,
                file=f,
                title=f.name,
                uploaded_by=user_model,
            )
            created_attachments.append(SharedDataMapper.attachment_to_entity(att))
        return created_attachments

    def find_by_lis_number(
        self,
        lis_number: str,
        exclude_id: Optional[int] = None,
    ) -> Optional[TransportRequestEntity]:
        qs = TransportRequest.objects.filter(lis_number=lis_number)
        if exclude_id is not None:
            qs = qs.exclude(id=exclude_id)
        return TransportDataMapper.transport_request_to_entity(qs.first())
