import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


class K8sClient:
    """
    Thin wrapper around the kubernetes Python client.

    Startup is non-fatal — if Kubernetes is unreachable or disabled via config,
    all methods return safe empty values so the portal remains fully functional
    in a local dev environment without any cluster.
    """

    def __init__(self, enabled: bool = True):
        self._available = False
        self._v1 = None
        self._apps_v1 = None
        if enabled:
            self._connect()

    def _connect(self) -> None:
        try:
            from kubernetes import client, config as k8s_config
            try:
                k8s_config.load_incluster_config()
            except Exception:
                k8s_config.load_kube_config()
            self._v1 = client.CoreV1Api()
            self._apps_v1 = client.AppsV1Api()
            self._available = True
            logger.info("Connected to Kubernetes cluster")
        except Exception as exc:
            logger.info(f"Kubernetes not available ({exc}) — running without cluster integration")

    @property
    def available(self) -> bool:
        return self._available

    def get_pods(self, namespace: str) -> List[Dict]:
        if not self._available:
            return []
        try:
            pods = self._v1.list_namespaced_pod(namespace)
            return [
                {
                    "name": p.metadata.name,
                    "phase": p.status.phase or "Unknown",
                    "ready": self._pod_ready(p),
                    "restarts": sum(
                        cs.restart_count for cs in (p.status.container_statuses or [])
                    ),
                }
                for p in pods.items
            ]
        except Exception as exc:
            logger.warning(f"Failed to list pods in '{namespace}': {exc}")
            return []

    def get_k8s_deployments(self, namespace: str) -> List[Dict]:
        if not self._available:
            return []
        try:
            deps = self._apps_v1.list_namespaced_deployment(namespace)
            return [
                {
                    "name": d.metadata.name,
                    "desired": d.spec.replicas or 0,
                    "ready": d.status.ready_replicas or 0,
                    "available": d.status.available_replicas or 0,
                }
                for d in deps.items
            ]
        except Exception as exc:
            logger.warning(f"Failed to list deployments in '{namespace}': {exc}")
            return []

    def cluster_summary(self) -> Dict:
        if not self._available:
            return {"connected": False}
        try:
            nodes = self._v1.list_node()
            namespaces = self._v1.list_namespace()
            ready_nodes = sum(
                1
                for n in nodes.items
                if any(
                    c.type == "Ready" and c.status == "True"
                    for c in (n.status.conditions or [])
                )
            )
            return {
                "connected": True,
                "total_nodes": len(nodes.items),
                "ready_nodes": ready_nodes,
                "namespaces": [ns.metadata.name for ns in namespaces.items],
            }
        except Exception as exc:
            return {"connected": False, "error": str(exc)}

    @staticmethod
    def _pod_ready(pod) -> bool:
        return any(
            c.type == "Ready" and c.status == "True"
            for c in (pod.status.conditions or [])
        )
