"""Genera las tablas del README y las páginas de docs/ a partir de los catálogos."""

from __future__ import annotations

from pathlib import Path

from . import gratis as g
from . import medios as md
from .catalogo import ENTRADAS, FORMATOS, TIPOS, Modelo, ModeloOllama

INICIO = "<!-- tabla:inicio (la genera `modelos-ia readme --escribir`; no editar a mano) -->"
FIN = "<!-- tabla:fin -->"
RESUMEN_INICIO = "<!-- resumen:inicio (lo genera `modelos-ia readme --escribir`; no editar a mano) -->"
RESUMEN_FIN = "<!-- resumen:fin -->"
AVISO = "<!-- Generado por `modelos-ia readme --escribir`. No editar a mano: cambiá el catálogo. -->"


def _minuscula(texto: str) -> str:
    return texto[:1].lower() + texto[1:]


def _celda(texto: str) -> str:
    return str(texto).replace("|", "\\|").replace("\n", " ")


def tabla(modelos: list[Modelo]) -> str:
    filas = [
        "| # | Modelo | Publica | Tipo | Formato | Entrada | Licencia |",
        "|---|--------|---------|------|---------|---------|----------|",
    ]
    for m in modelos:
        filas.append(
            f"| {m.numero} | [{_celda(m.nombre)}]({m.url}) | {_celda(m.publica)} | {TIPOS[m.tipo]} | "
            f"{FORMATOS[m.formato]} | {ENTRADAS[m.entrada]} | {m.licencia_legible} |"
        )
    notas = [f"- **{m.numero}. {m.nombre}**: {m.nota}" for m in modelos if m.nota]
    bloque = "\n".join(filas)
    if notas:
        bloque += "\n\nNotas:\n\n" + "\n".join(notas)
    return bloque


def _entre(texto: str, inicio: str, fin: str, contenido: str) -> str:
    if inicio not in texto or fin not in texto:
        raise ValueError("El README no tiene los marcadores de la tabla")
    antes, resto = texto.split(inicio, 1)
    _, despues = resto.split(fin, 1)
    return f"{antes}{inicio}\n{contenido}\n{fin}{despues}"


def reemplazar(texto: str, modelos: list[Modelo]) -> str:
    """Reemplaza lo que hay entre los marcadores por la tabla actual."""
    return _entre(texto, INICIO, FIN, tabla(modelos))


def resumen(
    modelos: list[Modelo], ollama: list[ModeloOllama], cat: g.Catalogo, medios: list[md.Medio],
) -> str:
    sin_censura = sum(1 for m in modelos if m.tipo == "derivado-sin-censura")
    por_tarea: dict[str, int] = {}
    for a in cat.apis:
        por_tarea[a.tarea] = por_tarea.get(a.tarea, 0) + 1
    tareas_api = ", ".join(f"{n} de {_minuscula(g.TAREAS[t])}" for t, n in por_tarea.items())
    medios_tarea: dict[str, int] = {}
    for m in medios:
        medios_tarea[m.tarea] = medios_tarea.get(m.tarea, 0) + 1
    tareas_med = ", ".join(f"{n} de {_minuscula(md.TAREAS[t])}" for t, n in medios_tarea.items())
    total = len(modelos) + len(ollama) + len(cat.apis) + len(medios)
    return "\n".join([
        f"| Catálogo | Modelos | Comando |",
        f"|----------|--------:|---------|",
        f"| Para correr en tu compu (Hugging Face), {sin_censura} sin censura | {len(modelos)} | `modelos-ia recomendar` |",
        f"| Para correr en tu compu con Ollama | {len(ollama)} | `modelos-ia ollama` |",
        f"| Gratis por API, de {len(cat.proveedores)} proveedores: {tareas_api} | {len(cat.apis)} | `modelos-ia gratis` |",
        f"| Imagen, video, audio y 3D para ComfyUI: {tareas_med} | {len(medios)} | `modelos-ia medios` |",
        f"| **Total** | **{total}** | `modelos-ia buscar <nombre>` |",
    ])


