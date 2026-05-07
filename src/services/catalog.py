from typing import Dict, List

from sqlalchemy.orm import Session

from src.models.service import Service, ServiceStatus
from src.repositories.deployment_repo import DeploymentRepository
from src.repositories.service_repo import ServiceRepository
from src.services.k8s_client import K8sClient


class CatalogService:
    """
    Business logic for the service catalog.

    Combines data from the database (service registrations, deployment history)
    with live Kubernetes state to give a unified view of the platform.
    The K8s layer is optional — all methods degrade gracefully if unavailable.
    """

    def __init__(self, db: Session, k8s: K8sClient):
        self.svc_repo = ServiceRepository(db)
        self.dep_repo = DeploymentRepository(db)
        self.k8s = k8s

    def health_for_service(self, service: Service) -> Dict:
        """
        Derive runtime health by querying the service's Kubernetes namespace.
        The result is also persisted back so the catalog status stays current.
        """
        pods = self.k8s.get_pods(service.k8s_namespace)
        k8s_deps = self.k8s.get_k8s_deployments(service.k8s_namespace)

        ready = sum(1 for p in pods if p["ready"])
        total = len(pods)

        if not self.k8s.available:
            derived = service.status
        elif total == 0:
            derived = ServiceStatus.inactive
        elif ready < total:
            derived = ServiceStatus.degraded
        else:
            derived = ServiceStatus.active

        if derived != service.status:
            self.svc_repo.set_status(service, derived)

        return {
            "status": derived,
            "k8s_available": self.k8s.available,
            "pods": {"total": total, "ready": ready},
            "k8s_deployments": k8s_deps,
        }

    def platform_dashboard(self) -> Dict:
        services = self.svc_repo.get_all()
        status_counts: Dict[str, int] = {s.value: 0 for s in ServiceStatus}
        for svc in services:
            status_counts[svc.status.value] += 1

        recent = self.svc_repo.get_recent_deployments_across_all(limit=10)

        return {
            "total_services": len(services),
            "status_breakdown": status_counts,
            "recent_deployments": [
                {
                    "id": d.id,
                    "service_id": d.service_id,
                    "version": d.version,
                    "environment": d.environment,
                    "status": d.status,
                    "triggered_at": d.triggered_at.isoformat(),
                }
                for d in recent
            ],
            "cluster": self.k8s.cluster_summary(),
        }
