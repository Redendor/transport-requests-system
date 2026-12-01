from typing import Optional, Tuple

from ...domain.transport_entities import TransportRequestEntity
from ...domain.transport_services import IEmailService
from ...email_service import send_carrier_dispatch_email
from ...models import TransportRequest

class DjangoEmailService(IEmailService):
    def send_carrier_dispatch_email(
        self,
        transport_request: TransportRequestEntity,
        to_emails: str,
        cc_emails: Optional[str] = None,
        custom_notes: str = ""
    ) -> Tuple[bool, str]:
        
        if not transport_request or not transport_request.id:
            return False, "Solicitação inválida."

        try:
            req_model = TransportRequest.objects.get(pk=transport_request.id)
            return send_carrier_dispatch_email(
                transport_request=req_model,
                to_emails=to_emails,
                cc_emails=cc_emails,
                custom_notes=custom_notes
            )
        except Exception as e:
            return False, str(e)
