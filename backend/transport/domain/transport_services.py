from abc import ABC, abstractmethod
from typing import Optional, Tuple

from .transport_entities import TransportRequestEntity


class IEmailService(ABC):
    """Domain service interface for dispatching carrier transport emails."""

    @abstractmethod
    def send_carrier_dispatch_email(
        self,
        transport_request: TransportRequestEntity,
        to_emails: str,
        cc_emails: Optional[str] = None,
        custom_notes: str = "",
    ) -> Tuple[bool, str]:
        pass
