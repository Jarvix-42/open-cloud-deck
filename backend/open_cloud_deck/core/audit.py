import logging
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from typing import Any


@dataclass(frozen=True, slots=True)
class AuditEvent:
    action: str
    resource_type: str
    resource_id: str
    outcome: str
    actor: str = "local-user"
    details: dict[str, Any] | None = None
    occurred_at: datetime = field(default_factory=lambda: datetime.now(UTC))


class AuditLogger:
    """Initial append-only audit sink.

    Phase 1 writes structured events to the process log. A persistent audit
    repository can implement the same interface without changing plugins.
    """

    def __init__(self) -> None:
        self._logger = logging.getLogger("open_cloud_deck.audit")

    def record(self, event: AuditEvent) -> None:
        payload = asdict(event)
        payload["occurred_at"] = event.occurred_at.isoformat()
        self._logger.info("audit_event", extra={"audit": payload})
