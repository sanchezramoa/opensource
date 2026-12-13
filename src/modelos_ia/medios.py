"""Modelos de imagen, video, audio y 3D para ComfyUI (medios.toml).

Cada paquete trae todos los archivos que hacen falta para usarlo y la carpeta
de ComfyUI/models donde va cada uno.
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path

from .catalogo import CatalogoInvalido

TAREAS = {
    "imagen": "Imagen",
    "video": "Video",
    "audio": "Audio",
    "lipsync": "Sincronizar labios",
    "movimiento": "Movimiento",
    "escalado": "Escalado",
    "3d": "3D",
    "complemento": "Complemento (LoRA)",
}
HF = re.compile(r"^https://huggingface\.co/([^/]+/[^/]+)/resolve/([^/]+)/(.+)$")


@dataclass(frozen=True)
class ArchivoMedio:
    url: str
    nombre: str
    carpeta: str
    tamano_gb: float
    sha256: str = ""

    def comando(self, raiz: str = "ComfyUI/models") -> str:
        """Comando para bajar el archivo a la carpeta de ComfyUI que le toca."""
        destino = f"{raiz}/{self.carpeta}" if self.carpeta else raiz
        m = HF.match(self.url)
        # hf download conserva las subcarpetas del repositorio; ComfyUI quiere el
        # archivo suelto en su carpeta, con el nombre del catálogo. Si no coincide,
        # se baja con curl directo al lugar correcto.
        if m and m.group(3) == self.nombre:
            repo, revision, ruta = m.groups()
            rev = "" if revision == "main" else f" --revision {revision}"
            return f'hf download {repo} "{ruta}"{rev} --local-dir "{destino}"'
        return f'curl -L --create-dirs -o "{destino}/{self.nombre}" "{self.url}"'


@dataclass(frozen=True)
class Medio:
    numero: int
    nombre: str
    tarea: str
    vram_min: float
    vram_comoda: float
    sin_censura: bool = False
    etiquetas: tuple[str, ...] = ()
    url: str = ""
    nodos: tuple[str, ...] = ()
    complementa: str = ""
    origen: str = ""
    archivos: tuple[ArchivoMedio, ...] = field(default_factory=tuple)

    @property
    def tamano_gb(self) -> float:
        return round(sum(a.tamano_gb for a in self.archivos), 2)

    def entra(self, vram_gb: float) -> str:
        """'comoda', 'justa' o 'no' según la memoria de la placa de video."""
        if vram_gb >= self.vram_comoda:
            return "comoda"
        if vram_gb >= self.vram_min:
            return "justa"
        return "no"


def ruta_por_defecto() -> Path:
    return Path(str(resources.files("modelos_ia").joinpath("medios.toml")))


def cargar(ruta: Path | None = None) -> list[Medio]:
    with open(ruta or ruta_por_defecto(), "rb") as f:
        datos = tomllib.load(f)
    salida = []
    for i, e in enumerate(datos.get("medio", []), start=1):
        e = dict(e)
        archivos = e.pop("archivo", [])
        if not archivos:
            raise CatalogoInvalido(f"Medio {i} ({e.get('nombre')}): no tiene archivos")
        if e.get("tarea") not in TAREAS:
            raise CatalogoInvalido(f"Medio {i}: tarea '{e.get('tarea')}' no es una de {', '.join(TAREAS)}")
        for clave in ("etiquetas", "nodos"):
            if clave in e:
                e[clave] = tuple(e[clave])
        try:
            arch = tuple(ArchivoMedio(**a) for a in archivos)
            salida.append(Medio(numero=i, archivos=arch, **e))
        except TypeError as err:
            raise CatalogoInvalido(f"Medio {i}: {err}") from err
    return salida


def buscar(medios: list[Medio], clave: str) -> Medio:
    if clave.isdigit():
        for m in medios:
            if m.numero == int(clave):
                return m
        raise KeyError(f"No hay un modelo de imagen, video o audio con el número {clave}")
    coincidencias = [m for m in medios if clave.lower() in m.nombre.lower()]
    if len(coincidencias) == 1:
        return coincidencias[0]
    if not coincidencias:
        raise KeyError(f"Ningún modelo de imagen, video o audio coincide con '{clave}'")
    nombres = ", ".join(f"{m.numero}. {m.nombre}" for m in coincidencias)
    raise KeyError(f"'{clave}' coincide con varios: {nombres}")
