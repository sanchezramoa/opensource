"""Consultas a la API pública de Hugging Face (sin token, solo lectura)."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass

from . import __version__

API = "https://huggingface.co/api/models"
TIEMPO_MAXIMO = 30


class ErrorHF(RuntimeError):
    def __init__(self, mensaje: str, estado: int | None = None):
        super().__init__(mensaje)
        self.estado = estado


@dataclass(frozen=True)
class Archivo:
    ruta: str
    tamano: int  # bytes


@dataclass(frozen=True)
class Ficha:
    repo: str
    privado: bool
    restringido: bool  # "gated": hay que pedir acceso
    deshabilitado: bool
    licencia: str
    pipeline: str


def _pedir(url: str):
    cabeceras = {"User-Agent": f"modelos-ia/{__version__}"}
    token = os.environ.get("HF_TOKEN")
    if token:
        cabeceras["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=cabeceras)
    try:
        with urllib.request.urlopen(req, timeout=TIEMPO_MAXIMO) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise ErrorHF(f"Hugging Face respondió {e.code} para {url}", e.code) from e
    except urllib.error.URLError as e:
        raise ErrorHF(f"No se pudo conectar con Hugging Face: {e.reason}") from e


def _ruta_repo(repo: str) -> str:
    return urllib.parse.quote(repo, safe="/")


def ficha(repo: str) -> Ficha:
    d = _pedir(f"{API}/{_ruta_repo(repo)}")
    etiquetas = d.get("tags") or []
    licencia = next((t.split(":", 1)[1] for t in etiquetas if t.startswith("license:")), "")
    if not licencia:
        licencia = (d.get("cardData") or {}).get("license") or ""
    return Ficha(
        repo=d.get("id", repo),
        privado=bool(d.get("private")),
        restringido=bool(d.get("gated")),
        deshabilitado=bool(d.get("disabled")),
        licencia=licencia,
        pipeline=d.get("pipeline_tag") or "",
    )


def archivos(repo: str) -> list[Archivo]:
    d = _pedir(f"{API}/{_ruta_repo(repo)}/tree/main?recursive=true")
    return [Archivo(x["path"], int(x.get("size") or 0)) for x in d if x.get("type") == "file"]
