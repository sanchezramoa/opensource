import importlib.util
from pathlib import Path

import pytest

from modelos_ia import gratis
from modelos_ia.catalogo import CatalogoInvalido
from modelos_ia.cli import main

RAIZ = Path(__file__).resolve().parents[1]


def _importador():
    spec = importlib.util.spec_from_file_location("importar_gratis", RAIZ / "scripts/importar_gratis.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_catalogo_incluido_es_valido():
    cat = gratis.cargar()
    assert len(cat.apis) >= 500
    assert len(cat.proveedores) >= 50
    assert {a.tarea for a in cat.apis} <= set(gratis.TAREAS)
    # Todos los proveedores declarados tienen al menos un modelo.
    usados = {a.proveedor for a in cat.apis}
    assert set(cat.proveedores) == usados


def test_formato_numero():
    assert gratis.formato_numero(1_048_576) == "1M"
    assert gratis.formato_numero(131_072) == "131K"
    assert gratis.formato_numero(1_500) == "1.5K"
    assert gratis.formato_numero(30) == "30"


def _api(**c):
    base = dict(proveedor="p", modelo="m", nombre="M", tarea="chat")
    base.update(c)
    return gratis.Api(**base)


def test_filtrar_y_ordenar():
    apis = [
        _api(modelo="chico", nombre="Chico", tamano="Small", contexto=8_000),
        _api(modelo="grande", nombre="Grande", tamano="Frontier", contexto=1_000_000, vision=True, herramientas=True),
        _api(modelo="emb", nombre="Emb", tarea="embeddings"),
    ]
    assert [a.modelo for a in gratis.ordenar(gratis.filtrar(apis, tarea="chat"))] == ["grande", "chico"]
    assert [a.modelo for a in gratis.filtrar(apis, vision=True, herramientas=True)] == ["grande"]
    assert [a.modelo for a in gratis.filtrar(apis, contexto_min=128_000)] == ["grande"]
    assert [a.modelo for a in gratis.filtrar(apis, buscar="EMB")] == ["emb"]


def test_limites_en_una_linea():
    assert _api(rpm=30, rpd=14_400, tpm=6_000).limites == "30 pedidos/min · 14K pedidos/día · 6K tokens/min"


def test_cargar_rechaza_proveedor_no_declarado(tmp_path):
    archivo = tmp_path / "g.toml"
    archivo.write_text('[[api]]\nproveedor = "x"\nmodelo = "m"\nnombre = "M"\ntarea = "chat"\n', encoding="utf-8")
    with pytest.raises(CatalogoInvalido, match="no está declarado"):
        gratis.cargar(archivo)


def test_importador_genera_un_catalogo_valido(tmp_path):
    imp = _importador()
    cat = {
        "version": "2026.01.01",
        "platforms": [{"id": "groq", "name": "Groq"}, {"id": "solo-busqueda", "name": "Buscador"}],
        "models": [{
            "platform": "groq", "modelId": "llama", "displayName": "Llama", "contextWindow": 131072,
            "limits": {"rpm": 30, "rpd": 1000, "tpm": None, "tpd": None}, "monthlyTokenBudget": "~3M",
            "supportsVision": False, "supportsTools": True, "intelligenceRank": 3, "speedRank": 1,
            "sizeLabel": "Medium", "enabled": True,
        }],
        "specialistTextModels": [{"platform": "groq", "modelId": "trad", "displayName": "Trad", "task": "translation"}],
    }
    tsx = "{ value: 'groq', label: 'Groq (free key)', url: 'https://console.groq.com/keys' },"
    salida = tmp_path / "gratis.toml"
    salida.write_text(imp.generar(cat, imp.leer_plataformas(tsx)), encoding="utf-8")
    c = gratis.cargar(salida)
    assert list(c.proveedores) == ["groq"]  # el que no tiene modelos no se lista
    assert c.proveedores["groq"].url_clave == "https://console.groq.com/keys"
    assert c.proveedores["groq"].condiciones == "clave gratis"
    assert [(a.modelo, a.tarea) for a in c.apis] == [("llama", "chat"), ("trad", "traduccion")]
    assert c.apis[0].herramientas is True and c.apis[0].vision is False


def test_cli_gratis_y_proveedores(capsys):
    assert main(["gratis", "--proveedor", "groq", "--limite", "2"]) == 0
    salida = capsys.readouterr().out
    assert "Groq" in salida and "modelos-ia proveedores" in salida
    assert main(["proveedores"]) == 0
    assert "clave:" in capsys.readouterr().out
    assert main(["gratis", "--buscar", "no-existe-este-modelo"]) == 1
