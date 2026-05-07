from typing import Dict, List

from pydantic import BaseModel


class ConfigBulkSet(BaseModel):
    configs: Dict[str, str]


class ConfigEntryOut(BaseModel):
    model_config = {"from_attributes": True}

    id: str
    service_id: str
    environment: str
    key: str
    value: str


class ConfigMapOut(BaseModel):
    service_id: str
    environment: str
    configs: Dict[str, str]
