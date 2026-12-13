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
    "derivado": "Derivado de la comunidad",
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
    origen: str = ""  # catálogo del que vino, si no lo sumamos a mano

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
        return licencia_legible(self.licencia)


LICENCIAS = {
    "apache-2.0": "Apache 2.0",
    "mit": "MIT",
    "gemma": "Gemma",
    "llama3": "Llama 3",
    "llama3.1": "Llama 3.1",
    "llama3.2": "Llama 3.2",
    "llama3.3": "Llama 3.3",
}


def licencia_legible(licencia: str) -> str:
    if licencia in ("", "other"):
        return "Propia (ver ficha)"
    return LICENCIAS.get(licencia, licencia)


@dataclass(frozen=True)
class ModeloOllama:
    """Un modelo que se baja con `ollama pull` y no está en Hugging Face."""

    etiqueta: str
    nombre: str
    tamano_gb: float = 0.0
    sin_censura: bool = False
    ollama_minimo: str = ""
    origen: str = ""

    @property
    def comando(self) -> str:
        return f"ollama pull {self.etiqueta}"

    @property
    def url(self) -> str:
        nombre = self.etiqueta.split(":", 1)[0]
        return f"https://ollama.com/{nombre if '/' in nombre else 'library/' + nombre}"


def ruta_por_defecto() -> Path:
    return Path(str(resources.files("modelos_ia").joinpath("catalogo.toml")))


def _leer(ruta: Path | None) -> dict:
    with open(ruta or ruta_por_defecto(), "rb") as f:
        return tomllib.load(f)


def cargar(ruta: Path | None = None) -> list[Modelo]:
    return validar(_leer(ruta).get("modelo", []))


def cargar_ollama(ruta: Path | None = None) -> list[ModeloOllama]:
    salida = []
    vistas: set[str] = set()
    for i, e in enumerate(_leer(ruta).get("ollama", []), start=1):
        if "etiqueta" not in e or "nombre" not in e:
            raise CatalogoInvalido(f"Modelo de Ollama {i}: faltan etiqueta o nombre")
        if e["etiqueta"] in vistas:
            raise CatalogoInvalido(f"Modelo de Ollama {i}: '{e['etiqueta']}' está repetido")
        vistas.add(e["etiqueta"])
        try:
            salida.append(ModeloOllama(**e))
        except TypeError as err:
            raise CatalogoInvalido(f"Modelo de Ollama {i}: {err}") from err
    return salida


def validar(entradas: list[dict]) -> list[Modelo]:
    modelos: list[Modelo] = []
    vistos: set[str] = set()
    obligatorios = ("repo", "nombre", "publica", "tipo", "formato", "entrada", "licencia")
    for i, e in enumerate(entradas, start=1):
        faltan = [c for c in obligatorios if c not in e]
        if faltan:
            raise CatalogoInvalido(f"Modelo {i}: faltan los campos {', '.join(faltan)}")
        sobran = set(e) - set(obligatorios) - {"base", "nota", "origen"}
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
