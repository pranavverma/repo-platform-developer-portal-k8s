from unittest.mock import MagicMock

import pytest

from src.models.service import Service, ServiceStatus
from src.services.catalog import CatalogService


def _make_service(**kwargs) -> Service:
    defaults = dict(
        id="test-id",
        name="Test Service",
        team="platform",
        description="",
        language="Python",
        repo_url="",
        k8s_namespace="default",
        status=ServiceStatus.unknown,
    )
    defaults.update(kwargs)
    svc = MagicMock(spec=Service)
    for k, v in defaults.items():
        setattr(svc, k, v)
    return svc


def _catalog(pods, k8s_available=True):
    db = MagicMock()
    k8s = MagicMock()
    k8s.available = k8s_available
    k8s.get_pods.return_value = pods
    k8s.get_k8s_deployments.return_value = []

    svc_repo = MagicMock()
    svc_repo.set_status = MagicMock()

    catalog = CatalogService.__new__(CatalogService)
    catalog.svc_repo = svc_repo
    catalog.dep_repo = MagicMock()
    catalog.k8s = k8s
    return catalog, svc_repo


def test_health_all_pods_ready():
    pods = [{"ready": True}, {"ready": True}]
    catalog, repo = _catalog(pods)
    svc = _make_service(status=ServiceStatus.unknown)
    result = catalog.health_for_service(svc)
    assert result["status"] == ServiceStatus.active
    assert result["pods"]["ready"] == 2


def test_health_some_pods_not_ready():
    pods = [{"ready": True}, {"ready": False}]
    catalog, repo = _catalog(pods)
    svc = _make_service(status=ServiceStatus.active)
    result = catalog.health_for_service(svc)
    assert result["status"] == ServiceStatus.degraded


def test_health_no_pods():
    catalog, repo = _catalog([])
    svc = _make_service(status=ServiceStatus.active)
    result = catalog.health_for_service(svc)
    assert result["status"] == ServiceStatus.inactive


def test_health_k8s_unavailable_keeps_existing_status():
    catalog, repo = _catalog([], k8s_available=False)
    svc = _make_service(status=ServiceStatus.active)
    result = catalog.health_for_service(svc)
    assert result["status"] == ServiceStatus.active
    assert result["k8s_available"] is False
