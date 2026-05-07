import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy.orm import Session

from src.models.service import Service, ServiceStatus
from src.schemas.service import ServiceCreate, ServiceUpdate


class ServiceRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> List[Service]:
        return self.db.query(Service).order_by(Service.created_at.desc()).all()

    def get_by_id(self, service_id: str) -> Optional[Service]:
        return self.db.query(Service).filter(Service.id == service_id).first()

    def create(self, data: ServiceCreate) -> Service:
        svc = Service(id=str(uuid.uuid4()), **data.model_dump())
        self.db.add(svc)
        self.db.commit()
        self.db.refresh(svc)
        return svc

    def update(self, svc: Service, data: ServiceUpdate) -> Service:
        for field, val in data.model_dump(exclude_none=True).items():
            setattr(svc, field, val)
        svc.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(svc)
        return svc

    def delete(self, svc: Service) -> None:
        self.db.delete(svc)
        self.db.commit()

    def set_status(self, svc: Service, status: ServiceStatus) -> Service:
        svc.status = status
        svc.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(svc)
        return svc

    def get_recent_deployments_across_all(self, limit: int = 10):
        from src.models.deployment import Deployment
        return (
            self.db.query(Deployment)
            .order_by(Deployment.triggered_at.desc())
            .limit(limit)
            .all()
        )
