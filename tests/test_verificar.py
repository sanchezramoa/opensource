from modelos_ia import hf, verificar
from modelos_ia.catalogo import validar

MODELO = validar([dict(repo="u/m", nombre="M", publica="u", tipo="oficial", formato="gguf",
                       entrada="texto", licencia="apache-2.0")])[0]


def ficha(**cambios):
    datos = dict(repo="u/m", privado=False, restringido=False, deshabilitado=False,
                 licencia="apache-2.0", pipeline="text-generation")
    datos.update(cambios)
    return lambda repo: hf.Ficha(**datos)


def test_todo_bien():
    r = verificar.revisar(MODELO, ficha())
    assert r.ok and not r.avisos


def test_licencia_cambiada_es_un_problema():
    r = verificar.revisar(MODELO, ficha(licencia="other"))
    assert not r.ok and "licencia" in r.problemas[0]


def test_repo_inexistente():
    def falla(repo):
        raise hf.ErrorHF("404", 404)
    r = verificar.revisar(MODELO, falla)
    assert r.problemas == ["el repositorio no existe o es privado"]


def test_avisos_no_rompen():
    r = verificar.revisar(MODELO, ficha(restringido=True, repo="otro/m", pipeline="any-to-any"))
    assert r.ok and len(r.avisos) == 3
