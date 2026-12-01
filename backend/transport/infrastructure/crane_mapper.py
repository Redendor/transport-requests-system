from typing import Optional

from ..domain.crane_entities import CraneRequestEntity
from .shared_mapper import SharedDataMapper


class CraneDataMapper:
    """Maps CraneRequest ORM instances to CraneRequestEntity domain objects."""

    @classmethod
    def crane_request_to_entity(cls, req_model) -> Optional[CraneRequestEntity]:
        if not req_model:
            return None

        base_kwargs = SharedDataMapper.extract_base_request_kwargs(req_model)
        return CraneRequestEntity(
            **base_kwargs,
            equipment_type=req_model.equipment_type,
            equipment_capacity=req_model.equipment_capacity,
            crane_details=req_model.crane_details,
            total_volume=req_model.total_volume,
            total_weight=req_model.total_weight,
            equipment_value=(
                float(req_model.equipment_value)
                if req_model.equipment_value is not None
                else None
            ),
            quote_attachment=(
                req_model.quote_attachment.url
                if req_model.quote_attachment
                else None
            ),
        )
