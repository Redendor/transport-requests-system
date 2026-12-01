from typing import Any, Dict, List

from ...domain.transport_entities import JointRequestEntity
from ...domain.transport_repositories import IJointRequestRepository

class ListJointRequestsUseCase:
    def __init__(self, repo: IJointRequestRepository):
        self.repo = repo

    def execute(self) -> List[JointRequestEntity]:
        return self.repo.list_all()

class CreateJointRequestUseCase:
    def __init__(self, repo: IJointRequestRepository):
        self.repo = repo

    def execute(self, data: Dict[str, Any]) -> JointRequestEntity:
        return self.repo.save(data)

class UpdateJointRequestUseCase:
    def __init__(self, repo: IJointRequestRepository):
        self.repo = repo

    def execute(self, joint_request_id: int, data: Dict[str, Any], partial: bool = False) -> JointRequestEntity:
        return self.repo.save(data, partial=partial, instance_id=joint_request_id)
