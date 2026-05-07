from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.repositories.config_repo import ConfigRepository
from src.repositories.service_repo import ServiceRepository
from src.schemas.config_entry import ConfigBulkSet, ConfigMapOut

router = APIRouter(prefix="/services", tags=["configs"])


@router.get("/{service_id}/config/{environment}", response_model=ConfigMapOut)
def get_config(service_id: str, environment: str, db: Session = Depends(get_db)):
    if not ServiceRepository(db).get_by_id(service_id):
        raise HTTPException(status_code=404, detail="Service not found.")
    entries = ConfigRepository(db).get_for_service_env(service_id, environment)
    return ConfigMapOut(
        service_id=service_id,
        environment=environment,
        configs={e.key: e.value for e in entries},
    )


@router.put("/{service_id}/config/{environment}", response_model=ConfigMapOut)
def set_config(
    service_id: str,
    environment: str,
    data: ConfigBulkSet,
    db: Session = Depends(get_db),
):
    if not ServiceRepository(db).get_by_id(service_id):
        raise HTTPException(status_code=404, detail="Service not found.")
    ConfigRepository(db).bulk_set(service_id, environment, data.configs)
    entries = ConfigRepository(db).get_for_service_env(service_id, environment)
    return ConfigMapOut(
        service_id=service_id,
        environment=environment,
        configs={e.key: e.value for e in entries},
    )
