# Cambios

## 0.2.0 (sin publicar)

- 92 modelos nuevos para correr en tu compu, tomados del catálogo de locally-uncensored y revisados contra Hugging Face. El catálogo pasa de 18 a 110.
- 24 modelos que se bajan con Ollama y el comando `ollama`.
- 582 modelos gratis por API de 56 proveedores, del catálogo público de freellmapi, con los comandos `gratis` y `proveedores`, y el script `scripts/importar_gratis.py` para actualizarlos.
- 47 paquetes de imagen, video, audio y 3D para ComfyUI con el comando `medios`, que arma los comandos de descarga a la carpeta correcta.
- Comandos `buscar` (en todos los catálogos) y `resumen`.
- Tipo nuevo de modelo: "derivado de la comunidad". Campo `origen` en el catálogo y filtro `--origen` en `lista` y `recomendar`.
- `readme --escribir` también genera docs/gratis.md, docs/medios.md y docs/ollama.md.
- Las listas de archivos de Hugging Face se guardan un día en disco, así `recomendar` no repite cientos de consultas. `MODELOS_IA_SIN_CACHE=1` la apaga.

## 0.1.0 (sin publicar)

- Catálogo inicial con 18 modelos.
- Comandos `lista`, `info`, `recomendar`, `verificar` y `readme`.
- Verificación semanal automática contra Hugging Face.
