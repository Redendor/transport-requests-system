from typing import Any, Dict, Iterable, Tuple


class BasePayloadCleaner:
    """Normalizes incoming request payloads by stripping relation keys and blank nullable fields."""

    COMMON_NULLABLE_FIELDS: Tuple[str, ...] = (
        'travel_date',
        'initial_quote_value',
        'obtained_quote_value',
        'rejection_reason',
        'contact_pickup_name',
        'contact_pickup_phone',
        'origin_company',
        'origin_cep',
        'origin_street',
        'origin_number',
        'origin_neighborhood',
        'origin',
        'destination',
        'reason',
        'cost_center',
    )
    EXTRA_NULLABLE_FIELDS: Tuple[str, ...] = ()
    FIELDS_TO_STRIP: Tuple[str, ...] = ('attachments',)

    def get_nullable_fields(self) -> Iterable[str]:
        return (*self.COMMON_NULLABLE_FIELDS, *self.EXTRA_NULLABLE_FIELDS)

    def get_fields_to_strip(self) -> Iterable[str]:
        return self.FIELDS_TO_STRIP

    def clean(self, raw_data: Any) -> Dict[str, Any]:
        if hasattr(raw_data, 'dict'):
            data = raw_data.dict()
        elif hasattr(raw_data, 'copy'):
            data = raw_data.copy()
        else:
            data = dict(raw_data)

        for field_name in self.get_fields_to_strip():
            data.pop(field_name, None)

        nullable = set(self.get_nullable_fields())
        cleaned: Dict[str, Any] = {}
        for key, value in data.items():
            if key in nullable and (value == '' or value is None):
                cleaned[key] = None
            else:
                cleaned[key] = value

        return cleaned


class TransportPayloadCleaner(BasePayloadCleaner):
    """Payload cleaner tailored for TransportRequest endpoints."""

    FIELDS_TO_STRIP: Tuple[str, ...] = ('attachments', 'cargo_items')
    EXTRA_NULLABLE_FIELDS: Tuple[str, ...] = (
        'delivery_date',
        'value',
        'cargo_height',
        'cargo_width',
        'cargo_length',
        'cargo_weight',
        'lis_number',
        'carrier',
        'vehicle_type',
        'truck_type',
        'cargo_size',
        'load_unload_time',
        'driver_name',
        'contact_delivery_name',
        'contact_delivery_phone',
        'destination_company',
        'destination_cep',
        'destination_street',
        'destination_number',
        'destination_neighborhood',
    )


class CranePayloadCleaner(BasePayloadCleaner):
    """Payload cleaner tailored for CraneRequest (Munck / Guindaste) endpoints."""

    EXTRA_NULLABLE_FIELDS: Tuple[str, ...] = (
        'equipment_type',
        'equipment_capacity',
        'crane_details',
        'total_volume',
        'total_weight',
        'equipment_value',
    )
