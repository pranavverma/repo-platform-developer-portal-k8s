from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.repositories.deployment_repo import DeploymentRepository
from src.repositories.service_repo import ServiceRepository
from src.schemas.deployment import DeploymentCreate, DeploymentOut, DeploymentStatusUpdate

router = APIRouter(tags=["deployments"])


@router.get("/services/{service_id}/deployments", response_model=List[DeploymentOut])
def list_deployments(service_id: str, db: Session = Depends(get_db)):
    if not ServiceRepository(db).get_by_id(service_id):
        raise HTTPException(status_code=404, detail="Service not found.")
    return DeploymentRepository(db).get_for_service(service_id)


@router.post("/services/{service_id}/deploy", response_model=DeploymentOut, status_code=201)
def trigger_deployment(service_id: str, data: DeploymentCreate, db: Session = Depends(get_db)):
    if not ServiceRepository(db).get_by_id(service_id):
        raise HTTPException(status_code=404, detail="Service not found.")
    return DeploymentRepository(db).create(service_id, data)


@router.get("/deployments/{deployment_id}", response_model=DeploymentOut)
def get_deployment(deployment_id: str, db: Session = Depends(get_db)):
    dep = DeploymentRepository(db).get_by_id(deployment_id)
    if not dep:
        raise HTTPException(status_code=404, detail="Deployment not found.")
    return dep


@router.patch("/deployments/{deployment_id}/status", response_model=DeploymentOut)
def update_deployment_status(
    deployment_id: str,
    data: DeploymentStatusUpdate,
    db: Session = Depends(get_db),
):
    repo = DeploymentRepository(db)
    dep = repo.get_by_id(deployment_id)
    if not dep:
        raise HTTPException(status_code=404, detail="Deployment not found.")
    return repo.set_status(dep, data.status)
