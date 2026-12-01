import os
import json
from typing import Any, Dict, List, Optional, Tuple, Union

from ...domain.shared_entities import UserEntity
from ...domain.transport_entities import TransportRequestEntity
from ...domain.transport_repositories import ITransportRequestRepository
from ...domain.transport_services import IEmailService
from ..dtos import SendEmailDTO


def _parse_cargo_items(
    cargo_items_raw: Optional[Union[str, List[Dict[str, Any]]]],
) -> Optional[List[Dict[str, Any]]]:
    """Parses JSON-encoded or list cargo items payload, returning None when invalid or absent."""
    if not cargo_items_raw:
        return None
    if isinstance(cargo_items_raw, list):
        return cargo_items_raw
    try:
        parsed = json.loads(cargo_items_raw)
        return parsed if isinstance(parsed, list) else None
    except Exception:
        return None


class ListTransportRequestsUseCase:
    """Use case for listing all transport requests."""

    def __init__(self, repo: ITransportRequestRepository):
        self.repo = repo

    def execute(self) -> List[TransportRequestEntity]:
        return self.repo.list_all()


class CreateTransportRequestUseCase:
    """Use case for creating a transport request along with cargo items and attachments."""

    def __init__(self, repo: ITransportRequestRepository):
        self.repo = repo

    def execute(
        self,
        request_data: Dict[str, Any],
        cargo_items_raw: Optional[Union[str, List[Dict[str, Any]]]] = None,
        attachments_files: Optional[list] = None,
        executing_user: Optional[UserEntity] = None,
    ) -> TransportRequestEntity:
        saved_entity = self.repo.save(request_data)

        items = _parse_cargo_items(cargo_items_raw)
        if items is not None and saved_entity.id:
            self.repo.add_cargo_items(saved_entity.id, items)

        if attachments_files and saved_entity.id:
            self.repo.add_attachments(saved_entity.id, attachments_files, executing_user)

        return self.repo.get_by_id(saved_entity.id) or saved_entity


class UpdateTransportRequestUseCase:
    """Use case for updating a transport request, replacing cargo items, and optionally emailing the carrier."""

    def __init__(self, repo: ITransportRequestRepository, email_service: Optional[IEmailService] = None):
        self.repo = repo
        self.email_service = email_service

    def execute(
        self,
        request_id: int,
        request_data: Dict[str, Any],
        partial: bool = False,
        cargo_items_raw: Optional[Union[str, List[Dict[str, Any]]]] = None,
        attachments_files: Optional[list] = None,
        executing_user: Optional[UserEntity] = None,
    ) -> TransportRequestEntity:
        updated_entity = self.repo.save(request_data, partial=partial, instance_id=request_id)

        items = _parse_cargo_items(cargo_items_raw)
        if items is not None and updated_entity.id:
            self.repo.replace_cargo_items(updated_entity.id, items)

        if attachments_files and updated_entity.id:
            self.repo.add_attachments(updated_entity.id, attachments_files, executing_user)

        send_email_flag = request_data.get('send_email')
        email_result = None
        if send_email_flag and str(send_email_flag).lower() in ('true', '1') and self.email_service:
            if updated_entity.can_dispatch_carrier_email():
                email_to = request_data.get('email_to')
                email_cc = request_data.get('email_cc')
                email_notes = request_data.get('email_notes', '')
                if email_to:
                    email_result = self.email_service.send_carrier_dispatch_email(
                        transport_request=updated_entity,
                        to_emails=email_to,
                        cc_emails=email_cc,
                        custom_notes=email_notes,
                    )

        final_entity = self.repo.get_by_id(updated_entity.id) or updated_entity
        if email_result is not None:
            final_entity.email_dispatch_result = email_result
        return final_entity


class SendCarrierDispatchEmailUseCase:
    """Use case for dispatching a carrier email on an existing transport request."""

    def __init__(self, repo: ITransportRequestRepository, email_service: IEmailService):
        self.repo = repo
        self.email_service = email_service

    def execute(self, dto: SendEmailDTO) -> Tuple[bool, str]:
        req_entity = self.repo.get_by_id(dto.request_id)
        if not req_entity:
            return False, "Solicitação de transporte não encontrada."

        return self.email_service.send_carrier_dispatch_email(
            transport_request=req_entity,
            to_emails=dto.email_to,
            cc_emails=dto.email_cc,
            custom_notes=dto.email_notes,
        )


class VerifyLisUseCase:
    """Use case validating a LIS numeric code and checking duplicate links."""

    STATUS_LABELS = {
        'PENDING': 'Pendente',
        'WAITING_OWNER': 'Aguardando Solicitante',
        'APPROVED': 'Aprovado',
        'IN_TRANSIT': 'Em Trânsito',
        'COMPLETED': 'Concluído',
        'REJECTED': 'Rejeitado',
        'CANCELED': 'Cancelado',
    }

    def __init__(self, repo: ITransportRequestRepository):
        self.repo = repo

    def execute(
        self,
        lis_number: str,
        exclude_id: Optional[int] = None,
    ) -> Tuple[int, Dict[str, Any]]:
        cleaned_lis = (lis_number or '').strip()
        if not cleaned_lis:
            return 400, {'valid': False, 'message': 'Número de LIS não informado.'}

        # A LIS só tem números
        digits_only = ''.join(c for c in cleaned_lis if c.isdigit())
        if not digits_only:
            return 400, {'valid': False, 'message': 'O código LIS deve conter apenas números.'}

        parsed_exclude_id: Optional[int] = None
        if isinstance(exclude_id, int) and not isinstance(exclude_id, bool):
            parsed_exclude_id = exclude_id
        elif isinstance(exclude_id, str) and exclude_id.isdigit():
            parsed_exclude_id = int(exclude_id)

        existing = self.repo.find_by_lis_number(digits_only, exclude_id=parsed_exclude_id)
        portal_base = os.environ.get("QUOTATION_PORTAL_URL", "https://portal.example.com/quotation")
        portal_url = f"{portal_base}?act=E&id={digits_only}"

        if existing:
            status_label = self.STATUS_LABELS.get(existing.status, existing.status)
            return 200, {
                'valid': True,
                'already_used': True,
                'lis_number': digits_only,
                'request_id': existing.id,
                'request_status': status_label,
                'portal_url': portal_url,
                'message': (
                    f'Atenção: O código LIS {digits_only} já está vinculado '
                    f'à solicitação #{existing.id} ({status_label}).'
                ),
            }

        return 200, {
            'valid': True,
            'already_used': False,
            'lis_number': digits_only,
            'portal_url': portal_url,
            'message': f'Código LIS {digits_only} verificado e pronto para vinculação.',
        }
