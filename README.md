# Modelos de IA abiertos para usar en tu compu

Una lista de 18 modelos de lenguaje con pesos abiertos, publicados en Hugging Face, que podés descargar y correr en tu propio equipo o servidor.

Todos los enlaces se revisaron el 13 de diciembre de 2026: los 18 existen, son públicos y se descargan sin pedir acceso.

## Lista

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

"Entrada" y "Licencia" son lo que declara cada ficha en Hugging Face. Antes de usar un modelo en un proyecto comercial, leé la licencia completa en su ficha.

## Qué significa cada columna

- **Oficial**: lo publica la empresa o el laboratorio que entrenó el modelo.
- **Derivado sin censura**: una versión modificada por la comunidad a partir de un modelo oficial, con los rechazos de seguridad quitados (por eso los nombres llevan "uncensored" o "heretic"). Pueden responder cosas que el original rechazaría.
- **Cuantización de la comunidad**: el modelo oficial comprimido por otra persona para que ocupe menos memoria.
- **GGUF**: formato listo para programas como [llama.cpp](https://github.com/ggml-org/llama.cpp), [LM Studio](https://lmstudio.ai) u [Ollama](https://ollama.com).
- **GGUF en partes**: el archivo viene dividido (`.part1of3`, `.part2of3`...) y hay que unir las partes antes de usarlo.
- **Pesos originales / BF16**: los pesos como los publicó el autor, pensados para [Transformers](https://github.com/huggingface/transformers), vLLM o herramientas parecidas. Suelen pedir más memoria que un GGUF.

## Aclaraciones

- El modelo 7 tiene "Claude 4.6 Opus" en el nombre, pero no es un modelo de Anthropic. Es un derivado de la comunidad hecho sobre Qwen3.6-27B.
- Los modelos sin censura no tienen los filtros del original. Quien los use es responsable de lo que hace con ellos y de respetar la ley y la licencia de cada uno.
- Este repositorio no aloja ningún modelo: solo enlaza a Hugging Face.

## Cómo sumar un modelo

Abrí un issue o un pull request con el enlace de Hugging Face. Para que entre a la lista, el modelo tiene que tener pesos públicos y una ficha con su licencia. Mirá [CONTRIBUTING.md](CONTRIBUTING.md).

## Licencia

La lista está bajo [CC0 1.0](LICENSE): podés copiarla y reutilizarla sin pedir permiso. Cada modelo tiene su propia licencia, que es la que vale para usarlo.
