from typing import Any, Dict, List, Optional

from django.contrib.auth import get_user_model

from ...domain.crane_entities import CraneRequestEntity
from ...domain.crane_repositories import ICraneRequestRepository
from ...domain.shared_entities import CraneAttachmentEntity, UserEntity
from ...models import CraneAttachment, CraneRequest
from ...serializers import CraneRequestSerializer
from ..crane_mapper import CraneDataMapper
from ..shared_mapper import SharedDataMapper

User = get_user_model()


class DjangoCraneRequestRepository(ICraneRequestRepository):
    """Django ORM repository persisting CraneRequest and CraneAttachment records."""

    def get_by_id(self, request_id: int) -> Optional[CraneRequestEntity]:
        try:
            req_model = (
                CraneRequest.objects.select_related('requester')
                .prefetch_related('attachments__uploaded_by')
                .get(pk=request_id)
            )
            return CraneDataMapper.crane_request_to_entity(req_model)
        except CraneRequest.DoesNotExist:
            return None

    def list_all(self) -> List[CraneRequestEntity]:
        requests = (
            CraneRequest.objects.select_related('requester')
            .prefetch_related('attachments__uploaded_by')
            .all()
            .order_by('-created_at')
        )
        entities: List[CraneRequestEntity] = []
        for req_model in requests:
            entity = CraneDataMapper.crane_request_to_entity(req_model)
            if entity is not None:
                entities.append(entity)
        return entities

    def save(
        self,
        data: Dict[str, Any],
        partial: bool = False,
        instance_id: Optional[int] = None,
    ) -> CraneRequestEntity:
        if instance_id:
            instance = CraneRequest.objects.get(pk=instance_id)
            serializer = CraneRequestSerializer(instance, data=data, partial=partial)
        else:
            serializer = CraneRequestSerializer(data=data)

        serializer.is_valid(raise_exception=True)
        req_model = serializer.save()
        entity = CraneDataMapper.crane_request_to_entity(req_model)
        if entity is None:
            raise ValueError("Failed to map persisted CraneRequest model to entity.")
        return entity

    def add_attachments(
        self,
        request_id: int,
        files: list,
        uploaded_by_user: Optional[UserEntity],
    ) -> List[CraneAttachmentEntity]:
        req_model = CraneRequest.objects.get(pk=request_id)
        user_model = (
            User.objects.get(pk=uploaded_by_user.id)
            if uploaded_by_user and uploaded_by_user.id
            else None
        )

        created_attachments: List[CraneAttachmentEntity] = []
        for uploaded_file in files:
            att = CraneAttachment.objects.create(
                crane_request=req_model,
                file=uploaded_file,
                title=getattr(uploaded_file, 'name', None),
                uploaded_by=user_model,
            )
            created_attachments.append(SharedDataMapper.attachment_to_entity(att))
        return created_attachments
