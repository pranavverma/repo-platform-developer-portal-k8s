import enum
from datetime import datetime

from sqlalchemy import Column, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import relationship

from src.core.base import Base


class DeploymentStatus(str, enum.Enum):
    pending = "pending"
    running = "running"
    succeeded = "succeeded"
    failed = "failed"


class Deployment(Base):
    __tablename__ = "deployments"

    id = Column(String(36), primary_key=True)
    service_id = Column(String(36), ForeignKey("services.id"), nullable=False)
    version = Column(String(120), nullable=False)
    environment = Column(String(20), nullable=False)
    status = Column(Enum(DeploymentStatus), default=DeploymentStatus.pending, nullable=False)
    triggered_by = Column(String(120), default="api")
    triggered_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    notes = Column(Text, default="")

    service = relationship("Service", back_populates="deployments")
