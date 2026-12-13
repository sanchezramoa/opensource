from pathlib import Path

import pytest

from modelos_ia import catalogo, readme
from modelos_ia.cli import main

RAIZ = Path(__file__).resolve().parents[1]


def test_readme_del_repo_esta_al_dia():
    texto = (RAIZ / "README.md").read_text(encoding="utf-8")
    assert readme.reemplazar(texto, catalogo.cargar()) == texto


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
