#!/usr/bin/env python3
"""
Controle de versões demo/produção: tabela de status, solicitar atualização, registrar deploy.
Uso:
  python3 scripts/erp_versions.py status
  python3 scripts/erp_versions.py request v1.2.0 --note "motivo"
  python3 scripts/erp_versions.py register v1.1.0

Variáveis de ambiente:
  ORIGEM   (padrão /opt/ControlTech_ERP_demo)
  DESTINO  (padrão /opt/ControlTech_ERP)
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

MANIFEST_REL = "deploy/versions_manifest.json"
DEPLOY_STATE = ".deploy_state.json"
UPDATE_REQUEST = ".update_request.json"


def _origem() -> Path:
    return Path(os.environ.get("ORIGEM", "/opt/ControlTech_ERP_demo")).resolve()


def _destino() -> Path:
    return Path(os.environ.get("DESTINO", "/opt/ControlTech_ERP")).resolve()


def load_json(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def save_json(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def git_describe(repo: Path) -> str:
    if not (repo / ".git").exists():
        return "(sem git)"
    try:
        out = subprocess.run(
            ["git", "-C", str(repo), "describe", "--tags", "--always", "HEAD"],
            capture_output=True,
            text=True,
            timeout=15,
        )
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        pass
    try:
        out = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            timeout=15,
        )
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        pass
    return "?"


def cmd_status(_args: argparse.Namespace) -> int:
    origem = _origem()
    destino = _destino()
    manifest_path = origem / MANIFEST_REL
    manifest = load_json(manifest_path)
    deploy = load_json(destino / DEPLOY_STATE)
    request = load_json(destino / UPDATE_REQUEST)

    print()
    print(" ControlTech ERP — versões e deploy")
    print("=" * 72)
    print(f"  ORIGEM (demo):  {origem}")
    print(f"  Git atual:      {git_describe(origem)}")
    print(f"  DESTINO (prod): {destino}")
    print("=" * 72)

    if deploy:
        dv = deploy.get("deployed_version", "?")
        da = deploy.get("deployed_at", "?")
        dc = deploy.get("git_commit", "")
        extra = f"  commit: {dc}" if dc else ""
        print(f"\n  PRODUÇÃO registrada: {dv}  em  {da}{extra}")
    else:
        print("\n  PRODUÇÃO: (ainda não registrada — rode: register <versão>)")

    if request:
        tv = request.get("target_version", "?")
        ra = request.get("requested_at", "?")
        note = request.get("note", "")
        print(f"\n  SOLICITAÇÃO ativa: atualizar para {tv}  em  {ra}")
        if note:
            print(f"    Observação: {note}")
        if deploy and deploy.get("deployed_version") == tv:
            print("    → Versão solicitada já coincide com a registrada em produção.")
        elif deploy:
            print(f"    → Pendente até produção receber {tv} e você rodar register {tv}")
    else:
        print("\n  SOLICITAÇÃO: (nenhuma)")

    if not manifest or "releases" not in manifest:
        print(f"\n  AVISO: manifest ausente ou inválido: {manifest_path}")
        print()
        return 1

    releases = sorted(
        manifest["releases"],
        key=lambda r: r.get("version", ""),
        reverse=True,
    )

    print("\n  Tabela de releases (manifest)")
    print("-" * 72)
    print(f"  {'Versão':<12} {'Data':<12} {'Tag git':<14} {'Em prod?':<10} {'Solicitada?'}")
    print("-" * 72)
    dep_ver = (deploy or {}).get("deployed_version")
    req_ver = (request or {}).get("target_version")

    for r in releases:
        ver = r.get("version", "?")
        dt = r.get("released_at", "")
        tag = r.get("git_tag", ver)
        em_prod = "sim" if dep_ver == ver else ("—" if not dep_ver else "não")
        solicitada = "sim" if req_ver == ver else ("—" if not req_ver else "não")
        print(f"  {ver:<12} {dt:<12} {tag:<14} {em_prod:<10} {solicitada}")

    print("-" * 72)
    known = {r.get("version") for r in releases}
    if dep_ver and dep_ver not in known:
        print()
        print(f"  AVISO: produção em «{dep_ver}» não está no manifest.")
        print(f"          Acrescente a entrada em {manifest_path}")
    print()
    return 0


def cmd_request(args: argparse.Namespace) -> int:
    destino = _destino()
    destino.mkdir(parents=True, exist_ok=True)
    ver = args.version.strip()
    if not ver.startswith("v"):
        print("Use o formato de tag, ex.: v1.2.0", file=sys.stderr)
        return 2

    data = {
        "target_version": ver,
        "requested_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "note": args.note or "",
    }
    path = destino / UPDATE_REQUEST
    save_json(path, data)
    print(f"Solicitação gravada em {path}")
    print(f"  Alvo: {ver}")
    return 0


def cmd_register(args: argparse.Namespace) -> int:
    destino = _destino()
    destino.mkdir(parents=True, exist_ok=True)
    ver = args.version.strip()
    if not ver.startswith("v"):
        print("Use o formato de tag, ex.: v1.1.0", file=sys.stderr)
        return 2

    commit = args.commit
    if commit == "AUTO" or not commit:
        if (destino / ".git").exists():
            try:
                out = subprocess.run(
                    ["git", "-C", str(destino), "rev-parse", "HEAD"],
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
                if out.returncode == 0:
                    commit = out.stdout.strip()
            except (OSError, subprocess.TimeoutExpired):
                pass
        if not commit or commit == "AUTO":
            commit = ""

    state = {
        "deployed_version": ver,
        "deployed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "git_commit": commit or None,
    }
    save_json(destino / DEPLOY_STATE, {k: v for k, v in state.items() if v is not None})

    req = load_json(destino / UPDATE_REQUEST)
    if req and req.get("target_version") == ver:
        (destino / UPDATE_REQUEST).unlink(missing_ok=True)
        print(f"Solicitação para {ver} atendida — arquivo {UPDATE_REQUEST} removido.")

    print(f"Deploy registrado em {destino / DEPLOY_STATE}")
    print(f"  Versão: {ver}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="Versões ControlTech ERP (demo/produção)")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Mostra tabela e estado de produção/solicitação")

    pr = sub.add_parser("request", help="Registra solicitação de atualização em produção")
    pr.add_argument("version", help="Ex.: v1.2.0")
    pr.add_argument("--note", "-n", default="", help="Observação opcional")

    rg = sub.add_parser("register", help="Marca produção como atualizada nesta versão")
    rg.add_argument("version", help="Ex.: v1.1.0")
    rg.add_argument(
        "--commit",
        default="AUTO",
        help="Hash git em produção (padrão: AUTO se DESTINO for repo git)",
    )

    args = p.parse_args()
    if args.cmd == "status":
        return cmd_status(args)
    if args.cmd == "request":
        return cmd_request(args)
    if args.cmd == "register":
        return cmd_register(args)
    return 1


if __name__ == "__main__":
    sys.exit(main())
