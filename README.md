# modelos-ia

Un catálogo de modelos de IA abiertos y una herramienta de línea de comandos que te dice cuáles podés correr en tu compu, qué versión bajar y con qué comando.

Abiertos quiere decir que podés descargarlos y usarlos en tu compu, aunque no siempre se publica cómo se entrenaron. La herramienta sí es código abierto: todo su código está acá, con licencia MIT.

Mira tu RAM y tu placa de video, consulta en Hugging Face el tamaño real de cada archivo y te propone la variante más grande que entra. Además revisa cada semana que los 18 modelos sigan disponibles y que no les haya cambiado la licencia.

## Instalación

Necesitás Python 3.11 o más nuevo.

```
pipx install git+https://github.com/sanchezramoa/opensource
```

También funciona con `pip install` en lugar de `pipx install`. La herramienta no tiene dependencias.

## Uso

```
modelos-ia recomendar          # qué modelos corren en tu equipo
modelos-ia info 9              # variantes de un modelo y comandos para bajarlo
modelos-ia lista               # el catálogo completo
modelos-ia verificar           # revisa enlaces y licencias en Hugging Face
```

Si la detección falla, o querés ver qué pasaría con otra compu, indicá la memoria a mano con `--ram` y `--vram` (en GB). Por ejemplo, `modelos-ia recomendar --ram 64 --vram 24` da:

```
Modelos que podés correr, del más rápido al más lento:

16. Qwen 3.5 9B: pesos originales, 19.3 GB, entra en la placa de video
18. Google Gemma 4 E4B: pesos originales, 16.0 GB, entra en la placa de video
17. Qwen 3.5 4B: pesos originales, 9.3 GB, entra en la placa de video
 8. NVIDIA Nemotron 3.5 Bolt 74B: NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB, 22.0 GB, entra repartida entre placa de video y RAM (más lento)
```

