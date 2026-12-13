"""Agrupa los archivos de un repositorio en variantes descargables.

Una variante es un conjunto de archivos que forman un modelo completo:
un GGUF suelto, un GGUF partido en shards (-00001-of-00003.gguf), un GGUF
partido con .partNofM (hay que unirlo a mano) o un juego de safetensors.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import PurePosixPath

from .hf import Archivo

SHARD = re.compile(r"-(\d{5})-of-(\d{5})(?=\.gguf$|\.safetensors$)")
PARTE = re.compile(r"\.part(\d+)of(\d+)$")
# Archivos que acompañan al modelo pero no lo son: proyector de visión (mmproj)
# y cabezal de predicción de varios tokens (mtp).
AUXILIARES = ("mmproj", "mtp-", "mtp_")
CUANT = re.compile(
    r"(?<![A-Za-z0-9])(I?Q\d(?:_[A-Z0-9]+)*|BF16|F16|F32|MXFP4)(?![A-Za-z0-9])",
    re.IGNORECASE,
)


@dataclass
class Variante:
    nombre: str
    formato: str  # "gguf" o "safetensors"
    archivos: list[str] = field(default_factory=list)
    tamano: int = 0  # bytes
    hay_que_unir: bool = False  # partes .partNofM
    completa: bool = True

    @property
    def gb(self) -> float:
        return self.tamano / 1e9

    @property
    def primer_archivo(self) -> str:
        return self.archivos[0]

    @property
    def archivo_unido(self) -> str:
        """Nombre del GGUF después de unir las partes."""
        return PARTE.sub("", PurePosixPath(self.primer_archivo).name)


def _clave_gguf(ruta: str) -> tuple[str, bool, int | None, int | None]:
    m = PARTE.search(ruta)
    if m:
        return PARTE.sub("", ruta), True, int(m.group(1)), int(m.group(2))
    m = SHARD.search(ruta)
    if m:
        return SHARD.sub("", ruta), False, int(m.group(1)), int(m.group(2))
    return ruta, False, None, None


def _nombre_cuantizacion(clave: str) -> str:
    nombre = PurePosixPath(clave).name
    encontradas = CUANT.findall(nombre)
    if encontradas:
        return encontradas[-1].upper()
    return PurePosixPath(clave).stem


def agrupar(archivos: list[Archivo]) -> list[Variante]:
    """Devuelve las variantes ordenadas de menor a mayor tamaño."""
    grupos: dict[str, Variante] = {}
    totales: dict[str, int | None] = {}

    for a in archivos:
        nombre = PurePosixPath(a.ruta).name
        es_gguf = nombre.endswith(".gguf") or ".gguf.part" in nombre
        if es_gguf:
            if nombre.lower().startswith(AUXILIARES):
                continue
            clave, partes, _, total = _clave_gguf(a.ruta)
            v = grupos.setdefault(clave, Variante(nombre="", formato="gguf", hay_que_unir=partes))
            totales[clave] = total
        elif nombre.endswith(".safetensors"):
            prefijo = SHARD.sub("", a.ruta).removesuffix(".safetensors")
            prefijo = str(PurePosixPath(prefijo).parent / PurePosixPath(prefijo).name.split("-")[0])
            clave = "st:" + prefijo
            v = grupos.setdefault(clave, Variante(nombre="", formato="safetensors"))
            m = SHARD.search(a.ruta)
            totales[clave] = int(m.group(2)) if m else 1
        else:
            continue
        v.archivos.append(a.ruta)
        v.tamano += a.tamano

    variantes: list[Variante] = []
    for clave, v in grupos.items():
        v.archivos.sort()
        total = totales.get(clave)
        if total is not None and len(v.archivos) != total:
            v.completa = False
        v.nombre = "pesos originales" if v.formato == "safetensors" else _nombre_cuantizacion(clave)
        variantes.append(v)

    # Algunos repos publican el mismo modelo en dos juegos de safetensors
    # (p. ej. "consolidated-*" y "model-*"). Se deja uno solo: el más grande.
    st = [v for v in variantes if v.formato == "safetensors"]
    if len(st) > 1:
        preferida = max(st, key=lambda v: (v.completa, v.tamano))
        variantes = [v for v in variantes if v.formato != "safetensors" or v is preferida]

    # Si dos variantes GGUF tienen el mismo nombre, se usa el nombre de archivo.
    nombres = [v.nombre for v in variantes]
    for v in variantes:
        if v.formato == "gguf" and nombres.count(v.nombre) > 1:
            v.nombre = PurePosixPath(_clave_gguf(v.primer_archivo)[0]).name.removesuffix(".gguf")

    return sorted(variantes, key=lambda v: v.tamano)


def tiene_proyector_vision(archivos: list[Archivo]) -> bool:
    return any(PurePosixPath(a.ruta).name.lower().startswith("mmproj") for a in archivos)
