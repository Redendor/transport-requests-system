from abc import ABC, abstractmethod
from typing import Any, Dict, Generic, List, Optional, TypeVar

from .shared_entities import AttachmentEntity, BaseOperationRequestEntity, UserEntity

TRequestEntity = TypeVar('TRequestEntity', bound=BaseOperationRequestEntity)


class IUserRepository(ABC):
    """Repository interface for user persistence."""

    @abstractmethod
    def get_by_id(self, user_id: int) -> Optional[UserEntity]:
        pass

    @abstractmethod
    def list_all(self) -> List[UserEntity]:
        pass

    @abstractmethod
    def create_user(self, user_data: Dict[str, Any]) -> UserEntity:
        pass

    @abstractmethod
    def update_user(self, user_id: int, user_data: Dict[str, Any]) -> UserEntity:
        pass


class IBaseRequestRepository(ABC, Generic[TRequestEntity]):
    """Segregated base repository contract shared across operation request types."""

    @abstractmethod
    def get_by_id(self, request_id: int) -> Optional[TRequestEntity]:
        pass

    @abstractmethod
    def list_all(self) -> List[TRequestEntity]:
        pass

    @abstractmethod
    def save(
        self,
        data: Dict[str, Any],
        partial: bool = False,
        instance_id: Optional[int] = None,
    ) -> TRequestEntity:
        pass

    @abstractmethod
    def add_attachments(
        self,
        request_id: int,
        files: list,
        uploaded_by_user: Optional[UserEntity],
    ) -> List[AttachmentEntity]:
        pass
