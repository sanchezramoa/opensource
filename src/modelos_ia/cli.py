"""Línea de comandos de modelos-ia.

Modelos locales: lista | info | recomendar | ollama | verificar.
Gratis por API: gratis | proveedores. Imagen, video y audio: medios.
Todo junto: buscar | resumen. Documentación: readme.
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import __version__, ajuste, catalogo, equipo, gratis, hf, medios, readme, variantes, verificar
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
        if (not args.tipo or m.tipo == args.tipo)
        and (not args.formato or m.formato.startswith(args.formato))
        and (not args.origen or m.origen == _origen(args.origen))
    ]
    if args.json:
        print(json.dumps([m.__dict__ | {"url": m.url} for m in elegidos], ensure_ascii=False, indent=2))
        return 0
    for m in elegidos:
        print(f"{m.numero:>3}. {m.nombre}")
        print(f"     {TIPOS[m.tipo]} · {FORMATOS[m.formato]} · {ENTRADAS[m.entrada]} · {m.licencia_legible}")
        print(f"     {m.url}")
    print(f"\n{len(elegidos)} modelos. Para ver variantes y comandos: modelos-ia info <número>")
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
    elegidos = [
        m for m in modelos
        if (not args.tipo or m.tipo == args.tipo) and (not args.origen or m.origen == _origen(args.origen))
    ]
    print(f"Consultando {len(elegidos)} modelos en Hugging Face (la primera vez tarda un poco)...\n", file=sys.stderr)

    def evaluar(m):
        try:
            return ajuste.elegir(m, variantes.agrupar(hf.archivos(m.repo)), e), None
        except hf.ErrorHF as err:
            return None, (m, err)

    with ThreadPoolExecutor(max_workers=12) as ex:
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
            print(f"{r.modelo.numero:>3}. {r.modelo.nombre}: {v.nombre}, {v.gb:.1f} GB, {ajuste.DESCRIPCION[r.lugar]}")
        print("\nPara ver los comandos de descarga: modelos-ia info <número>")
    else:
        print("Ningún modelo del catálogo entra en este equipo.")
    if no_entran:
        print("\nNo entran:")
        for r in no_entran:
            minimo = f" (la variante más chica necesita {ajuste.memoria_necesaria_gb(r.variante):.0f} GB)" if r.variante else ""
            print(f"{r.modelo.numero:>3}. {r.modelo.nombre}{minimo}")
    for m, err in errores:
        print(f"\nNo pude consultar {m.nombre}: {err}", file=sys.stderr)
    return 0

ORIGENES = {"propio": "", "locally-uncensored": "locally-uncensored"}


def _origen(valor: str) -> str:
    return ORIGENES[valor]


def _si_no(v: bool | None) -> str:
    return "sí" if v else ("no" if v is False else "sin dato")


def cmd_ollama(args, modelos) -> int:
    lista = [o for o in catalogo.cargar_ollama(args.catalogo) if not args.sin_censura or o.sin_censura]
    if args.json:
        print(json.dumps([o.__dict__ | {"comando": o.comando, "url": o.url} for o in lista], ensure_ascii=False, indent=2))
        return 0
    print("Modelos que se bajan con Ollama (https://ollama.com):\n")
    for o in lista:
        marca = " · sin censura" if o.sin_censura else ""
        minimo = f" · pide Ollama {o.ollama_minimo} o más nuevo" if o.ollama_minimo else ""
        tam = f"{o.tamano_gb:.1f} GB" if o.tamano_gb else "tamaño sin dato"
        print(f"{o.nombre}: {tam}{marca}{minimo}")
        print(f"    {o.comando}")
    print(f"\n{len(lista)} modelos.")
    return 0


def cmd_gratis(args, modelos) -> int:
    cat = gratis.cargar(args.gratis)
    lista = gratis.ordenar(gratis.filtrar(
        cat.apis,
        tarea=args.tarea,
        proveedor=args.proveedor,
        buscar=args.buscar,
        vision=args.vision,
        herramientas=args.herramientas,
        contexto_min=int((args.contexto or 0) * 1000),
    ))
    if args.json:
        print(json.dumps([a.__dict__ for a in lista], ensure_ascii=False, indent=2))
        return 0
    if not lista:
        print("Ningún modelo gratis cumple esos filtros.")
        return 1
    mostrar = lista if args.todos else lista[: args.limite]
    for a in mostrar:
        prov = cat.proveedores[a.proveedor]
        detalles = [gratis.TAREAS[a.tarea]]
        if a.contexto:
            detalles.append(f"contexto {gratis.formato_numero(a.contexto)}")
        if a.vision:
            detalles.append("ve imágenes")
        if a.herramientas:
            detalles.append("usa herramientas")
        if a.dimensiones:
            detalles.append(f"{a.dimensiones} dimensiones")
        print(f"{a.nombre} · {prov.nombre}")
        print(f"    modelo: {a.modelo}")
        print(f"    {' · '.join(detalles)}")
        cupo = a.limites or a.cupo
        if cupo:
            print(f"    límites: {cupo}")
        if a.tokens_mes and a.tokens_mes != a.cupo:
            print(f"    por mes: {a.tokens_mes}")
    if len(mostrar) < len(lista):
        print(f"\nMostrando {len(mostrar)} de {len(lista)}. Usá --todos para verlos todos o filtrá con --proveedor, --buscar, --vision...")
    else:
        print(f"\n{len(lista)} modelos.")
    print("Dónde sacar cada clave: modelos-ia proveedores")
    print(f"Datos del catálogo público de freellmapi, versión {cat.version}. Los cupos los fija cada proveedor y cambian seguido.")
    return 0


def cmd_proveedores(args, modelos) -> int:
    cat = gratis.cargar(args.gratis)
    cuenta: dict[str, int] = {}
    for a in cat.apis:
        cuenta[a.proveedor] = cuenta.get(a.proveedor, 0) + 1
    provs = sorted(cat.proveedores.values(), key=lambda p: (-cuenta.get(p.id, 0), p.nombre.lower()))
    if args.json:
        print(json.dumps([p.__dict__ | {"modelos": cuenta.get(p.id, 0)} for p in provs], ensure_ascii=False, indent=2))
        return 0
    for p in provs:
        clave = "sin clave" if p.sin_clave else (p.url_clave or "ver su sitio")
        cond = f" · {p.condiciones}" if p.condiciones else ""
        print(f"{p.nombre} ({p.id}): {cuenta.get(p.id, 0)} modelos{cond}")
        print(f"    clave: {clave}")
    print(f"\n{len(provs)} proveedores. Para ver sus modelos: modelos-ia gratis --proveedor <id>")
    return 0


def cmd_medios(args, modelos) -> int:
    lista = medios.cargar(args.medios)
    if args.modelo:
        m = medios.buscar(lista, args.modelo)
        print(f"{m.numero}. {m.nombre} ({medios.TAREAS[m.tarea]})")
        if m.url:
            print(f"Ficha: {m.url}")
        print(f"Memoria de video: {m.vram_min:g} GB como mínimo, {m.vram_comoda:g} GB para ir cómodo.")
        print(f"Descarga total: {m.tamano_gb:.1f} GB en {len(m.archivos)} {'archivo' if len(m.archivos) == 1 else 'archivos'}.")
        if m.complementa:
            print(f"Se usa junto con: {m.complementa}")
        if m.nodos:
            print(f"Nodos de ComfyUI que necesita: {', '.join(m.nodos)}")
        print("\nComandos (desde la carpeta donde está ComfyUI):")
        for a in m.archivos:
            print(f"  # {a.nombre}, {a.tamano_gb:.2f} GB, va en models/{a.carpeta}")
            print(f"  {a.comando()}")
        return 0
    elegidos = [
        m for m in lista
        if (not args.tarea or m.tarea == args.tarea)
        and (not args.sin_censura or m.sin_censura)
        and (args.vram is None or m.entra(args.vram) != "no")
    ]
    if args.json:
        print(json.dumps(
            [m.__dict__ | {"tamano_gb": m.tamano_gb, "archivos": [a.__dict__ for a in m.archivos]} for m in elegidos],
            ensure_ascii=False, indent=2,
        ))
        return 0
    for m in elegidos:
        marca = " · sin censura" if m.sin_censura else ""
        ajuste_vram = ""
        if args.vram is not None:
            ajuste_vram = " · entra cómodo" if m.entra(args.vram) == "comoda" else " · entra justo"
        print(f"{m.numero:>3}. {m.nombre} ({medios.TAREAS[m.tarea]}){marca}{ajuste_vram}")
        print(f"     {m.vram_min:g}-{m.vram_comoda:g} GB de VRAM · {m.tamano_gb:.1f} GB de descarga")
    print(f"\n{len(elegidos)} modelos. Para ver los comandos de descarga: modelos-ia medios <número>")
    return 0


def cmd_buscar(args, modelos) -> int:
    texto = args.texto.lower()
    encontrados = 0
    locales = [m for m in modelos if texto in m.nombre.lower() or texto in m.repo.lower()]
    if locales:
        print("Para correr en tu equipo (modelos-ia info <número>):")
        for m in locales:
            print(f"  {m.numero:>3}. {m.nombre} · {TIPOS[m.tipo]} · {m.url}")
        encontrados += len(locales)
    olla = [o for o in catalogo.cargar_ollama(args.catalogo) if texto in o.nombre.lower() or texto in o.etiqueta.lower()]
    if olla:
        print("\nCon Ollama:")
        for o in olla:
            print(f"  {o.nombre} · {o.comando}")
        encontrados += len(olla)
    cat = gratis.cargar(args.gratis)
    apis = gratis.ordenar(gratis.filtrar(cat.apis, buscar=args.texto))
    if apis:
        print("\nGratis por API (modelos-ia gratis --buscar ...):")
        for a in apis[:30]:
            print(f"  {a.nombre} · {cat.proveedores[a.proveedor].nombre} · {a.modelo}")
        if len(apis) > 30:
            print(f"  ... y {len(apis) - 30} más: modelos-ia gratis --buscar \"{args.texto}\" --todos")
        encontrados += len(apis)
    med = [m for m in medios.cargar(args.medios) if texto in m.nombre.lower()]
    if med:
        print("\nImagen, video y audio (modelos-ia medios <número>):")
        for m in med:
            print(f"  {m.numero:>3}. {m.nombre} ({medios.TAREAS[m.tarea]})")
        encontrados += len(med)
    if not encontrados:
        print(f"No encontré nada con '{args.texto}'.")
        return 1
    return 0


def cmd_resumen(args, modelos) -> int:
    r = readme.resumen(modelos, catalogo.cargar_ollama(args.catalogo), gratis.cargar(args.gratis), medios.cargar(args.medios))
    print(r)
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
            print(f"[{estado}] {r.modelo.numero:>3}. {r.modelo.nombre}")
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
    archivos = readme.archivos(
        ruta, modelos, catalogo.cargar_ollama(args.catalogo), gratis.cargar(args.gratis), medios.cargar(args.medios),
    )
    viejos = []
    for destino, nuevo in archivos.items():
        actual = destino.read_text(encoding="utf-8") if destino.exists() else ""
        if nuevo != actual:
            viejos.append(destino)
            if args.escribir:
                destino.parent.mkdir(parents=True, exist_ok=True)
                destino.write_text(nuevo, encoding="utf-8", newline="\n")
    if args.comprobar:
        if viejos:
            nombres = ", ".join(str(v) for v in viejos)
            print(f"{nombres} no coincide con el catálogo. Corré: modelos-ia readme --escribir", file=sys.stderr)
            return 1
        print(f"{ruta} y las páginas de docs/ están al día.")
        return 0
    print(f"Actualizados: {', '.join(str(v) for v in viejos) or 'nada, ya estaba al día'}.")
    return 0


def construir_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="modelos-ia",
        description="Catálogo de modelos de IA abiertos y qué variante corre en tu equipo.",
    )
    p.add_argument("--version", action="version", version=f"modelos-ia {__version__}")
    p.add_argument("--catalogo", type=Path, help="usar otro archivo de catálogo (TOML)")
    p.add_argument("--gratis", type=Path, help="usar otro catálogo de modelos gratis por API (TOML)")
    p.add_argument("--medios", type=Path, help="usar otro catálogo de imagen, video y audio (TOML)")
    sub = p.add_subparsers(dest="comando", required=True)

    s = sub.add_parser("lista", help="muestra los modelos del catálogo")
    s.add_argument("--tipo", choices=list(TIPOS))
    s.add_argument("--formato", choices=["gguf", "safetensors", "bf16"])
    s.add_argument("--origen", choices=list(ORIGENES), help="propio o importado de otro catálogo")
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
            s.add_argument("--origen", choices=list(ORIGENES), help="propio o importado de otro catálogo")
        s.add_argument("--ram", type=float, help="RAM en GB (si no, se detecta)")
        s.add_argument("--vram", type=float, help="VRAM en GB (si no, se detecta; 0 = sin GPU)")
        s.set_defaults(func=func)

    s = sub.add_parser("ollama", help="modelos que se bajan con Ollama")
    s.add_argument("--sin-censura", action="store_true", help="solo los que no tienen filtros")
    s.add_argument("--json", action="store_true", help="salida en JSON")
    s.set_defaults(func=cmd_ollama)

    s = sub.add_parser("gratis", help="modelos que se usan gratis por API, con sus límites")
    s.add_argument("--tarea", choices=list(gratis.TAREAS))
    s.add_argument("--proveedor", help="id del proveedor (ver: modelos-ia proveedores)")
    s.add_argument("--buscar", help="parte del nombre del modelo")
    s.add_argument("--vision", action="store_true", help="solo los que ven imágenes")
    s.add_argument("--herramientas", action="store_true", help="solo los que usan herramientas (tool calling)")
    s.add_argument("--contexto", type=float, help="contexto mínimo en miles de tokens, por ejemplo 128")
    s.add_argument("--limite", type=int, default=40, help="cuántos mostrar (por defecto 40)")
    s.add_argument("--todos", action="store_true", help="mostrarlos todos")
    s.add_argument("--json", action="store_true", help="salida en JSON")
    s.set_defaults(func=cmd_gratis)

    s = sub.add_parser("proveedores", help="proveedores con modelos gratis y dónde sacar la clave")
    s.add_argument("--json", action="store_true", help="salida en JSON")
    s.set_defaults(func=cmd_proveedores)

    s = sub.add_parser("medios", help="modelos de imagen, video, audio y 3D para ComfyUI")
    s.add_argument("modelo", nargs="?", help="número o parte del nombre, para ver cómo bajarlo")
    s.add_argument("--tarea", choices=list(medios.TAREAS))
    s.add_argument("--vram", type=float, help="solo los que entran en esta memoria de video (GB)")
    s.add_argument("--sin-censura", action="store_true", help="solo los que no tienen filtros")
    s.add_argument("--json", action="store_true", help="salida en JSON")
    s.set_defaults(func=cmd_medios)

    s = sub.add_parser("buscar", help="busca un modelo en todos los catálogos")
    s.add_argument("texto")
    s.set_defaults(func=cmd_buscar)

    s = sub.add_parser("resumen", help="cuántos modelos hay en cada catálogo")
    s.set_defaults(func=cmd_resumen)

    s = sub.add_parser("verificar", help="comprueba enlaces y licencias contra Hugging Face")
    s.add_argument("--json", action="store_true", help="salida en JSON")
    s.set_defaults(func=cmd_verificar)

    s = sub.add_parser("readme", help="genera las tablas del README y de docs/ desde los catálogos")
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
