"""Modelos que se pueden usar gratis por API (gratis.toml).

Los datos vienen del catálogo público de freellmapi y se actualizan con
scripts/importar_gratis.py. Acá solo se cargan, se validan y se filtran.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from importlib import resources
from pathlib import Path

from .catalogo import CatalogoInvalido

TAREAS = {
    "chat": "Chat",
    "embeddings": "Embeddings",
    "transcripcion": "Transcripción de audio",
    "video": "Video",
    "decision": "Decisiones (sí/no, clasificar)",
    "traduccion": "Traducción",
}


@dataclass(frozen=True)
class Proveedor:
    id: str
    nombre: str
    url_clave: str = ""
    condiciones: str = ""
    sin_clave: bool = False


@dataclass(frozen=True)
class Api:
    proveedor: str
    modelo: str
    nombre: str
    tarea: str
    contexto: int | None = None
    rpm: int | None = None
    rpd: int | None = None
    tpm: int | None = None
    tpd: int | None = None
    tokens_mes: str = ""
    cupo: str = ""
    vision: bool | None = None
    herramientas: bool | None = None
    ranking: int | None = None  # 1 = el más capaz dentro de su proveedor
    velocidad: int | None = None  # 1 = el más rápido
    tamano: str = ""  # Frontier, Large, Medium o Small
    dimensiones: int | None = None  # solo embeddings

    @property
    def limites(self) -> str:
        """Los límites que declara el proveedor, en una línea."""
        partes = []
        for valor, unidad in (
            (self.rpm, "pedidos/min"),
            (self.rpd, "pedidos/día"),
            (self.tpm, "tokens/min"),
            (self.tpd, "tokens/día"),
        ):
            if valor:
                partes.append(f"{formato_numero(valor)} {unidad}")
        return " · ".join(partes)


@dataclass(frozen=True)
class Catalogo:
    version: str
    proveedores: dict[str, Proveedor]
    apis: list[Api]


def formato_numero(n: int | float) -> str:
    """1048576 -> 1M, 250000 -> 250K, 30 -> 30."""
    for divisor, sufijo in ((1_000_000, "M"), (1_000, "K")):
        if n >= divisor:
            v = n / divisor
            if v >= 10 or abs(v - round(v)) < 0.05:
                return f"{round(v)}{sufijo}"
            return f"{v:.1f}{sufijo}"
    return str(int(n))


def ruta_por_defecto() -> Path:
    return Path(str(resources.files("modelos_ia").joinpath("gratis.toml")))


def cargar(ruta: Path | None = None) -> Catalogo:
    with open(ruta or ruta_por_defecto(), "rb") as f:
        datos = tomllib.load(f)
    proveedores: dict[str, Proveedor] = {}
    for i, p in enumerate(datos.get("proveedor", []), start=1):
        try:
            prov = Proveedor(**p)
        except TypeError as e:
            raise CatalogoInvalido(f"Proveedor {i}: {e}") from e
        if prov.id in proveedores:
            raise CatalogoInvalido(f"Proveedor {i}: '{prov.id}' está repetido")
        proveedores[prov.id] = prov
    apis: list[Api] = []
    vistas: set[tuple[str, str, str]] = set()
    for i, a in enumerate(datos.get("api", []), start=1):
        try:
            api = Api(**a)
        except TypeError as e:
            raise CatalogoInvalido(f"Modelo gratis {i}: {e}") from e
        if api.proveedor not in proveedores:
            raise CatalogoInvalido(f"Modelo gratis {i}: el proveedor '{api.proveedor}' no está declarado")
        if api.tarea not in TAREAS:
            raise CatalogoInvalido(f"Modelo gratis {i}: tarea '{api.tarea}' no es una de {', '.join(TAREAS)}")
        clave = (api.proveedor, api.modelo, api.tarea)
        if clave in vistas:
            raise CatalogoInvalido(f"Modelo gratis {i}: '{api.proveedor}/{api.modelo}' está repetido")
        vistas.add(clave)
        apis.append(api)
    return Catalogo(datos.get("version", ""), proveedores, apis)


def filtrar(
    apis: list[Api],
    *,
    tarea: str | None = None,
    proveedor: str | None = None,
    buscar: str | None = None,
    vision: bool = False,
    herramientas: bool = False,
    contexto_min: int = 0,
) -> list[Api]:
    texto = (buscar or "").lower()
    salida = []
    for a in apis:
        if tarea and a.tarea != tarea:
            continue
        if proveedor and a.proveedor != proveedor:
            continue
        if texto and texto not in a.nombre.lower() and texto not in a.modelo.lower():
            continue
        if vision and not a.vision:
            continue
        if herramientas and not a.herramientas:
            continue
        if contexto_min and (a.contexto or 0) < contexto_min:
            continue
        salida.append(a)
    return salida


ORDEN_TAMANO = {"Frontier": 0, "Large": 1, "Medium": 2, "Small": 3}


def ordenar(apis: list[Api]) -> list[Api]:
    """Los más capaces primero: por tamaño declarado y después por contexto."""
    return sorted(
        apis,
        key=lambda a: (ORDEN_TAMANO.get(a.tamano, 9), -(a.contexto or 0), a.ranking or 9999, a.nombre.lower()),
    )


def como_usar(prov: Proveedor, api: Api) -> list[str]:
    """Pasos para empezar a usarlo."""
    lineas = []
    if prov.url_clave and not prov.sin_clave:
        lineas.append(f"1. Sacá la clave gratis en {prov.url_clave}")
    elif prov.sin_clave:
        lineas.append("1. No hace falta clave.")
    lineas.append(f"2. Pedí el modelo \"{api.modelo}\" a la API de {prov.nombre}.")
    lineas.append(
        "Para usar varios proveedores detrás de una sola dirección compatible con OpenAI, "
        "con cambio automático cuando uno se queda sin cupo: https://github.com/tashfeenahmed/freellmapi"
    )
    return lineas
