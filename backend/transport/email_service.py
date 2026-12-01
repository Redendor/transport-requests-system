import os
import logging
from email.mime.image import MIMEImage
from django.core.mail import EmailMultiAlternatives
from django.conf import settings

logger = logging.getLogger(__name__)

CARRIER_DEFAULT_EMAILS = {
    'Conecta': os.environ.get('DEFAULT_CARRIER_EMAIL', 'dispatch@carrier-example.com'),
    'Conecta São Paulo': os.environ.get('DEFAULT_CARRIER_EMAIL', 'dispatch@carrier-example.com'),
    'Conecta Sertãozinho': os.environ.get('DEFAULT_CARRIER_EMAIL', 'dispatch@carrier-example.com'),
    'Conecta Piracicaba': os.environ.get('DEFAULT_CARRIER_EMAIL', 'dispatch@carrier-example.com'),
    'TransJoi': os.environ.get('DEFAULT_CARRIER_EMAIL', 'dispatch@carrier-example.com'),
    'Rodonaves': os.environ.get('DEFAULT_CARRIER_EMAIL', 'dispatch@carrier-example.com'),
}

class RelatedEmailMultiAlternatives(EmailMultiAlternatives):
    """EmailMultiAlternatives subclass that sets multipart/related for inline attachments on Django 6+."""

    def message(self, *args, **kwargs):
        msg = super().message(*args, **kwargs)
        if self.attachments and msg.get_content_type() == 'multipart/mixed':
            msg.set_type('multipart/related')
        return msg


def get_default_carrier_email(carrier_name):
    if not carrier_name:
        return ''
    return CARRIER_DEFAULT_EMAILS.get(carrier_name, '')

def _format_location_html(label, address):
    if address:
        return f"<div>{label}</div><div style=\"font-size: 11px; color: #475569; margin-top: 2px;\">{address}</div>"
    return label

def _build_item_row_html(origin_cell, dest_cell, travel_date, travel_time, material_val, qty_label, weight, height, length, width):
    return f"""
            <tr>
                <td style="border: 1px solid #cbd5e1; padding: 6px; text-align: center;">{origin_cell}</td>
                <td style="border: 1px solid #cbd5e1; padding: 6px; text-align: center;">{dest_cell}</td>
                <td style="border: 1px solid #cbd5e1; padding: 6px; text-align: center;">{travel_date}</td>
                <td style="border: 1px solid #cbd5e1; padding: 6px; text-align: center;">{travel_time}</td>
                <td style="border: 1px solid #cbd5e1; padding: 6px; text-align: center;">{material_val}</td>
                <td style="border: 1px solid #cbd5e1; padding: 6px; text-align: center;">{qty_label}</td>
                <td style="border: 1px solid #cbd5e1; padding: 6px; text-align: center;">{weight}</td>
                <td style="border: 1px solid #cbd5e1; padding: 6px; text-align: center;">{height}</td>
                <td style="border: 1px solid #cbd5e1; padding: 6px; text-align: center;">{length}</td>
                <td style="border: 1px solid #cbd5e1; padding: 6px; text-align: center;">{width}</td>
            </tr>
            """

