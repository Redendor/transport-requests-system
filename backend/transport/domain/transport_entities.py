from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Tuple

from .shared_entities import BaseOperationRequestEntity, TransportAttachmentEntity, UserEntity


@dataclass
class CargoItemEntity:
    """Domain entity representing an individual cargo volume on a transport request."""

    id: Optional[int] = None
    transport_request_id: Optional[int] = None
    description: Optional[str] = None
    height: Optional[float] = None
    width: Optional[float] = None
    length: Optional[float] = None
    weight: Optional[float] = None


@dataclass
class JointRequestEntity:
    """Domain entity representing a joint/shared cargo request attached to a route."""

    id: Optional[int] = None
    transport_request_id: Optional[int] = None
    requester_id: Optional[int] = None
    requester_details: Optional[UserEntity] = None
    reason: str = ""
    departure_time: Optional[str] = None
    cargo_type: Optional[str] = None
    total_weight: Optional[str] = None
    cargo_ready: bool = False
    status: str = "WAITING_OWNER"
    created_at: Optional[datetime] = None


@dataclass
class TransportRequestEntity(BaseOperationRequestEntity):
    """Domain entity representing a cargo transport request (Fracionado, Dedicado, or Frota)."""

    request_type: str = "DEDICADO"

    vehicle_type: Optional[str] = None
    contact_delivery_name: Optional[str] = None
    contact_delivery_phone: Optional[str] = None
    load_unload_time: Optional[str] = None

    truck_type: Optional[str] = None
    cargo_size: Optional[str] = None
    value: Optional[float] = None

    cargo_height: Optional[float] = None
    cargo_width: Optional[float] = None
    cargo_length: Optional[float] = None
    cargo_weight: Optional[float] = None

    destination_company: Optional[str] = None
    destination_cep: Optional[str] = None
    destination_street: Optional[str] = None
    destination_number: Optional[str] = None
    destination_neighborhood: Optional[str] = None

    carrier: Optional[str] = None
    delivery_date: Optional[datetime] = None
    lis_number: Optional[str] = None
    driver_name: Optional[str] = None

    cargo_items: List[CargoItemEntity] = field(default_factory=list)
    joint_requests: List[JointRequestEntity] = field(default_factory=list)
    email_dispatch_result: Optional[Tuple[bool, str]] = None

    def can_dispatch_carrier_email(self) -> bool:
        return self.status == 'APPROVED' and self.request_type == 'FRACIONADO'
