"""Comprueba que cada modelo del catálogo siga disponible y sin cambios de licencia."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

from . import hf
from .catalogo import PIPELINE_A_ENTRADA, Modelo


@dataclass
class Resultado:
    modelo: Modelo
    problemas: list[str] = field(default_factory=list)  # rompen el catálogo
    avisos: list[str] = field(default_factory=list)  # conviene revisar

    @property
    def ok(self) -> bool:
        return not self.problemas


def revisar(modelo: Modelo, pedir_ficha=hf.ficha) -> Resultado:
    r = Resultado(modelo)
    try:
        f = pedir_ficha(modelo.repo)
    except hf.ErrorHF as e:
        if e.estado in (401, 404):
            r.problemas.append("el repositorio no existe o es privado")
        else:
            r.problemas.append(str(e))
        return r
    if f.privado:
        r.problemas.append("el repositorio es privado")
    if f.deshabilitado:
        r.problemas.append("Hugging Face deshabilitó el repositorio")
    if f.restringido:
        r.avisos.append("ahora pide aceptar condiciones antes de descargar")
    if f.repo.lower() != modelo.repo.lower():
        r.avisos.append(f"el repositorio se movió a {f.repo}")
    if f.licencia and f.licencia != modelo.licencia:
        r.problemas.append(f"la licencia cambió: catálogo '{modelo.licencia}', ficha '{f.licencia}'")
    entrada = PIPELINE_A_ENTRADA.get(f.pipeline)
    if entrada and modelo.entrada and entrada != modelo.entrada:
        r.avisos.append(f"la ficha declara entrada '{entrada}' y el catálogo dice '{modelo.entrada}'")
    return r


def revisar_todos(modelos: list[Modelo], hilos: int = 8, pedir_ficha=hf.ficha) -> list[Resultado]:
    with ThreadPoolExecutor(max_workers=hilos) as ex:
        return list(ex.map(lambda m: revisar(m, pedir_ficha), modelos))
