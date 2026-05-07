from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.api.deps import get_k8s
from src.core.database import get_db
from src.repositories.service_repo import ServiceRepository
from src.schemas.service import ServiceCreate, ServiceOut, ServiceUpdate
from src.services.catalog import CatalogService
from src.services.k8s_client import K8sClient

router = APIRouter(prefix="/services", tags=["services"])


def _get_or_404(repo: ServiceRepository, service_id: str):
    svc = repo.get_by_id(service_id)
    if not svc:
        raise HTTPException(status_code=404, detail="Service not found.")
    return svc


@router.get("/", response_model=List[ServiceOut])
def list_services(db: Session = Depends(get_db)):
    return ServiceRepository(db).get_all()


@router.post("/", response_model=ServiceOut, status_code=201)
def register_service(data: ServiceCreate, db: Session = Depends(get_db)):
    return ServiceRepository(db).create(data)


@router.get("/{service_id}", response_model=ServiceOut)
def get_service(service_id: str, db: Session = Depends(get_db)):
    return _get_or_404(ServiceRepository(db), service_id)


@router.put("/{service_id}", response_model=ServiceOut)
def update_service(service_id: str, data: ServiceUpdate, db: Session = Depends(get_db)):
    repo = ServiceRepository(db)
    svc = _get_or_404(repo, service_id)
    return repo.update(svc, data)


@router.delete("/{service_id}", status_code=204)
def delete_service(service_id: str, db: Session = Depends(get_db)):
    repo = ServiceRepository(db)
    svc = _get_or_404(repo, service_id)
    repo.delete(svc)


@router.get("/{service_id}/health")
def service_health(
    service_id: str,
    db: Session = Depends(get_db),
    k8s: K8sClient = Depends(get_k8s),
):
    svc = _get_or_404(ServiceRepository(db), service_id)
    return CatalogService(db, k8s).health_for_service(svc)
