from typing import Any, Dict, List, Optional

from ...domain.transport_entities import JointRequestEntity
from ...domain.transport_repositories import IJointRequestRepository
from ...models import JointRequest
from ...serializers import JointRequestSerializer
from ..transport_mapper import TransportDataMapper as DataMapper

class DjangoJointRequestRepository(IJointRequestRepository):
    def get_by_id(self, joint_request_id: int) -> Optional[JointRequestEntity]:
        try:
            model = JointRequest.objects.get(pk=joint_request_id)
            return DataMapper.joint_request_to_entity(model)
        except JointRequest.DoesNotExist:
            return None

    def list_all(self) -> List[JointRequestEntity]:
        items = JointRequest.objects.all().order_by('created_at')
        return [DataMapper.joint_request_to_entity(item) for item in items]

    def save(self, data: Dict[str, Any], partial: bool = False, instance_id: Optional[int] = None) -> JointRequestEntity:
        if instance_id:
            instance = JointRequest.objects.get(pk=instance_id)
            serializer = JointRequestSerializer(instance, data=data, partial=partial)
        else:
            serializer = JointRequestSerializer(data=data)

        serializer.is_valid(raise_exception=True)
        model = serializer.save()
        return DataMapper.joint_request_to_entity(model)
