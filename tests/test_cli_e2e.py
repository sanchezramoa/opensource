"""Flujo completo de la CLI con Hugging Face simulado: recomendar y después info."""

from modelos_ia import cli, hf

GB = 10**9

ARBOLES = {
    "mradermacher/Qwen3-235B-A22B-Thinking-2507-GGUF": [
        hf.Archivo("Q.Q2_K.gguf.part1of2", 50 * GB),
        hf.Archivo("Q.Q2_K.gguf.part2of2", 36 * GB),
    ],
    "Qwen/Qwen3.5-4B": [hf.Archivo("model.safetensors-00001-of-00001.safetensors", 9 * GB)],
}


def falso_archivos(repo):
    return ARBOLES.get(repo, [hf.Archivo("enorme.gguf", 900 * GB)])


def test_recomendar_e_info(monkeypatch, capsys):
    monkeypatch.setattr(hf, "archivos", falso_archivos)

    assert cli.main(["recomendar", "--ram", "128", "--vram", "24"]) == 0
    salida = capsys.readouterr().out
    assert "17. Qwen 3.5 4B: pesos originales, 9.0 GB, entra en la placa de video" in salida
    assert "9. Qwen3 235B-A22B Thinking: Q2_K, 86.0 GB, entra repartida" in salida
    assert "No entran:" in salida and "1. Kimi K3 Uncensored" in salida

    assert cli.main(["info", "9", "--ram", "128", "--vram", "24"]) == 0
    salida = capsys.readouterr().out
    assert "Recomendada: Q2_K" in salida
    assert 'cat "modelos/Qwen3-235B-A22B-Thinking-2507-GGUF/Q.Q2_K.gguf.part1of2"' in salida
    assert 'llama-server -m "modelos/Qwen3-235B-A22B-Thinking-2507-GGUF/Q.Q2_K.gguf"' in salida


def test_error_claro_si_el_modelo_no_existe(capsys):
    assert cli.main(["info", "9999", "--ram", "8", "--vram", "0"]) == 2
    assert "No hay un modelo con el número 9999" in capsys.readouterr().err
