"""Genera la tabla de modelos del README a partir del catálogo."""

from __future__ import annotations

from .catalogo import ENTRADAS, FORMATOS, TIPOS, Modelo

INICIO = "<!-- tabla:inicio (la genera `modelos-ia readme --escribir`; no editar a mano) -->"
FIN = "<!-- tabla:fin -->"


def tabla(modelos: list[Modelo]) -> str:
    filas = [
        "| # | Modelo | Publica | Tipo | Formato | Entrada | Licencia |",
        "|---|--------|---------|------|---------|---------|----------|",
    ]
    for m in modelos:
        filas.append(
            f"| {m.numero} | [{m.nombre}]({m.url}) | {m.publica} | {TIPOS[m.tipo]} | "
            f"{FORMATOS[m.formato]} | {ENTRADAS[m.entrada]} | {m.licencia_legible} |"
        )
    notas = [f"- **{m.numero}. {m.nombre}**: {m.nota}" for m in modelos if m.nota]
    bloque = "\n".join(filas)
    if notas:
        bloque += "\n\nNotas:\n\n" + "\n".join(notas)
    return bloque


def reemplazar(texto: str, modelos: list[Modelo]) -> str:
    """Reemplaza lo que hay entre los marcadores por la tabla actual."""
    if INICIO not in texto or FIN not in texto:
        raise ValueError("El README no tiene los marcadores de la tabla")
    antes, resto = texto.split(INICIO, 1)
    _, despues = resto.split(FIN, 1)
    return f"{antes}{INICIO}\n{tabla(modelos)}\n{FIN}{despues}"
