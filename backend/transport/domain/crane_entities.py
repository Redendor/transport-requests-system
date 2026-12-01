from dataclasses import dataclass
from typing import Optional

from .shared_entities import BaseOperationRequestEntity


@dataclass
class CraneRequestEntity(BaseOperationRequestEntity):
    """Domain entity representing a Munck / Guindaste lifting or removal request."""

    request_type: str = "GUINDASTE"
    equipment_type: Optional[str] = None
    equipment_capacity: Optional[str] = None
    crane_details: Optional[str] = None
    total_volume: Optional[str] = None
    total_weight: Optional[str] = None
    equipment_value: Optional[float] = None
    quote_attachment: Optional[str] = None

    def is_munck(self) -> bool:
        """Return True when the requested equipment is a Munck truck."""
        return "munck" in (self.equipment_type or "").lower()

    def has_quote_info(self) -> bool:
        """Return True when quote values or quote/rigging attachments are present."""
        return bool(
            self.quote_attachment
            or self.attachments
            or self.initial_quote_value is not None
            or self.obtained_quote_value is not None
        )
