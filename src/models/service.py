import enum
from datetime import datetime

from sqlalchemy import Column, DateTime, Enum, String, Text
from sqlalchemy.orm import relationship

from src.core.base import Base


class ServiceStatus(str, enum.Enum):
    active = "active"
    degraded = "degraded"
    inactive = "inactive"
    unknown = "unknown"


class Service(Base):
    __tablename__ = "services"

    id = Column(String(36), primary_key=True)
    name = Column(String(120), nullable=False)
    team = Column(String(120), nullable=False)
    description = Column(Text, default="")
    language = Column(String(60), default="")
    repo_url = Column(String(255), default="")
    k8s_namespace = Column(String(63), default="default")
    status = Column(Enum(ServiceStatus), default=ServiceStatus.unknown, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    deployments = relationship("Deployment", back_populates="service", cascade="all, delete-orphan")
    configs = relationship("ServiceConfig", back_populates="service", cascade="all, delete-orphan")
