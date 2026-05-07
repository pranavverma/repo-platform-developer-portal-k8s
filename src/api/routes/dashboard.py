from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.api.deps import get_k8s
from src.core.database import get_db
from src.services.catalog import CatalogService
from src.services.k8s_client import K8sClient

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard")
def platform_dashboard(
    db: Session = Depends(get_db),
    k8s: K8sClient = Depends(get_k8s),
):
    return CatalogService(db, k8s).platform_dashboard()


@router.get("/cluster")
def cluster_info(k8s: K8sClient = Depends(get_k8s)):
    return k8s.cluster_summary()
