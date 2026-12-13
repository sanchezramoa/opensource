"""Detecta la memoria del equipo: RAM y VRAM de la placa de video."""

from __future__ import annotations

import ctypes
import platform
import shutil
import subprocess
from dataclasses import dataclass


@dataclass(frozen=True)
class Equipo:
    ram_gb: float
    vram_gb: float
    gpu: str  # descripción para mostrar
    memoria_unificada: bool = False  # Apple Silicon: la GPU usa la RAM


def _ram_windows() -> float:
    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong),
            ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    estado = MEMORYSTATUSEX()
    estado.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(estado))  # type: ignore[attr-defined]
    return estado.ullTotalPhys / 1e9


def _ram_linux() -> float:
    with open("/proc/meminfo", encoding="ascii") as f:
        for linea in f:
            if linea.startswith("MemTotal:"):
                return int(linea.split()[1]) * 1024 / 1e9
    return 0.0


def _ram_mac() -> float:
    salida = subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True, check=True)
    return int(salida.stdout.strip()) / 1e9


def ram_gb() -> float:
    sistema = platform.system()
    try:
        if sistema == "Windows":
            return _ram_windows()
        if sistema == "Darwin":
            return _ram_mac()
        return _ram_linux()
    except (OSError, subprocess.SubprocessError, ValueError):
        return 0.0


def vram_nvidia() -> tuple[float, str]:
    """Suma la memoria de todas las placas NVIDIA. Devuelve (GB, nombres)."""
    if not shutil.which("nvidia-smi"):
        return 0.0, ""
    try:
        salida = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, check=True, timeout=15,
        )
    except (OSError, subprocess.SubprocessError):
        return 0.0, ""
    total_mib = 0
    nombres = []
    for linea in salida.stdout.strip().splitlines():
        nombre, _, mib = linea.rpartition(",")
        try:
            total_mib += int(mib.strip())
            nombres.append(nombre.strip())
        except ValueError:
            continue
    return total_mib * 1024 * 1024 / 1e9, " + ".join(nombres)


def detectar(ram: float | None = None, vram: float | None = None) -> Equipo:
    """Detecta el equipo. Los valores pasados a mano tienen prioridad."""
    ram_detectada = ram if ram is not None else ram_gb()
    if vram is not None:
        return Equipo(ram_detectada, vram, "indicada a mano")
    if platform.system() == "Darwin" and platform.machine() == "arm64":
        # En Apple Silicon la GPU puede usar alrededor de 3/4 de la memoria.
        return Equipo(ram_detectada, ram_detectada * 0.75, "Apple Silicon (memoria unificada)", True)
    gb, nombres = vram_nvidia()
    return Equipo(ram_detectada, gb, nombres or "sin GPU NVIDIA detectada")
