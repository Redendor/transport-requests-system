from .crane_entities import CraneRequestEntity
from .shared_repositories import IBaseRequestRepository


class ICraneRequestRepository(IBaseRequestRepository[CraneRequestEntity]):
    """Segregated repository contract for Munck / Guindaste request persistence."""
