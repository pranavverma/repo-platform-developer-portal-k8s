from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from src.models.service import ServiceStatus


class ServiceCreate(BaseModel):
    name: str
    team: str
    description: str = ""
    language: str = ""
    repo_url: str = ""
    k8s_namespace: str = "default"


class ServiceUpdate(BaseModel):
    name: Optional[str] = None
    team: Optional[str] = None
    description: Optional[str] = None
    language: Optional[str] = None
    repo_url: Optional[str] = None
    k8s_namespace: Optional[str] = None
    status: Optional[ServiceStatus] = None


class ServiceOut(BaseModel):
    model_config = {"from_attributes": True}

    id: str
    name: str
    team: str
    description: str
    language: str
    repo_url: str
    k8s_namespace: str
    status: ServiceStatus
    created_at: datetime
    updated_at: datetime
