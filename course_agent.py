#!/usr/bin/env python3
"""Agent CLI per creare un corso su Coassemble via API."""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_BASE_URL = "https://developers.coassemble.com"
DEFAULT_ENDPOINT = "/api/courses"
AUTH_SCHEME = "COASSEMBLE-V1-SHA256"


class CoassembleAgentError(Exception):
    """Errore applicativo dell'agente Coassemble."""


def load_payload(payload_path: Path) -> dict[str, Any]:
    if not payload_path.exists():
        raise CoassembleAgentError(f"File payload non trovato: {payload_path}")

    try:
        data = json.loads(payload_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise CoassembleAgentError(
            f"Il file payload non contiene JSON valido: {exc}"
        ) from exc

    if not isinstance(data, dict):
        raise CoassembleAgentError("Il payload deve essere un oggetto JSON.")

    return data


def build_authorization_header(
    *, auth_header: str, user_id: str, user_token: str
) -> str:
    if auth_header:
        return auth_header

    if user_id and user_token:
        return f"{AUTH_SCHEME} UserId={user_id}, UserToken={user_token}"

    raise CoassembleAgentError(
        "Autorizzazione mancante. Usa --auth-header oppure --user-id e --user-token "
        "(o imposta COASSEMBLE_AUTH_HEADER / COASSEMBLE_USER_ID / COASSEMBLE_USER_TOKEN)."
    )


def create_course(
    *,
    authorization_header: str,
    payload: dict[str, Any],
    base_url: str,
    timeout: float,
) -> dict[str, Any]:
    url = f"{base_url.rstrip('/')}{DEFAULT_ENDPOINT}"
    body = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        url=url,
        data=body,
        method="POST",
        headers={
            "Authorization": authorization_header,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            response_body = response.read().decode("utf-8", errors="replace").strip()
            status_code = response.status
    except urllib.error.HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="replace").strip()
        raise CoassembleAgentError(f"Errore API ({exc.code}): {error_body}") from exc
    except urllib.error.URLError as exc:
        raise CoassembleAgentError(f"Errore di rete: {exc}") from exc

    if not response_body:
        return {"status_code": status_code, "message": "Nessun body in risposta."}

    try:
        return json.loads(response_body)
    except json.JSONDecodeError:
        return {
            "status_code": status_code,
            "raw_response": response_body,
        }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Invia un payload corso a Coassemble usando POST /api/courses"
    )
    parser.add_argument(
        "--payload",
        required=True,
        type=Path,
        help="Path del file JSON del corso da inviare",
    )
    parser.add_argument(
        "--auth-header",
        default=os.environ.get("COASSEMBLE_AUTH_HEADER", ""),
        help=(
            "Header Authorization completo (es: "
            "'COASSEMBLE-V1-SHA256 UserId=..., UserToken=...')"
        ),
    )
    parser.add_argument(
        "--user-id",
        default=os.environ.get("COASSEMBLE_USER_ID", ""),
        help="UserId Coassemble (alternativa a --auth-header)",
    )
    parser.add_argument(
        "--user-token",
        default=os.environ.get("COASSEMBLE_USER_TOKEN", ""),
        help="UserToken Coassemble (alternativa a --auth-header)",
    )
    parser.add_argument(
        "--base-url",
        default=os.environ.get("COASSEMBLE_BASE_URL", DEFAULT_BASE_URL),
        help=f"Base URL API (default: {DEFAULT_BASE_URL})",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=30.0,
        help="Timeout richiesta HTTP in secondi (default: 30)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    try:
        payload = load_payload(args.payload)
        authorization_header = build_authorization_header(
            auth_header=args.auth_header,
            user_id=args.user_id,
            user_token=args.user_token,
        )
        result = create_course(
            authorization_header=authorization_header,
            payload=payload,
            base_url=args.base_url,
            timeout=args.timeout,
        )
    except CoassembleAgentError as exc:
        print(f"Errore: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
