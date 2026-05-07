import uuid
from typing import Dict, List

from sqlalchemy.orm import Session

from src.models.config_entry import ServiceConfig


class ConfigRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_for_service_env(self, service_id: str, environment: str) -> List[ServiceConfig]:
        return (
            self.db.query(ServiceConfig)
            .filter(
                ServiceConfig.service_id == service_id,
                ServiceConfig.environment == environment,
            )
            .all()
        )

    def bulk_set(self, service_id: str, environment: str, configs: Dict[str, str]) -> None:
        """
        Upsert key-value pairs for a service+environment. Existing keys are
        updated in-place; new keys are inserted. Keys not present in the
        incoming dict are left untouched.
        """
        existing = {
            c.key: c
            for c in self.get_for_service_env(service_id, environment)
        }
        for key, value in configs.items():
            if key in existing:
                existing[key].value = value
            else:
                entry = ServiceConfig(
                    id=str(uuid.uuid4()),
                    service_id=service_id,
                    environment=environment,
                    key=key,
                    value=value,
                )
                self.db.add(entry)
        self.db.commit()
