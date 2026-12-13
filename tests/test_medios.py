import pytest

from modelos_ia import catalogo, medios
from modelos_ia.catalogo import CatalogoInvalido
from modelos_ia.cli import main


def test_catalogo_incluido_es_valido():
    lista = medios.cargar()
    assert len(lista) >= 40
    assert [m.numero for m in lista] == list(range(1, len(lista) + 1))
    for m in lista:
        assert m.archivos, m.nombre
        assert m.vram_comoda >= m.vram_min, m.nombre
        for a in m.archivos:
            assert a.url.startswith("https://"), a.url
            assert a.tamano_gb > 0, a.nombre
            assert not a.sha256 or len(a.sha256) == 64, a.nombre


def test_comando_usa_hf_si_el_nombre_coincide():
    a = medios.ArchivoMedio(
        url="https://huggingface.co/org/repo/resolve/main/modelo.safetensors",
        nombre="modelo.safetensors", carpeta="checkpoints", tamano_gb=1.0,
    )
    assert a.comando() == 'hf download org/repo "modelo.safetensors" --local-dir "ComfyUI/models/checkpoints"'


def test_comando_usa_curl_si_hay_subcarpetas_o_otro_nombre():
    a = medios.ArchivoMedio(
        url="https://huggingface.co/org/repo/resolve/abc123/split/x.safetensors",
        nombre="x.safetensors", carpeta="vae", tamano_gb=0.3,
    )
    assert a.comando().startswith('curl -L --create-dirs -o "ComfyUI/models/vae/x.safetensors"')


def test_entra():
    m = medios.Medio(numero=1, nombre="M", tarea="imagen", vram_min=6, vram_comoda=8)
    assert m.entra(4) == "no"
    assert m.entra(6) == "justa"
    assert m.entra(12) == "comoda"


def test_cargar_rechaza_paquete_sin_archivos(tmp_path):
    archivo = tmp_path / "m.toml"
    archivo.write_text('[[medio]]\nnombre = "X"\ntarea = "imagen"\nvram_min = 1.0\nvram_comoda = 2.0\n', encoding="utf-8")
    with pytest.raises(CatalogoInvalido, match="no tiene archivos"):
        medios.cargar(archivo)


def test_cli_medios(capsys):
    assert main(["medios", "--vram", "8", "--tarea", "imagen"]) == 0
    salida = capsys.readouterr().out
    assert "entra" in salida
    assert main(["medios", "1"]) == 0
    salida = capsys.readouterr().out
    assert "ComfyUI/models/" in salida and "Memoria de video" in salida
    assert main(["medios", "9999"]) == 2


def test_ollama_incluido_es_valido_y_se_lista(capsys):
    lista = catalogo.cargar_ollama()
    assert len(lista) >= 20
    assert all(o.comando.startswith("ollama pull ") for o in lista)
    assert main(["ollama", "--sin-censura"]) == 0
    assert "ollama pull" in capsys.readouterr().out


def test_buscar_en_todos_los_catalogos(capsys):
    assert main(["buscar", "gemma"]) == 0
    salida = capsys.readouterr().out
    assert "Para correr en tu equipo" in salida and "Gratis por API" in salida
    assert main(["buscar", "zzz-nada-zzz"]) == 1


def test_resumen(capsys):
    assert main(["resumen"]) == 0
    assert "**Total**" in capsys.readouterr().out
