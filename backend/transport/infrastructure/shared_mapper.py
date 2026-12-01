from typing import Any, Dict, Optional

from ..domain.shared_entities import AttachmentEntity, UserEntity


class SharedDataMapper:
    """Shared mapper utilities converting Django models into shared domain entities."""

    @staticmethod
    def user_to_entity(user_model) -> Optional[UserEntity]:
        if not user_model:
            return None
        return UserEntity(
            id=user_model.id,
            username=user_model.username,
            email=user_model.email or "",
            first_name=user_model.first_name or "",
            last_name=user_model.last_name or "",
            role=user_model.role or "SOLICITANTE",
            department=user_model.department,
            cost_center=user_model.cost_center,
            is_staff=user_model.is_staff,
            is_superuser=user_model.is_superuser,
        )

    @staticmethod
    def attachment_to_entity(att_model) -> AttachmentEntity:
        transport_req_id = getattr(att_model, 'transport_request_id', None)
        crane_req_id = getattr(att_model, 'crane_request_id', None)
        return AttachmentEntity(
            id=att_model.id,
            request_id=transport_req_id if transport_req_id is not None else crane_req_id,
            transport_request_id=transport_req_id,
            crane_request_id=crane_req_id,
            file_url=att_model.file.url if att_model.file else None,
            title=att_model.title,
            uploaded_by_id=att_model.uploaded_by_id,
            uploaded_by_name=att_model.uploaded_by.first_name if att_model.uploaded_by else None,
            created_at=att_model.created_at,
        )

    @classmethod
    def extract_base_request_kwargs(cls, req_model) -> Dict[str, Any]:
        attachments = (
            [cls.attachment_to_entity(att) for att in req_model.attachments.all()]
            if hasattr(req_model, 'attachments')
            else []
        )
        return {
            'id': req_model.id,
            'requester_id': req_model.requester_id,
            'requester_details': cls.user_to_entity(req_model.requester)
            if hasattr(req_model, 'requester')
            else None,
            'request_type': req_model.request_type,
            'origin': req_model.origin,
            'destination': req_model.destination,
            'travel_date': req_model.travel_date,
            'reason': req_model.reason,
            'contact_pickup_name': req_model.contact_pickup_name,
            'contact_pickup_phone': req_model.contact_pickup_phone,
            'cost_center': req_model.cost_center,
            'origin_company': req_model.origin_company,
            'origin_cep': req_model.origin_cep,
            'origin_street': req_model.origin_street,
            'origin_number': req_model.origin_number,
            'origin_neighborhood': req_model.origin_neighborhood,
            'initial_quote_value': float(req_model.initial_quote_value)
            if req_model.initial_quote_value is not None
            else None,
            'obtained_quote_value': float(req_model.obtained_quote_value)
            if req_model.obtained_quote_value is not None
            else None,
            'status': req_model.status,
            'rejection_reason': req_model.rejection_reason,
            'created_at': req_model.created_at,
            'updated_at': req_model.updated_at,
            'attachments': attachments,
        }
