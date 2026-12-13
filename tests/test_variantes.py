from modelos_ia.hf import Archivo
from modelos_ia.variantes import agrupar, tiene_proyector_vision

GB = 10**9


def nombres(vs):
    return [v.nombre for v in vs]


def test_gguf_en_carpetas_con_shards_y_auxiliares():
    archivos = [
        Archivo("BF16/M.BF16-00001-of-00002.gguf", 40 * GB),
        Archivo("BF16/M.BF16-00002-of-00002.gguf", 20 * GB),
        Archivo("Q4_K_M/M.Q4_K_M-00001-of-00001.gguf", 18 * GB),
        Archivo("mmproj-M-BF16.gguf", 1 * GB),
        Archivo("mtp-M-Q4_0.gguf", 2 * GB),
        Archivo("README.md", 100),
    ]
    vs = agrupar(archivos)
    assert nombres(vs) == ["Q4_K_M", "BF16"]
    assert vs[1].tamano == 60 * GB and vs[1].completa
    assert tiene_proyector_vision(archivos)


def test_partes_que_hay_que_unir():
    vs = agrupar([
        Archivo("Q.Q2_K.gguf.part1of2", 40 * GB),
        Archivo("Q.Q2_K.gguf.part2of2", 30 * GB),
        Archivo("Q.Q8_0.gguf.part1of3", 90 * GB),
    ])
    q2, q8 = vs
    assert q2.nombre == "Q2_K" and q2.hay_que_unir and q2.completa
    assert q2.archivo_unido == "Q.Q2_K.gguf"
    assert not q8.completa


def test_gguf_sin_etiqueta_de_cuantizacion_usa_el_nombre():
    vs = agrupar([Archivo("Modelo-74B-24GB.gguf", 22 * GB)])
    assert nombres(vs) == ["Modelo-74B-24GB"]


def test_nombres_repetidos_se_desambiguan():
    vs = agrupar([Archivo("a-IQ1_S.gguf", 1 * GB), Archivo("b-IQ1_S.gguf", 2 * GB)])
    assert nombres(vs) == ["a-IQ1_S", "b-IQ1_S"]


def test_safetensors_duplicados_quedan_en_una_variante():
    vs = agrupar([
        Archivo("consolidated-00001-of-00002.safetensors", 10 * GB),
        Archivo("consolidated-00002-of-00002.safetensors", 10 * GB),
        Archivo("model-00001-of-00002.safetensors", 10 * GB),
        Archivo("model-00002-of-00002.safetensors", 10 * GB),
    ])
    assert len(vs) == 1 and vs[0].tamano == 20 * GB and vs[0].formato == "safetensors"


def test_safetensors_con_punto_en_el_prefijo():
    vs = agrupar([
        Archivo("model.safetensors-00001-of-00002.safetensors", 5 * GB),
        Archivo("model.safetensors-00002-of-00002.safetensors", 4 * GB),
    ])
    assert len(vs) == 1 and vs[0].completa and vs[0].tamano == 9 * GB
