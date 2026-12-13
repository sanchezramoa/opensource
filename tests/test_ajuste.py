from modelos_ia import ajuste
from modelos_ia.catalogo import validar
from modelos_ia.equipo import Equipo
from modelos_ia.variantes import Variante

GB = 10**9
MODELO = validar([dict(repo="u/Repo-GGUF", nombre="R", publica="u", tipo="oficial",
                       formato="gguf", entrada="texto", licencia="mit")])[0]


def v(gb, formato="gguf", **kw):
    return Variante(nombre=f"V{gb}", formato=formato, archivos=[f"m-{gb}.gguf"], tamano=int(gb * GB), **kw)


def test_lugares():
    pc = Equipo(ram_gb=32, vram_gb=12, gpu="x")
    assert ajuste.donde_corre(v(8), pc) == ajuste.Lugar.GPU
    assert ajuste.donde_corre(v(20), pc) == ajuste.Lugar.GPU_Y_RAM
    assert ajuste.donde_corre(v(60), pc) == ajuste.Lugar.NO_ENTRA
    assert ajuste.donde_corre(v(20, formato="safetensors"), pc) == ajuste.Lugar.NO_ENTRA


def test_sin_gpu_corre_en_cpu():
    assert ajuste.donde_corre(v(10), Equipo(32, 0, "x")) == ajuste.Lugar.CPU


def test_memoria_unificada_usa_solo_vram():
    mac = Equipo(ram_gb=64, vram_gb=48, gpu="x", memoria_unificada=True)
    assert ajuste.donde_corre(v(40), mac) == ajuste.Lugar.GPU
    assert ajuste.donde_corre(v(50), mac) == ajuste.Lugar.NO_ENTRA


def test_elegir_prefiere_gpu_y_despues_la_mas_grande():
    pc = Equipo(ram_gb=64, vram_gb=24, gpu="x")
    rec = ajuste.elegir(MODELO, [v(5), v(18), v(30), v(200)], pc)
    assert rec.lugar == ajuste.Lugar.GPU and rec.variante.nombre == "V18"


def test_elegir_ignora_variantes_incompletas_y_reporta_la_mas_chica():
    pc = Equipo(ram_gb=8, vram_gb=0, gpu="x")
    rec = ajuste.elegir(MODELO, [v(2, completa=False), v(50), v(80)], pc)
    assert rec.lugar == ajuste.Lugar.NO_ENTRA and rec.variante.nombre == "V50"


def test_comandos_para_partes_incluyen_union_en_linux_y_windows():
    var = Variante(nombre="Q2_K", formato="gguf", hay_que_unir=True,
                   archivos=["X.Q2_K.gguf.part1of2", "X.Q2_K.gguf.part2of2"], tamano=GB)
    lineas = ajuste.comandos(MODELO, var)
    assert lineas[0].startswith('hf download u/Repo-GGUF --include "X.Q2_K.gguf.part*"')
    assert any(l.startswith("cat ") for l in lineas)
    assert any(l.startswith('copy /b "modelos\\Repo-GGUF\\X.Q2_K.gguf.part1of2"+') for l in lineas)
    assert lineas[-1] == 'llama-server -m "modelos/Repo-GGUF/X.Q2_K.gguf"'
