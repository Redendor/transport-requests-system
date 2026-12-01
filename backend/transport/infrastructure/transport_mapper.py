from typing import Optional

from ..domain.transport_entities import (
    CargoItemEntity,
    JointRequestEntity,
    TransportRequestEntity,
)
from .shared_mapper import SharedDataMapper


class TransportDataMapper:
    """Mapper converting transport Django ORM models into transport domain entities."""

    @staticmethod
    def cargo_item_to_entity(item_model) -> CargoItemEntity:
        return CargoItemEntity(
            id=item_model.id,
            transport_request_id=item_model.transport_request_id,
            description=item_model.description,
            height=float(item_model.height) if item_model.height is not None else None,
            width=float(item_model.width) if item_model.width is not None else None,
            length=float(item_model.length) if item_model.length is not None else None,
            weight=float(item_model.weight) if item_model.weight is not None else None,
        )

    @staticmethod
    def joint_request_to_entity(joint_model) -> Optional[JointRequestEntity]:
        if not joint_model:
            return None
        return JointRequestEntity(
            id=joint_model.id,
            transport_request_id=joint_model.transport_request_id,
            requester_id=joint_model.requester_id,
            requester_details=SharedDataMapper.user_to_entity(joint_model.requester)
            if hasattr(joint_model, 'requester')
            else None,
            reason=joint_model.reason or "",
            departure_time=joint_model.departure_time,
            cargo_type=joint_model.cargo_type,
            total_weight=joint_model.total_weight,
            cargo_ready=joint_model.cargo_ready,
            status=joint_model.status,
            created_at=joint_model.created_at,
        )

    @classmethod
    def transport_request_to_entity(cls, req_model) -> Optional[TransportRequestEntity]:
        if not req_model:
            return None

        base_kwargs = SharedDataMapper.extract_base_request_kwargs(req_model)
        cargo_items = (
            [cls.cargo_item_to_entity(item) for item in req_model.cargo_items.all()]
            if hasattr(req_model, 'cargo_items')
            else []
        )
        joint_requests = (
            [cls.joint_request_to_entity(j) for j in req_model.joint_requests.all()]
            if hasattr(req_model, 'joint_requests')
            else []
        )

        return TransportRequestEntity(
            **base_kwargs,
            vehicle_type=req_model.vehicle_type,
            contact_delivery_name=req_model.contact_delivery_name,
            contact_delivery_phone=req_model.contact_delivery_phone,
            load_unload_time=req_model.load_unload_time,
            truck_type=req_model.truck_type,
            cargo_size=req_model.cargo_size,
            value=float(req_model.value) if req_model.value is not None else None,
            cargo_height=float(req_model.cargo_height) if req_model.cargo_height is not None else None,
            cargo_width=float(req_model.cargo_width) if req_model.cargo_width is not None else None,
            cargo_length=float(req_model.cargo_length) if req_model.cargo_length is not None else None,
            cargo_weight=float(req_model.cargo_weight) if req_model.cargo_weight is not None else None,
            destination_company=req_model.destination_company,
            destination_cep=req_model.destination_cep,
            destination_street=req_model.destination_street,
            destination_number=req_model.destination_number,
            destination_neighborhood=req_model.destination_neighborhood,
            carrier=req_model.carrier,
            delivery_date=req_model.delivery_date,
            lis_number=req_model.lis_number,
            driver_name=req_model.driver_name,
            cargo_items=cargo_items,
            joint_requests=joint_requests,
        )
