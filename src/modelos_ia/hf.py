"""Consultas a la API pública de Hugging Face (sin token, solo lectura)."""

from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from . import __version__

API = "https://huggingface.co/api/models"
TIEMPO_MAXIMO = 30
# Las listas de archivos se guardan un día en disco: con más de cien modelos,
# `recomendar` haría cientos de consultas cada vez. MODELOS_IA_SIN_CACHE=1 la apaga.
DURACION_CACHE = 24 * 3600


def _carpeta_cache() -> Path:
    base = os.environ.get("MODELOS_IA_CACHE") or os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache"
    return Path(base) / "modelos-ia"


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


def _arbol(repo: str) -> list:
    url = f"{API}/{_ruta_repo(repo)}/tree/main?recursive=true"
    if os.environ.get("MODELOS_IA_SIN_CACHE"):
        return _pedir(url)
    ruta = _carpeta_cache() / "arboles" / (hashlib.sha256(repo.lower().encode()).hexdigest()[:24] + ".json")
    try:
        if time.time() - ruta.stat().st_mtime < DURACION_CACHE:
            return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    d = _pedir(url)
    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(json.dumps(d), encoding="utf-8")
    except OSError:
        pass  # sin cache se sigue igual, solo más lento
    return d


def archivos(repo: str) -> list[Archivo]:
    return [Archivo(x["path"], int(x.get("size") or 0)) for x in _arbol(repo) if x.get("type") == "file"]
