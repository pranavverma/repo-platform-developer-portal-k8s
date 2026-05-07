"""
Populate the portal with demo services and deployments for local development.

Usage:
    python scripts/seed.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.core.database import SessionLocal, create_tables
from src.repositories.deployment_repo import DeploymentRepository
from src.repositories.service_repo import ServiceRepository
from src.schemas.deployment import DeploymentCreate
from src.schemas.service import ServiceCreate
from src.models.deployment import DeploymentStatus

SERVICES = [
    ServiceCreate(
        name="Auth Service",
        team="platform",
        description="Handles authentication, token issuance, and session management.",
        language="Go",
        repo_url="https://github.com/example/auth-service",
        k8s_namespace="platform",
    ),
    ServiceCreate(
        name="User API",
        team="backend",
        description="CRUD operations for user profiles and preferences.",
        language="Python",
        repo_url="https://github.com/example/user-api",
        k8s_namespace="backend",
    ),
    ServiceCreate(
        name="Notification Service",
        team="backend",
        description="Email, SMS, and push notification dispatch.",
        language="Python",
        repo_url="https://github.com/example/notification-service",
        k8s_namespace="backend",
    ),
    ServiceCreate(
        name="Frontend Web",
        team="web",
        description="Next.js customer-facing web application.",
        language="TypeScript",
        repo_url="https://github.com/example/frontend-web",
        k8s_namespace="frontend",
    ),
]

DEPLOYMENTS = [
    ("v1.4.2", "production", "succeeded"),
    ("v1.4.3", "staging", "running"),
    ("v1.3.0", "production", "succeeded"),
]


def main() -> None:
    create_tables()
    db = SessionLocal()
    svc_repo = ServiceRepository(db)
    dep_repo = DeploymentRepository(db)

    print("Seeding services…")
    created_ids = []
    for svc_data in SERVICES:
        svc = svc_repo.create(svc_data)
        created_ids.append(svc.id)
        print(f"  + {svc.name} ({svc.id[:8]}…)")

    print("\nSeeding deployments…")
    for i, (version, env, status_str) in enumerate(DEPLOYMENTS):
        svc_id = created_ids[i % len(created_ids)]
        dep = dep_repo.create(
            svc_id,
            DeploymentCreate(version=version, environment=env, triggered_by="seed-script"),
        )
        dep_repo.set_status(dep, DeploymentStatus(status_str))
        print(f"  + {version} → {env} [{status_str}]")

    db.close()
    print("\nDone. Start the server: uvicorn src.api.main:app --reload")


if __name__ == "__main__":
    main()
