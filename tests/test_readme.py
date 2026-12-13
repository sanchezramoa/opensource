from pathlib import Path

import pytest

from modelos_ia import catalogo, gratis, medios, readme
from modelos_ia.cli import main

RAIZ = Path(__file__).resolve().parents[1]


def test_readme_y_docs_del_repo_estan_al_dia():
    archivos = readme.archivos(
        RAIZ / "README.md", catalogo.cargar(), catalogo.cargar_ollama(), gratis.cargar(), medios.cargar(),
    )
    for ruta, esperado in archivos.items():
        assert ruta.read_text(encoding="utf-8") == esperado, f"{ruta.name} no está al día: modelos-ia readme --escribir"


def test_reemplazar_exige_marcadores():
    with pytest.raises(ValueError):
        readme.reemplazar("sin marcadores", [])


def test_cli_comprobar_detecta_readme_viejo(tmp_path, capsys):
    archivo = tmp_path / "README.md"
    archivo.write_text(f"hola\n{readme.INICIO}\nvieja\n{readme.FIN}\nchau\n", encoding="utf-8")
    assert main(["readme", "--comprobar", "--archivo", str(archivo)]) == 1
    assert main(["readme", "--escribir", "--archivo", str(archivo)]) == 0
    assert main(["readme", "--comprobar", "--archivo", str(archivo)]) == 0
    assert archivo.read_text(encoding="utf-8").startswith("hola\n")


def test_cli_lista_json(capsys):
    assert main(["lista", "--json", "--tipo", "cuantizacion"]) == 0
    assert '"repo": "mradermacher/' in capsys.readouterr().out
