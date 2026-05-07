from sqlalchemy import Column, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import relationship

from src.core.base import Base


class ServiceConfig(Base):
    __tablename__ = "service_configs"
    __table_args__ = (
        UniqueConstraint("service_id", "environment", "key", name="uq_svc_env_key"),
    )

    id = Column(String(36), primary_key=True)
    service_id = Column(String(36), ForeignKey("services.id"), nullable=False)
    environment = Column(String(20), nullable=False)
    key = Column(String(120), nullable=False)
    value = Column(String(2048), nullable=False)

    service = relationship("Service", back_populates="configs")
