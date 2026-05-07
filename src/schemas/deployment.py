from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from src.models.deployment import DeploymentStatus


class DeploymentCreate(BaseModel):
    version: str
    environment: str
    triggered_by: str = "api"
    notes: str = ""


class DeploymentStatusUpdate(BaseModel):
    status: DeploymentStatus


class DeploymentOut(BaseModel):
    model_config = {"from_attributes": True}

    id: str
    service_id: str
    version: str
    environment: str
    status: DeploymentStatus
    triggered_by: str
    triggered_at: datetime
    completed_at: Optional[datetime]
    notes: str
