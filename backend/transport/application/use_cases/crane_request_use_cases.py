from typing import Any, Dict, List, Optional

from ...domain.crane_entities import CraneRequestEntity
from ...domain.crane_repositories import ICraneRequestRepository
from ...domain.shared_entities import UserEntity


class ListCraneRequestsUseCase:
    """Use case to list Munck / Guindaste requests, optionally filtered by equipment type."""

    def __init__(self, repo: ICraneRequestRepository):
        self.repo = repo

    def execute(self, equipment_type: Optional[str] = None) -> List[CraneRequestEntity]:
        requests = self.repo.list_all()
        if equipment_type and equipment_type.strip():
            needle = equipment_type.strip().lower()
            requests = [
                req for req in requests
                if needle in (req.equipment_type or "").lower()
            ]
        return requests


class CreateCraneRequestUseCase:
    """Use case to create a Munck / Guindaste request and attach uploaded files."""

    def __init__(self, repo: ICraneRequestRepository):
        self.repo = repo

    def execute(
        self,
        request_data: Dict[str, Any],
        attachments_files: Optional[list] = None,
        executing_user: Optional[UserEntity] = None,
    ) -> CraneRequestEntity:
        data = dict(request_data)
        data['request_type'] = 'GUINDASTE'
        if not data.get('requester') and executing_user and executing_user.id:
            data['requester'] = executing_user.id

        saved_entity = self.repo.save(data)

        if attachments_files and saved_entity.id:
            self.repo.add_attachments(saved_entity.id, attachments_files, executing_user)

        return self.repo.get_by_id(saved_entity.id) or saved_entity


class UpdateCraneRequestUseCase:
    """Use case to update a Munck / Guindaste request and append uploaded files."""

    def __init__(self, repo: ICraneRequestRepository):
        self.repo = repo

    def execute(
        self,
        request_id: int,
        request_data: Dict[str, Any],
        partial: bool = False,
        attachments_files: Optional[list] = None,
        executing_user: Optional[UserEntity] = None,
    ) -> CraneRequestEntity:
        data = dict(request_data)
        if not partial or 'request_type' in data:
            data['request_type'] = 'GUINDASTE'

        updated_entity = self.repo.save(data, partial=partial, instance_id=request_id)

        if attachments_files and updated_entity.id:
            self.repo.add_attachments(updated_entity.id, attachments_files, executing_user)

        return self.repo.get_by_id(updated_entity.id) or updated_entity
