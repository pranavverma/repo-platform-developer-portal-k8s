from fastapi import Request
from src.services.k8s_client import K8sClient


def get_k8s(request: Request) -> K8sClient:
    return request.app.state.k8s
