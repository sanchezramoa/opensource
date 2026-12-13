"""Línea de comandos: modelos-ia lista | info | recomendar | verificar | readme."""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import __version__, ajuste, catalogo, equipo, hf, readme, variantes, verificar
from .catalogo import ENTRADAS, FORMATOS, TIPOS


def _salida_utf8() -> None:
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
        except (AttributeError, ValueError):
            pass


def cmd_lista(args, modelos) -> int:
    elegidos = [
        m for m in modelos
        if (not args.tipo or m.tipo == args.tipo) and (not args.formato or m.formato.startswith(args.formato))
    ]
    if args.json:
        print(json.dumps([m.__dict__ | {"url": m.url} for m in elegidos], ensure_ascii=False, indent=2))
        return 0
    for m in elegidos:
        print(f"{m.numero:>2}. {m.nombre}")
        print(f"    {TIPOS[m.tipo]} · {FORMATOS[m.formato]} · {ENTRADAS[m.entrada]} · {m.licencia_legible}")
        print(f"    {m.url}")
    return 0


def _equipo(args) -> equipo.Equipo:
    e = equipo.detectar(ram=args.ram, vram=args.vram)
    print(f"Equipo: {e.ram_gb:.0f} GB de RAM · {e.vram_gb:.0f} GB de VRAM ({e.gpu})")
    if e.ram_gb == 0:
        print("No pude leer la RAM. Indicala con --ram, por ejemplo --ram 32.")
    print("Memoria necesaria estimada: pesos + 10 % + 1,5 GB. Con contextos largos hace falta más.\n")
    return e


def cmd_info(args, modelos) -> int:
    m = catalogo.buscar(modelos, args.modelo)
    e = _equipo(args)
    archivos = hf.archivos(m.repo)
    vs = variantes.agrupar(archivos)
    print(f"{m.numero}. {m.nombre} ({m.url})")
    if m.nota:
        print(f"Nota: {m.nota}")
    if variantes.tiene_proyector_vision(archivos):
        print("Incluye un proyector de visión (mmproj) para leer imágenes con llama.cpp.")
    if not vs:
        print("No encontré archivos de pesos en el repositorio.")
        return 1
    print(f"\n{'Variante':<28}{'Tamaño':>10}{'Necesita':>11}  Dónde corre")
    for v in vs:
        lugar = ajuste.donde_corre(v, e)
        marca = "" if v.completa else "  (faltan archivos)"
        print(f"{v.nombre:<28}{v.gb:>8.1f} GB{ajuste.memoria_necesaria_gb(v):>8.1f} GB  {ajuste.DESCRIPCION[lugar]}{marca}")
    rec = ajuste.elegir(m, vs, e)
    if rec.variante and rec.lugar != ajuste.Lugar.NO_ENTRA:
        print(f"\nRecomendada: {rec.variante.nombre}. Para usarla:")
        for linea in ajuste.comandos(m, rec.variante):
            print(f"  {linea}")
    return 0


def cmd_recomendar(args, modelos) -> int:
    e = _equipo(args)
    elegidos = [m for m in modelos if not args.tipo or m.tipo == args.tipo]

    def evaluar(m):
        try:
            return ajuste.elegir(m, variantes.agrupar(hf.archivos(m.repo)), e), None
        except hf.ErrorHF as err:
            return None, (m, err)

    with ThreadPoolExecutor(max_workers=6) as ex:
        resultados = list(ex.map(evaluar, elegidos))

    recs = [r for r, _ in resultados if r]
    errores = [x for _, x in resultados if x]
    entran = sorted(
        (r for r in recs if r.lugar != ajuste.Lugar.NO_ENTRA),
        key=lambda r: (-r.lugar, -(r.variante.tamano if r.variante else 0)),
    )
    no_entran = [r for r in recs if r.lugar == ajuste.Lugar.NO_ENTRA]

    if entran:
        print("Modelos que podés correr, del más rápido al más lento:\n")
        for r in entran:
            v = r.variante
            print(f"{r.modelo.numero:>2}. {r.modelo.nombre}: {v.nombre}, {v.gb:.1f} GB, {ajuste.DESCRIPCION[r.lugar]}")
        print("\nPara ver los comandos de descarga: modelos-ia info <número>")
    else:
        print("Ningún modelo del catálogo entra en este equipo.")
    if no_entran:
        print("\nNo entran:")
        for r in no_entran:
            minimo = f" (la variante más chica necesita {ajuste.memoria_necesaria_gb(r.variante):.0f} GB)" if r.variante else ""
            print(f"{r.modelo.numero:>2}. {r.modelo.nombre}{minimo}")
    for m, err in errores:
        print(f"\nNo pude consultar {m.nombre}: {err}", file=sys.stderr)
    return 0


