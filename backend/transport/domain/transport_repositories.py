from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from .shared_repositories import IBaseRequestRepository
from .transport_entities import CargoItemEntity, JointRequestEntity, TransportRequestEntity


class ITransportRequestRepository(IBaseRequestRepository[TransportRequestEntity]):
    """Repository interface for TransportRequest persistence and transport-specific queries."""

    @abstractmethod
    def add_cargo_items(
        self,
        transport_request_id: int,
        items_data: List[Dict[str, Any]],
    ) -> List[CargoItemEntity]:
        pass

    @abstractmethod
    def replace_cargo_items(
        self,
        transport_request_id: int,
        items_data: List[Dict[str, Any]],
    ) -> List[CargoItemEntity]:
        pass

    @abstractmethod
    def find_by_lis_number(
        self,
        lis_number: str,
        exclude_id: Optional[int] = None,
    ) -> Optional[TransportRequestEntity]:
        pass


class IJointRequestRepository(ABC):
    """Repository interface for JointRequest persistence."""

    @abstractmethod
    def get_by_id(self, joint_request_id: int) -> Optional[JointRequestEntity]:
        pass

    @abstractmethod
    def list_all(self) -> List[JointRequestEntity]:
        pass

    @abstractmethod
    def save(
        self,
        data: Dict[str, Any],
        partial: bool = False,
        instance_id: Optional[int] = None,
    ) -> JointRequestEntity:
        pass