def send_carrier_dispatch_email(transport_request, to_emails, cc_emails=None, custom_notes=""):
    """
    Sends a formatted dispatch email to the carrier for a FRACIONADO transport request,
    matching the layout of the RG-LO-006 transport request form.
    """
    if not to_emails:
        return False, "Nenhum e-mail de destinatário informado."

    if isinstance(to_emails, str):
        to_list = [e.strip() for e in to_emails.split(',') if e.strip()]
    else:
        to_list = list(to_emails)

    if isinstance(cc_emails, str):
        cc_list = [e.strip() for e in cc_emails.split(',') if e.strip()]
    elif cc_emails:
        cc_list = list(cc_emails)
    else:
        cc_list = []

    req = transport_request
    req_id = f"#{req.id:04d}"
    requester = req.requester
    req_name = f"{requester.first_name} {requester.last_name}".strip() if requester else "Usuário"
    req_email = requester.email if requester and requester.email else ""
    req_dept = requester.department if requester and requester.department else ""
    req_cost_center = str(req.cost_center).strip() if getattr(req, 'cost_center', None) and str(req.cost_center).strip() else '-'
    
    created_date = req.created_at.strftime('%d/%m/%Y') if req.created_at else ""
    created_time = req.created_at.strftime('%H:%M') if req.created_at else ""
    travel_date = req.travel_date.strftime('%d/%m/%Y') if req.travel_date else ""
    travel_time = req.travel_date.strftime('%H:%M') if req.travel_date else "DISP"
    
    carrier_name = req.carrier or "Transportadora"
    origin_label = f"{req.origin} ({req.origin_company})" if req.origin_company else req.origin
    dest_label = f"{req.destination} ({req.destination_company})" if req.destination_company else req.destination

    origin_addr_parts = [getattr(req, 'origin_street', ''), getattr(req, 'origin_number', ''), getattr(req, 'origin_neighborhood', ''), getattr(req, 'origin_cep', '')]
    origin_addr = ", ".join([str(p).strip() for p in origin_addr_parts if p and str(p).strip()])

    dest_addr_parts = [getattr(req, 'destination_street', ''), getattr(req, 'destination_number', ''), getattr(req, 'destination_neighborhood', ''), getattr(req, 'destination_cep', '')]
    dest_addr = ", ".join([str(p).strip() for p in dest_addr_parts if p and str(p).strip()])

    origin_cell_html = _format_location_html(origin_label, origin_addr)
    dest_cell_html = _format_location_html(dest_label, dest_addr)
    
    material_val = f"R$ {float(req.value):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.') if req.value else "-"

    # Build cargo items rows
    items_rows_html = ""
    items_rows_txt = ""
    
    cargo_items = list(req.cargo_items.all())
    if cargo_items:
        for idx, item in enumerate(cargo_items, 1):
            desc = item.description or f"Volume {idx}"
            h = f"{item.height or '-'}"
            w = f"{item.width or '-'}"
            l = f"{item.length or '-'}"
            wt = f"{item.weight or '-'}"
            items_rows_html += _build_item_row_html(
                origin_cell_html, dest_cell_html, travel_date, travel_time,
                material_val, f"1 ({desc})", wt, h, l, w
            )
            items_rows_txt += f"- Item {idx} ({desc}): Peso {wt} kg | Dimensões: {h} x {w} x {l} cm\n"
    else:
        h = f"{req.cargo_height or '-'}"
        w = f"{req.cargo_width or '-'}"
        l = f"{req.cargo_length or '-'}"
        wt = f"{req.cargo_weight or '-'}"
        items_rows_html += _build_item_row_html(
            origin_cell_html, dest_cell_html, travel_date, travel_time,
            material_val, "1 volume", wt, h, l, w
        )
        items_rows_txt += f"- Volume: Peso {wt} kg | Dimensões: {h} x {w} x {l} cm\n"

    subject = f"Solicitação de Coleta {carrier_name} - REQ {req_id} - {req.origin} > {req.destination}"

    contact_pickup = getattr(req, 'contact_pickup_name', '') or getattr(req, 'contact_name', '') or ''
    contact_phone = getattr(req, 'contact_pickup_phone', '') or getattr(req, 'contact_phone', '') or ''
    contact_info = f"Contato na Coleta: {contact_pickup} {f'({contact_phone})' if contact_phone else ''}".strip() if (contact_pickup or contact_phone) else ""

    obs_info = req.reason or ""

    html_content = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
    body {{ font-family: Arial, sans-serif; color: #1e293b; background-color: #f8fafc; margin: 0; padding: 20px; }}
    .container {{ max-width: 850px; margin: 0 auto; background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 20px; }}
    .header-table {{ width: 100%; border-collapse: collapse; margin-bottom: 15px; }}
    .header-table td {{ border: 1px solid #94a3b8; padding: 8px; vertical-align: middle; }}
    .data-table {{ width: 100%; border-collapse: collapse; margin-bottom: 15px; font-size: 12px; }}
    .data-table th {{ background-color: #f1f5f9; border: 1px solid #cbd5e1; padding: 6px; font-weight: 600; text-align: center; color: #334155; }}
    .data-table td {{ border: 1px solid #cbd5e1; padding: 6px; }}
    .obs-box {{ border: 1px solid #cbd5e1; background: #f8fafc; padding: 10px; border-radius: 4px; font-size: 12px; margin-top: 10px; }}
</style>
</head>
<body>
<div class="container">
    <p style="font-size: 14px; margin-top: 0;"><b>@{carrier_name}</b> Por favor, programar coleta referente à solicitação abaixo:</p>
    
    <table class="header-table">
        <tr>
            <td style="width: 25%; text-align: center;">
                <img src="cid:brand_logo" alt="Logística" style="max-height: 48px; width: auto; display: block; margin: 0 auto;">
            </td>
            <td style="text-align: center; font-size: 16px; font-weight: bold; letter-spacing: 0.5px;">
                SOLICITAÇÃO DE TRANSPORTE DE CARGAS (FRACIONADO)
                <div style="font-size: 12px; color: #005792; margin-top: 4px;">REQ {req_id}</div>
            </td>
            <td style="width: 20%; text-align: center; font-size: 11px; color: #475569;">
                <b>RG-LO-006</b><br>rev.01
            </td>
        </tr>
    </table>

    <div style="background-color: #38bdf8; height: 3px; margin-bottom: 10px;"></div>

    <table class="data-table">
        <tr>
            <th style="width: 18%; text-align: left;">Empresa Solicitante:</th>
            <td style="width: 32%;">{req.origin_company or 'Empresa Solicitante S.A.'}</td>
            <th style="width: 15%; text-align: left;">Depto:</th>
            <td style="width: 35%;">{req_dept or '-'}</td>
        </tr>
        <tr>
            <th style="text-align: left;">Solicitante:</th>
            <td>{req_name} {f'({req_email})' if req_email else ''}</td>
            <th style="text-align: left;">Data / Hora:</th>
            <td>{created_date} às {created_time}</td>
        </tr>
        <tr>
            <th style="text-align: left;">C.c/OS/Diagrama de Rede:</th>
            <td colspan="3">{req_cost_center}</td>
        </tr>
    </table>

    <table class="data-table">
        <thead>
            <tr>
                <th>Origem<br><span style="font-size: 10px; font-weight: normal;">Empresa / Cidade / Endereço</span></th>
                <th>Destino<br><span style="font-size: 10px; font-weight: normal;">Empresa / Cidade / Endereço</span></th>
                <th>Coleta Data</th>
                <th>Hora</th>
                <th>Valor Mercadoria</th>
                <th>Quant. / Volume</th>
                <th>Peso (kg)</th>
                <th>Altura (cm)</th>
                <th>Compr. (cm)</th>
                <th>Largura (cm)</th>
            </tr>
        </thead>
        <tbody>
            {items_rows_html}
        </tbody>
    </table>

    <div class="obs-box">
        <strong style="color: #0f172a; display: block; margin-bottom: 4px;">Descrição do serviço / Observações de Coleta:</strong>
        {f'<div>{contact_info}</div>' if contact_info else ''}
        {f'<div style="margin-top: 4px;"><b>Instruções:</b> {req.reason}</div>' if req.reason else ''}
        {f'<div style="margin-top: 4px;"><b>Observação Adicional:</b> {custom_notes}</div>' if custom_notes else ''}
    </div>

    <div style="margin-top: 20px; font-size: 11px; color: #64748b; text-align: center; border-top: 1px solid #e2e8f0; padding-top: 10px;">
        Este é um e-mail automático gerado pelo Sistema de Gerenciamento de Transportes Corporativos.
    </div>
</div>
</body>
</html>
    """

    origin_txt = f"{origin_label} - {origin_addr}" if origin_addr else origin_label
    dest_txt = f"{dest_label} - {dest_addr}" if dest_addr else dest_label

    plain_text = f"""
SOLICITAÇÃO DE TRANSPORTE DE CARGAS (FRACIONADO) - REQ {req_id}
Transportadora: {carrier_name}

Solicitante: {req_name} ({req_email}) - Depto: {req_dept}
C.c/OS/Diagrama de Rede: {req_cost_center}
Origem: {origin_txt}
Destino: {dest_txt}
Data da Coleta: {travel_date} ({travel_time})
Valor do Material: {material_val}

Volumes / Dimensões:
{items_rows_txt}

{contact_info}
Observações: {obs_info}
{custom_notes}
    """

    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com')
    reply_to_list = [req_email] if req_email else None
    logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'logo.png')
    
    try:
        msg = RelatedEmailMultiAlternatives(
            subject=subject,
            body=plain_text.strip(),
            from_email=from_email,
            to=to_list,
            cc=cc_list,
            reply_to=reply_to_list
        )
        msg.attach_alternative(html_content, "text/html")
        if os.path.exists(logo_path):
            with open(logo_path, 'rb') as logo_file:
                logo_img = MIMEImage(logo_file.read())
            logo_img.add_header('Content-ID', '<brand_logo>')
            logo_img.add_header('Content-Disposition', 'inline', filename='logo.png')
            msg.attach(logo_img)
        msg.send(fail_silently=False)
        logger.info(f"Email sent successfully for REQ {req_id} to {to_list} (CC: {cc_list})")
        return True, "E-mail enviado com sucesso!"
    except Exception as exc:
        logger.error(f"Failed to send email for REQ {req_id}: {exc}")
        return False, str(exc)
