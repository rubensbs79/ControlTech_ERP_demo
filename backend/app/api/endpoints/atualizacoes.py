"""
Painel de versões / deploy produção (somente master).
Lê deploy/versions_manifest.json do projeto em execução e arquivos em PRODUCTION_APP_ROOT.
"""
from __future__ import annotations

import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_master_user, get_db
from app.core.config import settings
from app.models.usuario import Usuario
from app.schemas.atualizacoes import (
    AtualizacoesStatusOut,
    DeployStateOut,
    RegistrarDeployIn,
    ReleaseRowOut,
    SolicitarAtualizacaoIn,
    UpdateRequestOut,
)

router = APIRouter()

VERSION_TAG_RE = re.compile(r"^v\d+\.\d+\.\d+([.\w-]*)?$", re.IGNORECASE)

DEPLOY_STATE_NAME = ".deploy_state.json"
UPDATE_REQUEST_NAME = ".update_request.json"
MANIFEST_REL = Path("deploy") / "versions_manifest.json"


def _project_root() -> Path:
    # backend/app/api/endpoints/atualizacoes.py -> raiz do repositório (…/ControlTech_ERP_demo)
    return Path(__file__).resolve().parent.parent.parent.parent.parent


def _load_json(path: Path) -> Optional[dict[str, Any]]:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def _git_describe(repo: Path) -> str:
    if not (repo / ".git").exists():
        return "(sem repositório git)"
    for args in (
        ["git", "-C", str(repo), "describe", "--tags", "--always", "HEAD"],
        ["git", "-C", str(repo), "rev-parse", "--short", "HEAD"],
    ):
        try:
            out = subprocess.run(args, capture_output=True, text=True, timeout=15)
            if out.returncode == 0 and out.stdout.strip():
                return out.stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            pass
    return "?"


def _validate_version(v: str) -> str:
    s = v.strip()
    if not VERSION_TAG_RE.match(s):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Versão inválida. Use o formato de tag, ex.: v1.2.0",
        )
    return s


def _build_commands(origem: str, destino: str, git_ref: str = "vX.Y.Z") -> dict[str, str]:
    py = f"{origem}/scripts/erp_versions.py"
    return {
        "status": f"python3 {py} status",
        "status_destino": f"DESTINO={destino} ORIGEM={origem} python3 {py} status",
        "git_pull_demo": f"cd {origem} && git pull && git fetch --tags",
        "solicitar": (
            f'DESTINO={destino} {origem}/scripts/solicitar_atualizacao_producao.sh {git_ref} '
            f'--note "motivo"'
        ),
        "sync_com_tag": (
            f"cd {origem} && GIT_REF={git_ref} ./scripts/atualizar_producao_desde_demo.sh"
        ),
        "sync_sem_tag": f"cd {origem} && ./scripts/atualizar_producao_desde_demo.sh",
        "pip_build_prod": (
            f"cd {destino}/backend && source venv/bin/activate && pip install -r requirements.txt\n"
            f"cd {destino}/frontend && npm ci && npm run build"
        ),
        "restart_prod": (
            "sudo systemctl restart controltech-erp-backend.service\n"
            "sudo systemctl restart controltech-erp-frontend.service"
        ),
        "restart_demo": (
            "sudo systemctl restart controltech-erp-backend-demo.service\n"
            "sudo systemctl restart controltech-erp-frontend-demo.service"
        ),
        "registrar": f"DESTINO={destino} {origem}/scripts/registrar_deploy_producao.sh {git_ref}",
    }


