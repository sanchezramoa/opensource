"""Carga y valida el catálogo de modelos (catalogo.toml)."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from importlib import resources
from pathlib import Path

TIPOS = {
    "oficial": "Oficial",
    "derivado-sin-censura": "Derivado sin censura",
    "cuantizacion": "Cuantización de la comunidad",
}
FORMATOS = {
    "gguf": "GGUF",
    "gguf-partes": "GGUF en partes",
    "safetensors": "Pesos originales",
    "bf16": "BF16",
}
ENTRADAS = {
    "texto": "Texto",
    "texto-imagen": "Texto e imagen",
    "multimodal": "Multimodal",
    "": "Ver ficha",
}
# Lo que la API de Hugging Face devuelve en pipeline_tag, traducido a "entrada".
PIPELINE_A_ENTRADA = {
    "text-generation": "texto",
    "image-text-to-text": "texto-imagen",
    "any-to-any": "multimodal",
}


class CatalogoInvalido(ValueError):
    """El catálogo tiene un error que hay que corregir a mano."""


@dataclass(frozen=True)
class Modelo:
    numero: int
    repo: str
    nombre: str
    publica: str
    tipo: str
    formato: str
    entrada: str
    licencia: str
    base: str = ""
    nota: str = ""

    @property
    def url(self) -> str:
        return f"https://huggingface.co/{self.repo}"

    @property
    def es_gguf(self) -> bool:
        return self.formato.startswith("gguf")

    @property
    def licencia_legible(self) -> str:
        if self.licencia == "apache-2.0":
            return "Apache 2.0"
        if self.licencia == "mit":
            return "MIT"
        if self.licencia in ("", "other"):
            return "Propia (ver ficha)"
        return self.licencia


def ruta_por_defecto() -> Path:
    return Path(str(resources.files("modelos_ia").joinpath("catalogo.toml")))


def cargar(ruta: Path | None = None) -> list[Modelo]:
    ruta = ruta or ruta_por_defecto()
    with open(ruta, "rb") as f:
        datos = tomllib.load(f)
    return validar(datos.get("modelo", []))


def validar(entradas: list[dict]) -> list[Modelo]:
    modelos: list[Modelo] = []
    vistos: set[str] = set()
    obligatorios = ("repo", "nombre", "publica", "tipo", "formato", "entrada", "licencia")
    for i, e in enumerate(entradas, start=1):
        faltan = [c for c in obligatorios if c not in e]
        if faltan:
            raise CatalogoInvalido(f"Modelo {i}: faltan los campos {', '.join(faltan)}")
        sobran = set(e) - set(obligatorios) - {"base", "nota"}
        if sobran:
            raise CatalogoInvalido(f"Modelo {i}: campos desconocidos {', '.join(sorted(sobran))}")
        if e["repo"].count("/") != 1:
            raise CatalogoInvalido(f"Modelo {i}: '{e['repo']}' no tiene la forma usuario/nombre")
        if e["repo"].lower() in vistos:
            raise CatalogoInvalido(f"Modelo {i}: '{e['repo']}' está repetido")
        if e["tipo"] not in TIPOS:
            raise CatalogoInvalido(f"Modelo {i}: tipo '{e['tipo']}' no es uno de {', '.join(TIPOS)}")
        if e["formato"] not in FORMATOS:
            raise CatalogoInvalido(f"Modelo {i}: formato '{e['formato']}' no es uno de {', '.join(FORMATOS)}")
        if e["entrada"] not in ENTRADAS:
            raise CatalogoInvalido(f"Modelo {i}: entrada '{e['entrada']}' no es una de {', '.join(k for k in ENTRADAS if k)}")
        vistos.add(e["repo"].lower())
        modelos.append(Modelo(numero=i, **e))
    return modelos


def buscar(modelos: list[Modelo], clave: str) -> Modelo:
    """Busca por número de la lista, por repo exacto o por parte del nombre."""
    if clave.isdigit():
        n = int(clave)
        for m in modelos:
            if m.numero == n:
                return m
        raise KeyError(f"No hay un modelo con el número {n}")
    clave_min = clave.lower()
    for m in modelos:
        if m.repo.lower() == clave_min:
            return m
    coincidencias = [m for m in modelos if clave_min in m.nombre.lower() or clave_min in m.repo.lower()]
    if len(coincidencias) == 1:
        return coincidencias[0]
    if not coincidencias:
        raise KeyError(f"Ningún modelo coincide con '{clave}'")
    nombres = ", ".join(f"{m.numero}. {m.nombre}" for m in coincidencias)
    raise KeyError(f"'{clave}' coincide con varios modelos: {nombres}")
