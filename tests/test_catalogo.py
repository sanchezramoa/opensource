import pytest

from modelos_ia import catalogo


def test_catalogo_incluido_es_valido():
    modelos = catalogo.cargar()
    assert len(modelos) >= 18
    assert [m.numero for m in modelos] == list(range(1, len(modelos) + 1))


def test_derivados_declaran_su_base():
    for m in catalogo.cargar():
        if m.tipo != "oficial":
            assert m.base, f"{m.repo} no es oficial y no dice de qué modelo deriva"


def _entrada(**cambios):
    base = dict(repo="a/b", nombre="B", publica="a", tipo="oficial", formato="gguf",
                entrada="texto", licencia="mit")
    base.update(cambios)
    return base


@pytest.mark.parametrize("cambios, mensaje", [
    ({"tipo": "raro"}, "tipo"),
    ({"formato": "onnx"}, "formato"),
    ({"entrada": "audio"}, "entrada"),
    ({"repo": "sin-barra"}, "usuario/nombre"),
    ({"color": "rojo"}, "desconocidos"),
])
def test_validar_rechaza_errores(cambios, mensaje):
    with pytest.raises(catalogo.CatalogoInvalido, match=mensaje):
        catalogo.validar([_entrada(**cambios)])


def test_validar_rechaza_repetidos_sin_importar_mayusculas():
    with pytest.raises(catalogo.CatalogoInvalido, match="repetido"):
        catalogo.validar([_entrada(), _entrada(repo="A/B")])


def test_buscar_por_numero_repo_y_nombre():
    modelos = catalogo.validar([_entrada(), _entrada(repo="c/d", nombre="Gemma chico")])
    assert catalogo.buscar(modelos, "2").repo == "c/d"
    assert catalogo.buscar(modelos, "A/B").repo == "a/b"
    assert catalogo.buscar(modelos, "gemma").repo == "c/d"
    with pytest.raises(KeyError):
        catalogo.buscar(modelos, "9")


def test_licencia_legible():
    m = catalogo.validar([_entrada(licencia="other")])[0]
    assert m.licencia_legible == "Propia (ver ficha)"
