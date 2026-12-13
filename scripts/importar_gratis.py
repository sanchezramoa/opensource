"""Actualiza src/modelos_ia/gratis.toml con el catálogo público de freellmapi.

freellmapi (https://github.com/tashfeenahmed/freellmapi, licencia MIT) publica
cada mes un catálogo con los modelos que se pueden usar gratis por API: qué
proveedor, qué límites tiene cada uno y cuánto contexto aceptan. Este script lo
baja, le suma el enlace para sacar la clave de cada proveedor y lo escribe en
el formato de modelos-ia.

Uso:
    python scripts/importar_gratis.py            # baja el catálogo y escribe
    python scripts/importar_gratis.py --desde catalogo.json --plataformas shared.tsx

No tiene dependencias. Después de correrlo:
    modelos-ia readme --escribir && python -m pytest
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

CATALOGO = "https://api.freellmapi.co/v1/latest"
PLATAFORMAS = (
    "https://raw.githubusercontent.com/tashfeenahmed/freellmapi/main/"
    "client/src/components/keys/shared.tsx"
)
DESTINO = Path(__file__).resolve().parents[1] / "src/modelos_ia/gratis.toml"

# Las listas del catálogo, con la tarea que les toca en modelos-ia.
LISTAS = {
    "models": "chat",
    "embeddings": "embeddings",
    "transcriptionModels": "transcripcion",
    "videoModels": "video",
    "decisionModels": "decision",
    "specialistTextModels": "especialista",
}
# Los modelos especialistas dicen para qué sirven en "task".
TAREAS_ESPECIALES = {"translation": "traduccion"}

# Condiciones de cada proveedor, como las escribe freellmapi, en castellano.
# Una condición que no esté acá se deja en inglés; sumala cuando aparezca.
TRADUCCIONES = {
    "$5 shared monthly credits": "5 US$ de crédito mensual compartido",
    "50 shared monthly credits": "50 créditos mensuales compartidos",
    "Z.ai": "",
    "community free models": "modelos gratis de la comunidad",
    "daily free chat + video quota": "cupo diario gratis de chat y video",
    "daily free requests; 1 per minute": "pedidos diarios gratis; 1 por minuto",
    "daily free tokens; Discord verification": "tokens diarios gratis; verificación por Discord",
    "daily free-model quota": "cupo diario de modelos gratis",
    "daily free-model quotas": "cupos diarios de modelos gratis",
    "fair-use free models": "modelos gratis con uso razonable",
    "free chat aliases": "alias de chat gratis",
    "free key": "clave gratis",
    "free key, needs Aliyun cn binding": "clave gratis; pide vincular una cuenta de Aliyun China",
    "free research API": "API gratis para investigación",
    "free shared models": "modelos gratis compartidos",
    "free: glm-4.7-flash": "gratis: glm-4.7-flash",
    "keyless decisions": "decisiones sin clave",
    "monthly ELLM allowance": "cupo mensual de ELLM",
    "monthly allowance; Telegram verification": "cupo mensual; verificación por Telegram",
    "monthly free TTS characters": "caracteres de voz gratis por mes",
    "monthly free-model requests": "pedidos mensuales a modelos gratis",
    "no key needed": "no hace falta clave",
    "no key needed, slow": "no hace falta clave; lento",
    "personal use only; watermarked TTS": "solo uso personal; la voz lleva marca de agua",
    "research; requests logged": "investigación; guardan registro de los pedidos",
    "rolling 24h free tokens and requests": "tokens y pedidos gratis en una ventana de 24 h",
    "shared daily free chat and images": "chat e imágenes gratis por día, compartidos",
    "shared daily free chat": "chat gratis por día, compartido",
    "shared daily free requests": "pedidos gratis por día, compartidos",
    "shared daily free usage": "uso gratis por día, compartido",
    "shared hourly and daily free quota": "cupo gratis por hora y por día, compartido",
    "shared monthly TTS / transcription credits": "créditos mensuales compartidos de voz y transcripción",
    "shared monthly and daily allowance": "cupo mensual y diario compartido",
    "shared monthly credits": "créditos mensuales compartidos",
    "shared weekly credits": "créditos semanales compartidos",
    "speech, transcription and embeddings": "voz, transcripción y embeddings",
    "zero-priced models": "modelos con precio cero",
}


def _bajar(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "modelos-ia (importar_gratis.py)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def _s(v) -> str:
    return json.dumps(v, ensure_ascii=False)


def leer_plataformas(tsx: str) -> dict[str, dict]:
    """Saca de shared.tsx el enlace para pedir la clave de cada proveedor."""
    salida = {}
    patron = re.compile(r"\{\s*value:\s*'([^']+)',\s*label:\s*'((?:[^'\\]|\\.)*)',\s*url:\s*'([^']+)'([^}]*)\}")
    for valor, etiqueta, url, resto in patron.findall(tsx):
        etiqueta = etiqueta.replace("\\'", "'")
        m = re.match(r"^(.*?)\s*\((.*)\)\s*$", etiqueta)
        salida[valor] = {
            "url": url,
            "condiciones": m.group(2) if m else "",
            "sin_clave": "keyless: true" in resto,
        }
    return salida


def _num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def generar(cat: dict, plataformas: dict[str, dict]) -> str:
    usados = {m["platform"] for lista in LISTAS for m in cat.get(lista, [])}
    lineas = [
        "# Modelos que se pueden usar gratis por API, sin tarjeta o con cupo gratuito.",
        "# Lo genera scripts/importar_gratis.py a partir del catálogo público mensual de",
        "# freellmapi (https://github.com/tashfeenahmed/freellmapi, licencia MIT,",
        "# Copyright (c) 2026 Tashfeen Ahmed). No editar a mano: corré el script.",
        "#",
        "# Los límites (rpm, rpd, tpm, tpd) son pedidos por minuto, pedidos por día,",
        "# tokens por minuto y tokens por día. Los proveedores los cambian seguido:",
        "# antes de depender de uno, mirá su página.",
        f'version = {_s(cat["version"])}',
        "",
    ]
    for p in sorted(cat["platforms"], key=lambda p: p["name"].lower()):
        if p["id"] not in usados:
            continue
        info = plataformas.get(p["id"], {})
        lineas += ["[[proveedor]]", f'id = {_s(p["id"])}', f'nombre = {_s(p["name"])}']
        if info.get("url"):
            lineas.append(f'url_clave = {_s(info["url"])}')
        condiciones = TRADUCCIONES.get(info.get("condiciones", ""), info.get("condiciones", ""))
        if condiciones:
            lineas.append(f"condiciones = {_s(condiciones)}")
        if info.get("sin_clave"):
            lineas.append("sin_clave = true")
        lineas.append("")
    for lista, tarea in LISTAS.items():
        for m in cat.get(lista, []):
            if m.get("enabled") is False:
                continue
            lim = m.get("limits") or {}
            campos = {
                "proveedor": m["platform"],
                "modelo": m["modelId"],
                "nombre": m.get("displayName") or m["modelId"],
                "tarea": TAREAS_ESPECIALES.get(m.get("task") or "", tarea),
                "contexto": _num(m.get("contextWindow")),
                "rpm": _num(lim.get("rpm")),
                "rpd": _num(lim.get("rpd")),
                "tpm": _num(lim.get("tpm")),
                "tpd": _num(lim.get("tpd")),
                "tokens_mes": m.get("monthlyTokenBudget") or None,
                "cupo": m.get("quotaLabel") or None,
                "vision": m.get("supportsVision"),
                "herramientas": m.get("supportsTools"),
                "ranking": _num(m.get("intelligenceRank")),
                "velocidad": _num(m.get("speedRank")),
                "tamano": m.get("sizeLabel") or None,
                "dimensiones": _num(m.get("dimensions")),
            }
            lineas.append("[[api]]")
            for k, v in campos.items():
                if v is None:
                    continue
                if isinstance(v, bool):
                    lineas.append(f"{k} = {'true' if v else 'false'}")
                elif isinstance(v, (int, float)):
                    lineas.append(f"{k} = {v}")
                else:
                    lineas.append(f"{k} = {_s(v)}")
            lineas.append("")
    return "\n".join(lineas)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--desde", type=Path, help="usar un catálogo JSON ya bajado")
    p.add_argument("--plataformas", type=Path, help="usar un shared.tsx ya bajado")
    p.add_argument("--salida", type=Path, default=DESTINO)
    a = p.parse_args(argv)
    cat = json.loads(a.desde.read_text(encoding="utf-8") if a.desde else _bajar(CATALOGO))
    tsx = a.plataformas.read_text(encoding="utf-8") if a.plataformas else _bajar(PLATAFORMAS).decode("utf-8")
    texto = generar(cat, leer_plataformas(tsx))
    a.salida.write_text(texto, encoding="utf-8", newline="\n")
    total = sum(1 for l in texto.splitlines() if l == "[[api]]")
    provs = sum(1 for l in texto.splitlines() if l == "[[proveedor]]")
    print(f"{a.salida}: {total} modelos de {provs} proveedores (catálogo {cat['version']}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