@router.get("/status", response_model=AtualizacoesStatusOut)
def obter_status_atualizacoes(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_master_user),
):
    _ = db  # dependência padrão
    _ = current_user

    origem = settings.DEMO_APP_ROOT.rstrip("/")
    destino = settings.PRODUCTION_APP_ROOT.rstrip("/")
    proj = _project_root()
    manifest_path = proj / MANIFEST_REL
    manifest = _load_json(manifest_path)

    prod_root = Path(destino)
    prod_exists = prod_root.is_dir()
    deploy_raw = _load_json(prod_root / DEPLOY_STATE_NAME) if prod_exists else None
    request_raw = _load_json(prod_root / UPDATE_REQUEST_NAME) if prod_exists else None

    deploy_state: Optional[DeployStateOut] = None
    if deploy_raw:
        deploy_state = DeployStateOut(
            deployed_version=deploy_raw.get("deployed_version"),
            deployed_at=deploy_raw.get("deployed_at"),
            git_commit=deploy_raw.get("git_commit"),
        )

    update_request: Optional[UpdateRequestOut] = None
    if request_raw and request_raw.get("target_version"):
        update_request = UpdateRequestOut(
            target_version=request_raw["target_version"],
            requested_at=request_raw.get("requested_at", ""),
            note=request_raw.get("note") or "",
        )

    dep_ver = deploy_state.deployed_version if deploy_state else None
    req_ver = update_request.target_version if update_request else None

    releases: list[ReleaseRowOut] = []
    manifest_warning: Optional[str] = None

    if not manifest or "releases" not in manifest:
        manifest_warning = f"Manifest ausente ou inválido: {manifest_path}"
    else:
        for r in sorted(
            manifest["releases"],
            key=lambda x: x.get("version", ""),
            reverse=True,
        ):
            ver = r.get("version", "?")
            releases.append(
                ReleaseRowOut(
                    version=ver,
                    released_at=r.get("released_at", ""),
                    git_tag=r.get("git_tag", ver),
                    summary=r.get("summary", ""),
                    in_production=(dep_ver == ver),
                    requested=(req_ver == ver),
                )
            )
        if dep_ver and not any(x.version == dep_ver for x in releases):
            manifest_warning = (
                f"A versão em produção «{dep_ver}» não está no manifest. "
                f"Acrescente em deploy/versions_manifest.json e faça deploy."
            )

    ref = req_ver or dep_ver or "vX.Y.Z"
    if not ref.startswith("v"):
        ref = "vX.Y.Z"

    return AtualizacoesStatusOut(
        demo_app_root=origem,
        production_app_root=destino,
        project_root=str(proj),
        manifest_path=str(manifest_path),
        demo_git_describe=_git_describe(proj),
        deploy_state=deploy_state,
        update_request=update_request,
        releases=releases,
        manifest_warning=manifest_warning,
        production_dir_exists=prod_exists,
        commands=_build_commands(origem, destino, git_ref=ref),
    )


@router.post("/solicitar", status_code=status.HTTP_201_CREATED)
def solicitar_atualizacao(
    body: SolicitarAtualizacaoIn,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_master_user),
):
    _ = db
    _ = current_user
    ver = _validate_version(body.target_version)
    root = Path(settings.PRODUCTION_APP_ROOT)
    if not root.is_dir():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Diretório de produção inexistente: {root}",
        )
    data = {
        "target_version": ver,
        "requested_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "note": (body.note or "").strip(),
    }
    path = root / UPDATE_REQUEST_NAME
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"ok": True, "path": str(path), "target_version": ver}


@router.post("/registrar", status_code=status.HTTP_200_OK)
def registrar_deploy(
    body: RegistrarDeployIn,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_master_user),
):
    _ = db
    _ = current_user
    ver = _validate_version(body.version)
    root = Path(settings.PRODUCTION_APP_ROOT)
    if not root.is_dir():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Diretório de produção inexistente: {root}",
        )

    commit = ""
    if (root / ".git").exists():
        try:
            out = subprocess.run(
                ["git", "-C", str(root), "rev-parse", "HEAD"],
                capture_output=True,
                text=True,
                timeout=15,
            )
            if out.returncode == 0:
                commit = out.stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            pass

    state = {
        "deployed_version": ver,
        "deployed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    if commit:
        state["git_commit"] = commit

    (root / DEPLOY_STATE_NAME).write_text(
        json.dumps(state, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    req_path = root / UPDATE_REQUEST_NAME
    cleared = False
    if req_path.is_file():
        req = _load_json(req_path)
        if req and req.get("target_version") == ver:
            req_path.unlink(missing_ok=True)
            cleared = True

    return {"ok": True, "deployed_version": ver, "request_cleared": cleared}
