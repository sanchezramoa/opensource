"""Calcula si una variante entra en el equipo y arma los comandos para usarla.

La memoria necesaria es una estimación: tamaño de los pesos + 10 % + 1,5 GB
para el contexto y el programa. Con contextos largos hace falta más.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from pathlib import PurePosixPath

from .catalogo import Modelo
from .equipo import Equipo
from .variantes import Variante

MARGEN = 1.10
EXTRA_GB = 1.5
# Parte de la RAM que se puede usar para el modelo sin ahogar el sistema.
RAM_USABLE = 0.80


class Lugar(IntEnum):
    """Dónde corre la variante. Más alto es mejor."""

    NO_ENTRA = 0
    CPU = 1  # solo procesador y RAM: anda, pero lento
    GPU_Y_RAM = 2  # parte en la placa de video, parte en RAM
    GPU = 3  # entra entera en la placa de video


DESCRIPCION = {
    Lugar.GPU: "entra en la placa de video",
    Lugar.GPU_Y_RAM: "entra repartida entre placa de video y RAM (más lento)",
    Lugar.CPU: "corre solo con procesador y RAM (lento)",
    Lugar.NO_ENTRA: "no entra en este equipo",
}


def memoria_necesaria_gb(v: Variante) -> float:
    return v.gb * MARGEN + EXTRA_GB


def donde_corre(v: Variante, e: Equipo) -> Lugar:
    necesaria = memoria_necesaria_gb(v)
    if e.memoria_unificada:
        return Lugar.GPU if necesaria <= e.vram_gb else Lugar.NO_ENTRA
    if e.vram_gb > 0 and necesaria <= e.vram_gb:
        return Lugar.GPU
    if v.formato != "gguf":
        # Los pesos originales con Transformers o vLLM necesitan entrar en la GPU.
        return Lugar.NO_ENTRA
    ram_util = e.ram_gb * RAM_USABLE
    if e.vram_gb > 0 and necesaria <= e.vram_gb + ram_util:
        return Lugar.GPU_Y_RAM
    if necesaria <= ram_util:
        return Lugar.CPU
    return Lugar.NO_ENTRA


@dataclass(frozen=True)
class Recomendacion:
    modelo: Modelo
    variante: Variante | None
    lugar: Lugar


def elegir(modelo: Modelo, variantes: list[Variante], e: Equipo) -> Recomendacion:
    """Elige el mejor lugar posible y, dentro de ese lugar, la variante más grande."""
    completas = [v for v in variantes if v.completa]
    if not completas:
        return Recomendacion(modelo, None, Lugar.NO_ENTRA)
    evaluadas = [(donde_corre(v, e), v) for v in completas]
    mejor_lugar = max(l for l, _ in evaluadas)
    if mejor_lugar == Lugar.NO_ENTRA:
        return Recomendacion(modelo, min(completas, key=lambda v: v.tamano), Lugar.NO_ENTRA)
    candidatas = [v for l, v in evaluadas if l == mejor_lugar]
    return Recomendacion(modelo, max(candidatas, key=lambda v: v.tamano), mejor_lugar)


def _patron_descarga(v: Variante) -> str:
    if len(v.archivos) == 1:
        return v.archivos[0]
    padre = PurePosixPath(v.primer_archivo).parent
    comunes = PurePosixPath(v.primer_archivo).name
    # Prefijo común de los nombres de archivo de la variante.
    for a in v.archivos[1:]:
        nombre = PurePosixPath(a).name
        i = 0
        while i < min(len(comunes), len(nombre)) and comunes[i] == nombre[i]:
            i += 1
        comunes = comunes[:i]
    patron = f"{comunes}*"
    return patron if str(padre) == "." else f"{padre}/{patron}"


def comandos(m: Modelo, v: Variante) -> list[str]:
    """Comandos para descargar y abrir la variante. Una línea por comando."""
    carpeta = f"modelos/{m.repo.split('/')[1]}"
    if v.formato == "safetensors":
        return [
            f'hf download {m.repo} --local-dir "{carpeta}"',
            f"vllm serve {m.repo}",
        ]
    lineas = [f'hf download {m.repo} --include "{_patron_descarga(v)}" --local-dir "{carpeta}"']
    if v.hay_que_unir:
        partes = [f"{carpeta}/{a}" for a in v.archivos]
        destino = f"{carpeta}/{v.archivo_unido}"
        lineas.append("# Unir las partes (Linux o macOS):")
        lineas.append(f'cat {" ".join(chr(34) + p + chr(34) for p in partes)} > "{destino}"')
        lineas.append("# Unir las partes (Windows, cmd):")
        win = "+".join(chr(34) + p.replace("/", chr(92)) + chr(34) for p in partes)
        lineas.append(f'copy /b {win} "{destino.replace("/", chr(92))}"')
        lineas.append(f'llama-server -m "{destino}"')
    else:
        lineas.append(f'llama-server -m "{carpeta}/{v.primer_archivo}"')
    return lineas
