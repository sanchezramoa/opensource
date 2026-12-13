from modelos_ia import hf


def test_archivos_usa_la_cache(tmp_path, monkeypatch):
    monkeypatch.setenv("MODELOS_IA_CACHE", str(tmp_path))
    monkeypatch.delenv("MODELOS_IA_SIN_CACHE", raising=False)
    pedidos = []

    def falso_pedir(url):
        pedidos.append(url)
        return [{"type": "file", "path": "a.gguf", "size": 5}, {"type": "directory", "path": "x"}]

    monkeypatch.setattr(hf, "_pedir", falso_pedir)
    assert hf.archivos("org/Repo") == [hf.Archivo("a.gguf", 5)]
    assert hf.archivos("org/repo") == [hf.Archivo("a.gguf", 5)]
    assert len(pedidos) == 1

    monkeypatch.setenv("MODELOS_IA_SIN_CACHE", "1")
    hf.archivos("org/repo")
    assert len(pedidos) == 2
