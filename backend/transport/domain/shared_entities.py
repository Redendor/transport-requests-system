from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class UserEntity:
    """Domain entity representing an authenticated system user."""

    id: Optional[int] = None
    username: str = ""
    email: str = ""
    first_name: str = ""
    last_name: str = ""
    role: str = "SOLICITANTE"
    department: Optional[str] = None
    cost_center: Optional[str] = None
    is_staff: bool = False
    is_superuser: bool = False

    def is_admin(self) -> bool:
        return self.role == 'ADMINISTRADOR' or self.is_superuser

    def is_controller(self) -> bool:
        return self.role == 'CONTROLADOR' or self.is_admin()


@dataclass
class AttachmentEntity:
    """Domain entity representing a file attachment linked to a request."""

    id: Optional[int] = None
    request_id: Optional[int] = None
    transport_request_id: Optional[int] = None
    crane_request_id: Optional[int] = None
    file_url: Optional[str] = None
    title: Optional[str] = None
    uploaded_by_id: Optional[int] = None
    uploaded_by_name: Optional[str] = None
    created_at: Optional[datetime] = None


TransportAttachmentEntity = AttachmentEntity
CraneAttachmentEntity = AttachmentEntity


@dataclass
class BaseOperationRequestEntity:
    """Base domain entity sharing fields common to Transport and Crane requests."""

    id: Optional[int] = None
    requester_id: Optional[int] = None
    requester_details: Optional[UserEntity] = None
    request_type: str = ""
    origin: Optional[str] = None
    destination: Optional[str] = None
    travel_date: Optional[datetime] = None
    reason: Optional[str] = None

    contact_pickup_name: Optional[str] = None
    contact_pickup_phone: Optional[str] = None
    cost_center: Optional[str] = None

    origin_company: Optional[str] = None
    origin_cep: Optional[str] = None
    origin_street: Optional[str] = None
    origin_number: Optional[str] = None
    origin_neighborhood: Optional[str] = None

    initial_quote_value: Optional[float] = None
    obtained_quote_value: Optional[float] = None

    status: str = "PENDING"
    rejection_reason: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    attachments: List[AttachmentEntity] = field(default_factory=list)
