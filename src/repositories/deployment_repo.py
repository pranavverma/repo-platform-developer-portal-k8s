import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy.orm import Session

from src.models.deployment import Deployment, DeploymentStatus
from src.schemas.deployment import DeploymentCreate


class DeploymentRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_for_service(self, service_id: str, limit: int = 20) -> List[Deployment]:
        return (
            self.db.query(Deployment)
            .filter(Deployment.service_id == service_id)
            .order_by(Deployment.triggered_at.desc())
            .limit(limit)
            .all()
        )

    def get_by_id(self, deployment_id: str) -> Optional[Deployment]:
        return self.db.query(Deployment).filter(Deployment.id == deployment_id).first()

    def create(self, service_id: str, data: DeploymentCreate) -> Deployment:
        dep = Deployment(id=str(uuid.uuid4()), service_id=service_id, **data.model_dump())
        self.db.add(dep)
        self.db.commit()
        self.db.refresh(dep)
        return dep

    def set_status(self, dep: Deployment, status: DeploymentStatus) -> Deployment:
        dep.status = status
        if status in (DeploymentStatus.succeeded, DeploymentStatus.failed):
            dep.completed_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(dep)
        return dep