def pagina_gratis(cat: g.Catalogo) -> str:
    cuenta: dict[str, int] = {}
    for a in cat.apis:
        cuenta[a.proveedor] = cuenta.get(a.proveedor, 0) + 1
    lineas = [
        AVISO,
        "",
        "# Modelos gratis por API",
        "",
        f"{len(cat.apis)} modelos de {len(cat.proveedores)} proveedores que se pueden usar sin pagar, "
        "con una clave gratis o sin clave. Los datos vienen del catálogo público mensual de "
        f"[freellmapi](https://github.com/tashfeenahmed/freellmapi) (versión {cat.version}) y se actualizan "
        "con `python scripts/importar_gratis.py`.",
        "",
        "Los cupos los pone cada proveedor y cambian seguido. Antes de depender de uno, mirá su página. "
        "Los textos de cupo de cada modelo están en inglés, como los publica freellmapi.",
        "",
        "Para usar varios a la vez detrás de una sola dirección compatible con OpenAI, con cambio "
        "automático cuando uno se queda sin cupo, podés instalar freellmapi.",
        "",
        "## Proveedores",
        "",
        "| Proveedor | Modelos | Condiciones | Dónde sacar la clave |",
        "|-----------|--------:|-------------|----------------------|",
    ]
    for p in sorted(cat.proveedores.values(), key=lambda p: (-cuenta.get(p.id, 0), p.nombre.lower())):
        clave = "No hace falta" if p.sin_clave else (f"<{p.url_clave}>" if p.url_clave else "Ver su sitio")
        lineas.append(f"| {_celda(p.nombre)} (`{p.id}`) | {cuenta.get(p.id, 0)} | {_celda(p.condiciones)} | {clave} |")
    for tarea, titulo in g.TAREAS.items():
        apis = g.ordenar([a for a in cat.apis if a.tarea == tarea])
        if not apis:
            continue
        lineas += ["", f"## {titulo} ({len(apis)})", ""]
        if tarea == "chat":
            lineas += [
                "| Modelo | Proveedor | ID para la API | Tamaño | Contexto | Imágenes | Herramientas | Límites |",
                "|--------|-----------|----------------|--------|---------:|:--------:|:------------:|---------|",
            ]
            for a in apis:
                lim = a.limites or a.tokens_mes
                lineas.append(
                    f"| {_celda(a.nombre)} | {_celda(cat.proveedores[a.proveedor].nombre)} | `{_celda(a.modelo)}` | "
                    f"{a.tamano} | {g.formato_numero(a.contexto) if a.contexto else ''} | "
                    f"{'sí' if a.vision else ''} | {'sí' if a.herramientas else ''} | {_celda(lim)} |"
                )
        else:
            lineas += [
                "| Modelo | Proveedor | ID para la API | Cupo |",
                "|--------|-----------|----------------|------|",
            ]
            for a in apis:
                extra = f" · {a.dimensiones} dimensiones" if a.dimensiones else ""
                lineas.append(
                    f"| {_celda(a.nombre)} | {_celda(cat.proveedores[a.proveedor].nombre)} | `{_celda(a.modelo)}` | "
                    f"{_celda((a.cupo or a.limites) + extra)} |"
                )
    return "\n".join(lineas) + "\n"


def pagina_medios(medios: list[md.Medio]) -> str:
    lineas = [
        AVISO,
        "",
        "# Imagen, video, audio y 3D",
        "",
        f"{len(medios)} paquetes para [ComfyUI](https://github.com/comfyanonymous/ComfyUI). Cada uno trae todos "
        "los archivos que hacen falta y la carpeta de `ComfyUI/models` donde va cada uno. "
        "`modelos-ia medios <número>` te da los comandos para bajarlos.",
        "",
        "Los datos (enlaces, tamaños, sumas SHA-256 y memoria de video) vienen del catálogo de "
        "[locally-uncensored](https://github.com/PurpleDoubleD/locally-uncensored). "
        "La VRAM es la que hace falta como mínimo y la que alcanza para trabajar cómodo.",
    ]
    for tarea, titulo in md.TAREAS.items():
        grupo = [m for m in medios if m.tarea == tarea]
        if not grupo:
            continue
        lineas += [
            "", f"## {titulo} ({len(grupo)})", "",
            "| # | Modelo | VRAM | Descarga | Archivos | Sin censura |",
            "|---|--------|------|---------:|---------:|:-----------:|",
        ]
        for m in grupo:
            nombre = f"[{_celda(m.nombre)}]({m.url})" if m.url else _celda(m.nombre)
            lineas.append(
                f"| {m.numero} | {nombre} | {m.vram_min:g}-{m.vram_comoda:g} GB | {m.tamano_gb:.1f} GB | "
                f"{len(m.archivos)} | {'sí' if m.sin_censura else ''} |"
            )
    return "\n".join(lineas) + "\n"


def pagina_ollama(ollama: list[ModeloOllama]) -> str:
    lineas = [
        AVISO,
        "",
        "# Modelos para Ollama",
        "",
        f"{len(ollama)} modelos que se bajan con [Ollama](https://ollama.com) y no tienen un repositorio en "
        "Hugging Face. Origen: el catálogo de [locally-uncensored](https://github.com/PurpleDoubleD/locally-uncensored).",
        "",
        "| Modelo | Comando | Tamaño | Sin censura |",
        "|--------|---------|-------:|:-----------:|",
    ]
    for o in ollama:
        tam = f"{o.tamano_gb:.1f} GB" if o.tamano_gb else ""
        lineas.append(f"| [{_celda(o.nombre)}]({o.url}) | `{o.comando}` | {tam} | {'sí' if o.sin_censura else ''} |")
    return "\n".join(lineas) + "\n"


def archivos(
    readme: Path, modelos: list[Modelo], ollama: list[ModeloOllama], cat: g.Catalogo, medios: list[md.Medio],
) -> dict[Path, str]:
    """Todo lo que genera `readme --escribir`: el README y las páginas de docs/."""
    texto = readme.read_text(encoding="utf-8")
    texto = reemplazar(texto, modelos)
    if RESUMEN_INICIO in texto:
        texto = _entre(texto, RESUMEN_INICIO, RESUMEN_FIN, resumen(modelos, ollama, cat, medios))
    docs = readme.parent / "docs"
    return {
        readme: texto,
        docs / "gratis.md": pagina_gratis(cat),
        docs / "medios.md": pagina_medios(medios),
        docs / "ollama.md": pagina_ollama(ollama),
    }
