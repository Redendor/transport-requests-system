from .crane_mapper import CraneDataMapper
from .shared_mapper import SharedDataMapper
from .transport_mapper import TransportDataMapper


class DataMapper:
    """Compatibility facade exposing shared, transport, and crane ORM-to-entity mappers."""

    user_to_entity = staticmethod(SharedDataMapper.user_to_entity)
    attachment_to_entity = staticmethod(SharedDataMapper.attachment_to_entity)
    cargo_item_to_entity = staticmethod(TransportDataMapper.cargo_item_to_entity)
    joint_request_to_entity = staticmethod(TransportDataMapper.joint_request_to_entity)
    transport_request_to_entity = staticmethod(TransportDataMapper.transport_request_to_entity)
    crane_request_to_entity = staticmethod(CraneDataMapper.crane_request_to_entity)


__all__ = [
    'CraneDataMapper',
    'DataMapper',
    'SharedDataMapper',
    'TransportDataMapper',
]