`modelos-ia info` muestra todas las variantes con lo que pesan y lo que piden, y arma los comandos para descargar con [`hf`](https://huggingface.co/docs/huggingface_hub/guides/cli) y abrir el modelo con [llama.cpp](https://github.com/ggml-org/llama.cpp) o [vLLM](https://github.com/vllm-project/vllm). Si el modelo viene partido en `.part1of3`, `.part2of3`..., también te da el comando para unir las partes en Linux, macOS y Windows.

La memoria que muestra es una estimación: el tamaño de los pesos más un 10 %, más 1,5 GB para el contexto y el programa. Con contextos largos hace falta más. La VRAM se detecta en placas NVIDIA (con `nvidia-smi`) y en Mac con Apple Silicon. Con otras placas, indicala con `--vram`.

## Modelos

<!-- tabla:inicio (la genera `modelos-ia readme --escribir`; no editar a mano) -->
| # | Modelo | Publica | Tipo | Formato | Entrada | Licencia |
|---|--------|---------|------|---------|---------|----------|
| 1 | [Kimi K3 Uncensored](https://huggingface.co/Ryanchen911/Kimi-K3-Uncensored-GGUF) | Ryanchen911 | Derivado sin censura | GGUF | Texto | Propia (ver ficha) |
| 2 | [Qwen4 35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) | Qwen | Oficial | Pesos originales | Texto e imagen | Apache 2.0 |
| 3 | [Qwen 3.8 Flash-Next](https://huggingface.co/Qwen/Qwen3.8-Flash-Next) | Qwen | Oficial | Pesos originales | Texto e imagen | Propia (ver ficha) |
| 4 | [NVIDIA Nemotron 3.5 Super VL 120B](https://huggingface.co/spiritfather/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-heretic-ara-GGUF) | spiritfather | Derivado sin censura | GGUF | Texto e imagen | Propia (ver ficha) |
| 5 | [MiniMax M2.7 Ultra Uncensored](https://huggingface.co/llmfan46/MiniMax-M2.7-ultra-uncensored-heretic-GGUF) | llmfan46 | Derivado sin censura | GGUF | Texto | Propia (ver ficha) |
| 6 | [Qwen 3.8 27B](https://huggingface.co/Qwen/Qwen3.8-27B) | Qwen | Oficial | Pesos originales | Texto e imagen | Apache 2.0 |
| 7 | [Qwen 3.6 40B Claude 4.6 Opus Deckard](https://huggingface.co/DavidAU/Qwen3.6-40B-Claude-4.6-Opus-Deckard-Heretic-Uncensored-Thinking) | DavidAU | Derivado sin censura | Pesos originales | Texto e imagen | Apache 2.0 |
| 8 | [NVIDIA Nemotron 3.5 Bolt 74B](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB-GGUF) | NVIDIA | Oficial | GGUF | Texto e imagen | Propia (ver ficha) |
| 9 | [Qwen3 235B-A22B Thinking](https://huggingface.co/mradermacher/Qwen3-235B-A22B-Thinking-2507-GGUF) | mradermacher | Cuantización de la comunidad | GGUF en partes | Texto | Apache 2.0 |
| 10 | [Mistral Small 4 119B](https://huggingface.co/mistralai/Mistral-Small-4-119B-2603) | Mistral AI | Oficial | Pesos originales | Ver ficha | Apache 2.0 |
| 11 | [Google Gemma 4 31B](https://huggingface.co/google/gemma-4-31B-it) | Google | Oficial | Pesos originales | Texto e imagen | Apache 2.0 |
| 12 | [NVIDIA Nemotron 3.5 Lightning 30B](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16) | NVIDIA | Oficial | BF16 | Texto | Propia (ver ficha) |
| 13 | [NVIDIA Nemotron 3 Nano Omni 30B](https://huggingface.co/nvidia/Nemotron-3-Nano-Omni-30B-A3B-Reasoning-BF16) | NVIDIA | Oficial | BF16 | Multimodal | Propia (ver ficha) |
| 14 | [Google Gemma 4 12B](https://huggingface.co/google/gemma-4-12B-it) | Google | Oficial | Pesos originales | Multimodal | Apache 2.0 |
| 15 | [Olmo 3.1 32B Think](https://huggingface.co/allenai/Olmo-3.1-32B-Think) | Ai2 | Oficial | Pesos originales | Texto | Apache 2.0 |
| 16 | [Qwen 3.5 9B](https://huggingface.co/Qwen/Qwen3.5-9B) | Qwen | Oficial | Pesos originales | Texto e imagen | Apache 2.0 |
| 17 | [Qwen 3.5 4B](https://huggingface.co/Qwen/Qwen3.5-4B) | Qwen | Oficial | Pesos originales | Texto e imagen | Apache 2.0 |
| 18 | [Google Gemma 4 E4B](https://huggingface.co/google/gemma-4-E4B-it) | Google | Oficial | Pesos originales | Multimodal | Apache 2.0 |

Notas:

- **7. Qwen 3.6 40B Claude 4.6 Opus Deckard**: Tiene "Claude 4.6 Opus" en el nombre, pero no es un modelo de Anthropic: es un derivado de la comunidad hecho sobre Qwen3.6-27B.
- **9. Qwen3 235B-A22B Thinking**: Los archivos vienen partidos (.part1of3, .part2of3...): hay que unir las partes antes de usarlos. `modelos-ia info 9` te da los comandos.
<!-- tabla:fin -->

"Entrada" y "Licencia" son lo que declara cada ficha en Hugging Face. Antes de usar un modelo en un proyecto comercial, leé la licencia completa.

### Qué significa cada columna

- **Oficial**: lo publica la empresa o el laboratorio que entrenó el modelo.
- **Derivado sin censura**: una versión que la comunidad hizo a partir de un modelo oficial, con los rechazos de seguridad quitados (por eso los nombres llevan "uncensored" o "heretic"). Puede responder cosas que el original rechazaría.
- **Cuantización de la comunidad**: el modelo oficial comprimido por otra persona para que ocupe menos memoria.
- **GGUF**: formato para llama.cpp, [LM Studio](https://lmstudio.ai) u [Ollama](https://ollama.com).
- **GGUF en partes**: el archivo viene dividido y hay que unir las partes antes de usarlo.
- **Pesos originales / BF16**: los pesos como los publicó el autor, para [Transformers](https://github.com/huggingface/transformers) o vLLM. Piden más memoria que un GGUF.

Los modelos sin censura no tienen los filtros del original. Quien los use es responsable de lo que hace con ellos y de respetar la ley y la licencia de cada uno. Este repositorio no aloja ningún modelo: solo enlaza a Hugging Face.

## Cómo sumar un modelo

Los modelos están en [`src/modelos_ia/catalogo.toml`](src/modelos_ia/catalogo.toml). Mirá [CONTRIBUTING.md](CONTRIBUTING.md) para sumar uno o corregir un dato. Si preferís no tocar código, abrí un issue con el enlace.

## Licencia

[MIT](LICENSE). Cada modelo tiene su propia licencia, que es la que vale para usarlo.