def cmd_verificar(args, modelos) -> int:
    resultados = verificar.revisar_todos(modelos)
    hay_problemas = any(not r.ok for r in resultados)
    if args.json:
        print(json.dumps(
            [{"repo": r.modelo.repo, "problemas": r.problemas, "avisos": r.avisos} for r in resultados],
            ensure_ascii=False, indent=2,
        ))
    else:
        for r in resultados:
            estado = "OK " if r.ok else "MAL"
            print(f"[{estado}] {r.modelo.numero:>2}. {r.modelo.nombre}")
            for p in r.problemas:
                print(f"        problema: {p}")
            for a in r.avisos:
                print(f"        aviso: {a}")
        malos = sum(1 for r in resultados if not r.ok)
        print(f"\n{len(resultados) - malos} de {len(resultados)} modelos sin problemas.")
    return 1 if hay_problemas else 0


def cmd_readme(args, modelos) -> int:
    if not args.escribir and not args.comprobar:
        print(readme.tabla(modelos))
        return 0
    ruta = Path(args.archivo)
    actual = ruta.read_text(encoding="utf-8")
    nuevo = readme.reemplazar(actual, modelos)
    if args.comprobar:
        if nuevo != actual:
            print(f"{ruta} no coincide con el catálogo. Corré: modelos-ia readme --escribir", file=sys.stderr)
            return 1
        print(f"{ruta} está al día.")
        return 0
    ruta.write_text(nuevo, encoding="utf-8", newline="\n")
    print(f"Tabla actualizada en {ruta}.")
    return 0


def construir_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="modelos-ia",
        description="Catálogo de modelos de IA abiertos y qué variante corre en tu equipo.",
    )
    p.add_argument("--version", action="version", version=f"modelos-ia {__version__}")
    p.add_argument("--catalogo", type=Path, help="usar otro archivo de catálogo (TOML)")
    sub = p.add_subparsers(dest="comando", required=True)

    s = sub.add_parser("lista", help="muestra los modelos del catálogo")
    s.add_argument("--tipo", choices=list(TIPOS))
    s.add_argument("--formato", choices=["gguf", "safetensors", "bf16"])
    s.add_argument("--json", action="store_true", help="salida en JSON")
    s.set_defaults(func=cmd_lista)

    for nombre, ayuda, func in (
        ("recomendar", "dice qué modelos corren en tu equipo", cmd_recomendar),
        ("info", "variantes de un modelo, cuánta memoria piden y cómo descargarlo", cmd_info),
    ):
        s = sub.add_parser(nombre, help=ayuda)
        if nombre == "info":
            s.add_argument("modelo", help="número de la lista, repositorio o parte del nombre")
        else:
            s.add_argument("--tipo", choices=list(TIPOS))
        s.add_argument("--ram", type=float, help="RAM en GB (si no, se detecta)")
        s.add_argument("--vram", type=float, help="VRAM en GB (si no, se detecta; 0 = sin GPU)")
        s.set_defaults(func=func)

    s = sub.add_parser("verificar", help="comprueba enlaces y licencias contra Hugging Face")
    s.add_argument("--json", action="store_true", help="salida en JSON")
    s.set_defaults(func=cmd_verificar)

    s = sub.add_parser("readme", help="genera la tabla del README desde el catálogo")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--escribir", action="store_true", help="actualiza la tabla en el archivo")
    g.add_argument("--comprobar", action="store_true", help="falla si el archivo no está al día")
    s.add_argument("--archivo", default="README.md")
    s.set_defaults(func=cmd_readme)
    return p


def main(argv: list[str] | None = None) -> int:
    _salida_utf8()
    args = construir_parser().parse_args(argv)
    try:
        modelos = catalogo.cargar(args.catalogo)
        return args.func(args, modelos)
    except (catalogo.CatalogoInvalido, KeyError, hf.ErrorHF, ValueError, OSError) as e:
        mensaje = e.args[0] if isinstance(e, KeyError) and e.args else e
        print(f"Error: {mensaje}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
