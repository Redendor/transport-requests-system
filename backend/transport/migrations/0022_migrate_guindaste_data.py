from django.db import migrations


def migrate_guindaste_to_crane(apps, schema_editor):
    TransportRequest = apps.get_model('transport', 'TransportRequest')
    TransportAttachment = apps.get_model('transport', 'TransportAttachment')
    CraneRequest = apps.get_model('transport', 'CraneRequest')
    CraneAttachment = apps.get_model('transport', 'CraneAttachment')

    guindaste_requests = TransportRequest.objects.filter(request_type='GUINDASTE')
    for req in guindaste_requests:
        crane = CraneRequest.objects.create(
            id=req.id,
            requester_id=req.requester_id,
            request_type='GUINDASTE',
            origin=req.origin,
            destination=req.destination,
            travel_date=req.travel_date,
            reason=req.reason,
            contact_pickup_name=req.contact_pickup_name,
            contact_pickup_phone=req.contact_pickup_phone,
            cost_center=req.cost_center,
            origin_company=req.origin_company,
            origin_cep=req.origin_cep,
            origin_street=req.origin_street,
            origin_number=req.origin_number,
            origin_neighborhood=req.origin_neighborhood,
            initial_quote_value=req.initial_quote_value,
            obtained_quote_value=req.obtained_quote_value,
            status=req.status,
            rejection_reason=req.rejection_reason,
            equipment_type=req.equipment_type,
            equipment_capacity=req.equipment_capacity,
            crane_details=req.crane_details,
            total_volume=req.total_volume,
            total_weight=req.total_weight,
            equipment_value=req.equipment_value,
            quote_attachment=req.quote_attachment.name if req.quote_attachment else '',
        )
        CraneRequest.objects.filter(pk=crane.pk).update(
            created_at=req.created_at,
            updated_at=req.updated_at,
        )

        for att in TransportAttachment.objects.filter(transport_request_id=req.id):
            c_att = CraneAttachment.objects.create(
                crane_request_id=crane.id,
                file=att.file.name if att.file else '',
                title=att.title,
                uploaded_by_id=att.uploaded_by_id,
            )
            CraneAttachment.objects.filter(pk=c_att.pk).update(created_at=att.created_at)

    guindaste_requests.delete()


def migrate_crane_to_guindaste(apps, schema_editor):
    TransportRequest = apps.get_model('transport', 'TransportRequest')
    TransportAttachment = apps.get_model('transport', 'TransportAttachment')
    CraneRequest = apps.get_model('transport', 'CraneRequest')
    CraneAttachment = apps.get_model('transport', 'CraneAttachment')

    for crane in CraneRequest.objects.all():
        req = TransportRequest.objects.create(
            id=crane.id,
            requester_id=crane.requester_id,
            request_type='GUINDASTE',
            origin=crane.origin,
            destination=crane.destination,
            travel_date=crane.travel_date,
            reason=crane.reason,
            contact_pickup_name=crane.contact_pickup_name,
            contact_pickup_phone=crane.contact_pickup_phone,
            cost_center=crane.cost_center,
            origin_company=crane.origin_company,
            origin_cep=crane.origin_cep,
            origin_street=crane.origin_street,
            origin_number=crane.origin_number,
            origin_neighborhood=crane.origin_neighborhood,
            initial_quote_value=crane.initial_quote_value,
            obtained_quote_value=crane.obtained_quote_value,
            status=crane.status,
            rejection_reason=crane.rejection_reason,
            equipment_type=crane.equipment_type,
            equipment_capacity=crane.equipment_capacity,
            crane_details=crane.crane_details,
            total_volume=crane.total_volume,
            total_weight=crane.total_weight,
            equipment_value=crane.equipment_value,
            quote_attachment=crane.quote_attachment.name if crane.quote_attachment else '',
        )
        TransportRequest.objects.filter(pk=req.pk).update(
            created_at=crane.created_at,
            updated_at=crane.updated_at,
        )

        for att in CraneAttachment.objects.filter(crane_request_id=crane.id):
            t_att = TransportAttachment.objects.create(
                transport_request_id=req.id,
                file=att.file.name if att.file else '',
                title=att.title,
                uploaded_by_id=att.uploaded_by_id,
            )
            TransportAttachment.objects.filter(pk=t_att.pk).update(created_at=att.created_at)

    CraneRequest.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ('transport', '0021_add_cranerequest_craneattachment'),
    ]

    operations = [
        migrations.RunPython(migrate_guindaste_to_crane, reverse_code=migrate_crane_to_guindaste),
    ]
