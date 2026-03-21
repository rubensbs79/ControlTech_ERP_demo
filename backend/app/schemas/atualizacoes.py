from typing import Any, Optional

from pydantic import BaseModel, Field


class DeployStateOut(BaseModel):
    deployed_version: Optional[str] = None
    deployed_at: Optional[str] = None
    git_commit: Optional[str] = None


class UpdateRequestOut(BaseModel):
    target_version: str
    requested_at: str
    note: str = ""


class ReleaseRowOut(BaseModel):
    version: str
    released_at: str = ""
    git_tag: str = ""
    summary: str = ""
    in_production: bool = False
    requested: bool = False


class AtualizacoesStatusOut(BaseModel):
    demo_app_root: str
    production_app_root: str
    project_root: str
    manifest_path: str
    demo_git_describe: str
    deploy_state: Optional[DeployStateOut] = None
    update_request: Optional[UpdateRequestOut] = None
    releases: list[ReleaseRowOut] = Field(default_factory=list)
    manifest_warning: Optional[str] = None
    production_dir_exists: bool = False
    commands: dict[str, str] = Field(default_factory=dict)


class SolicitarAtualizacaoIn(BaseModel):
    target_version: str = Field(..., min_length=4, max_length=32)
    note: str = ""


class RegistrarDeployIn(BaseModel):
    version: str = Field(..., min_length=4, max_length=32)
