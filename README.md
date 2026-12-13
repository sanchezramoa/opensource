# modelos-ia

Un catálogo de modelos de IA y una herramienta de línea de comandos que te dice cuáles podés correr en tu compu, qué versión bajar y con qué comando. También lista los modelos que podés usar gratis por API, con sus límites y dónde sacar la clave, y los modelos de imagen, video y audio para ComfyUI.

<!-- resumen:inicio (lo genera `modelos-ia readme --escribir`; no editar a mano) -->
| Catálogo | Modelos | Comando |
|----------|--------:|---------|
| Para correr en tu compu (Hugging Face), 44 sin censura | 110 | `modelos-ia recomendar` |
| Para correr en tu compu con Ollama | 24 | `modelos-ia ollama` |
| Gratis por API, de 56 proveedores: 508 de chat, 44 de embeddings, 18 de transcripción de audio, 1 de video, 9 de decisiones (sí/no, clasificar), 2 de traducción | 582 | `modelos-ia gratis` |
| Imagen, video, audio y 3D para ComfyUI: 18 de imagen, 18 de video, 3 de audio, 2 de sincronizar labios, 2 de movimiento, 1 de escalado, 1 de 3D, 2 de complemento (LoRA) | 47 | `modelos-ia medios` |
| **Total** | **763** | `modelos-ia buscar <nombre>` |
<!-- resumen:fin -->

Abiertos quiere decir que podés descargarlos y usarlos en tu compu, aunque no siempre se publica cómo se entrenaron. La herramienta sí es código abierto: todo su código está acá, con licencia MIT.

Mira tu RAM y tu placa de video, consulta en Hugging Face el tamaño real de cada archivo y te propone la variante más grande que entra. Además revisa cada semana que los modelos de Hugging Face sigan disponibles y que no les haya cambiado la licencia.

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
modelos-ia ollama              # modelos que se bajan con Ollama
modelos-ia gratis              # modelos que se usan gratis por API
modelos-ia proveedores         # dónde sacar la clave gratis de cada proveedor
modelos-ia medios              # imagen, video, audio y 3D para ComfyUI
modelos-ia buscar qwen         # busca en todos los catálogos a la vez
modelos-ia resumen             # cuántos modelos hay en cada catálogo
modelos-ia verificar           # revisa enlaces y licencias en Hugging Face
```

Si la detección falla, o querés ver qué pasaría con otra compu, indicá la memoria a mano con `--ram` y `--vram` (en GB). Por ejemplo, `modelos-ia recomendar --ram 64 --vram 24` da, entre otras líneas:

```
Modelos que podés correr, del más rápido al más lento:

 28. Ornith 1.5 35B MoE Abliterated: Q4_K_S, 20.4 GB, entra en la placa de video
 26. Qwen 3.8 27B HauhauCS Aggressive: Q5_K_P, 20.2 GB, entra en la placa de video
 76. IBM Granite 4.2 30B: Q5_0, 20.2 GB, entra en la placa de video
 92. Qwen 3.6 27B: Q5_K_XL, 20.0 GB, entra en la placa de video
 21. Orion 26B MoE v1.1: Q5_K_M, 20.0 GB, entra en la placa de video
 ...
```

`modelos-ia info` muestra todas las variantes con lo que pesan y lo que piden, y arma los comandos para descargar con [`hf`](https://huggingface.co/docs/huggingface_hub/guides/cli) y abrir el modelo con [llama.cpp](https://github.com/ggml-org/llama.cpp) o [vLLM](https://github.com/vllm-project/vllm). Si el modelo viene partido en `.part1of3`, `.part2of3`..., también te da el comando para unir las partes en Linux, macOS y Windows.

La memoria que muestra es una estimación: el tamaño de los pesos más un 10 %, más 1,5 GB para el contexto y el programa. Con contextos largos hace falta más. La VRAM se detecta en placas NVIDIA (con `nvidia-smi`) y en Mac con Apple Silicon. Con otras placas, indicala con `--vram`.

## Modelos para correr en tu compu

Del 1 al 18 son los que elegimos a mano. Del 19 en adelante vienen del catálogo de [locally-uncensored](https://github.com/PurpleDoubleD/locally-uncensored): antes de sumarlos revisamos en Hugging Face que existan, que se puedan bajar sin pedir acceso, qué licencia declaran y de qué modelo derivan. `modelos-ia lista --origen propio` muestra solo los primeros.

Los modelos que se bajan con Ollama y no tienen repositorio en Hugging Face están en [docs/ollama.md](docs/ollama.md).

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
| 19 | [Qwen 4 35B-A3B Uncensored](https://huggingface.co/bartowski/OpenUncensored_Qwen4-35B-A3B-Uncensored-GGUF) | bartowski | Derivado sin censura | GGUF | Texto e imagen | Apache 2.0 |
| 20 | [Artemis 31B v1.2](https://huggingface.co/bartowski/TheDrummer_Artemis-31B-v1.2-GGUF) | bartowski | Derivado sin censura | GGUF | Multimodal | Propia (ver ficha) |
| 21 | [Orion 26B MoE v1.1](https://huggingface.co/bartowski/TheDrummer_Orion-26B-A4B-v1.1-GGUF) | bartowski | Derivado sin censura | GGUF | Multimodal | Propia (ver ficha) |
| 22 | [Qwen 3.8 27B Uncensored](https://huggingface.co/bartowski/orcarouter_Qwen3.8-27B-Uncensored-GGUF) | bartowski | Derivado sin censura | GGUF | Texto e imagen | Apache 2.0 |
| 23 | [Qwen 3.8 27B Abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3.8-27B-abliterated-GGUF) | huihui-ai | Derivado sin censura | GGUF | Texto e imagen | Apache 2.0 |
| 24 | [Qwen 3.8 27B Heretic](https://huggingface.co/0bserverx/Qwen3.8-27B-Heretic-Abliterated-Uncensored-GGUF) | 0bserverx | Derivado sin censura | GGUF | Texto | Apache 2.0 |
| 25 | [DeepSeek V4 Flash 0731 Abliterated](https://huggingface.co/huihui-ai/Huihui-DeepSeek-V4-Flash-0731-abliterated-GGUF) | huihui-ai | Derivado sin censura | GGUF | Texto | MIT |
| 26 | [Qwen 3.8 27B HauhauCS Aggressive](https://huggingface.co/HauhauCS/Qwen3.8-27B-Uncensored-HauhauCS-Aggressive-MTP-GGUF) | HauhauCS | Derivado sin censura | GGUF | Texto e imagen | Apache 2.0 |
| 27 | [Ornith 1.5 9B Uncensored](https://huggingface.co/mradermacher/Ornith-1.5-9B-uncensored-GGUF) | mradermacher | Derivado sin censura | GGUF | Texto e imagen | Apache 2.0 |
| 28 | [Ornith 1.5 35B MoE Abliterated](https://huggingface.co/mradermacher/Huihui-Ornith-1.5-35B-A3B-abliterated-GGUF) | mradermacher | Derivado sin censura | GGUF | Texto e imagen | MIT |
| 29 | [LFM 2.5 2.6B Heretic](https://huggingface.co/Abiray/LFM2.5-2.6B-Heretic-Abliterated-GGUF) | Abiray | Derivado sin censura | GGUF | Texto | Apache 2.0 |
| 30 | [Agents A1 Abliterated](https://huggingface.co/huihui-ai/Huihui-Agents-A1-abliterated-GGUF) | huihui-ai | Derivado sin censura | GGUF | Texto | Apache 2.0 |
| 31 | [Qwen 3.5 9B Defiant Fable Heretic](https://huggingface.co/DavidAU/Qwen3.5-9B-The-Defiant-Fable-Uncensored-Heretic-NEO-IMATRIX-MAX-MTP-GGUF) | DavidAU | Derivado sin censura | GGUF | Texto e imagen | Apache 2.0 |
| 32 | [Gemma 4 12B Heretic](https://huggingface.co/culturerevolt/gemma-4-12b-heretic-abliterated-GGUF) | culturerevolt | Derivado sin censura | GGUF | Texto | Apache 2.0 |
| 33 | [Qwythos 9B Mythos Abliterated](https://huggingface.co/huihui-ai/Huihui-Qwythos-9B-Claude-Mythos-5-1M-abliterated-GGUF) | huihui-ai | Derivado sin censura | GGUF | Texto | Apache 2.0 |
| 34 | [Gemma 4 12B Abliterated](https://huggingface.co/huihui-ai/Huihui-gemma-4-12B-it-qat-q4_0-unquantized-abliterated-GGUF) | huihui-ai | Derivado sin censura | GGUF | Multimodal | Apache 2.0 |
| 35 | [GLM 5.2 Abliterated](https://huggingface.co/huihui-ai/Huihui-GLM-5.2-abliterated-GGUF) | huihui-ai | Derivado sin censura | GGUF | Texto | MIT |
| 36 | [Gemma 4 12B QAT HauhauCS](https://huggingface.co/HauhauCS/Gemma4-12B-QAT-Uncensored-HauhauCS-Balanced) | HauhauCS | Derivado sin censura | GGUF | Texto e imagen | Gemma |
| 37 | [Gemma 4 E2B Abliterated](https://huggingface.co/huihui-ai/Huihui-gemma-4-E2B-it-qat-q4_0-unquantized-abliterated-GGUF) | huihui-ai | Derivado sin censura | GGUF | Multimodal | Apache 2.0 |
| 38 | [Gemma 4 31B QAT Abliterated](https://huggingface.co/huihui-ai/Huihui-gemma-4-31B-it-qat-q4_0-unquantized-abliterated-GGUF) | huihui-ai | Derivado sin censura | GGUF | Multimodal | Apache 2.0 |
| 39 | [Qwen 3.6 35B MoE Abliterated Heretic](https://huggingface.co/Youssofal/Qwen3.6-35B-A3B-Abliterated-Heretic-GGUF) | Youssofal | Derivado sin censura | GGUF | Texto | Apache 2.0 |
| 40 | [Qwen 3.6 40B Deckard Heretic](https://huggingface.co/DavidAU/Qwen3.6-40B-Claude-4.6-Opus-Deckard-Heretic-Uncensored-Thinking-NEO-CODE-Di-IMatrix-MAX-GGUF) | DavidAU | Derivado sin censura | GGUF | Texto e imagen | Apache 2.0 |
| 41 | [Qwen 3.6 27B Heretic Finetune](https://huggingface.co/DavidAU/Qwen3.6-27B-Heretic-Uncensored-FINETUNE-NEO-CODE-Di-IMatrix-MAX-GGUF) | DavidAU | Derivado sin censura | GGUF | Texto e imagen | Apache 2.0 |
| 42 | [Qwen 3.6 27B Abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3.6-27B-abliterated-MTP-GGUF) | huihui-ai | Derivado sin censura | GGUF | Texto e imagen | Apache 2.0 |
| 43 | [Qwen 3.6 35B MoE Opus Abliterated](https://huggingface.co/huihui-ai/Huihui-Qwen3.6-35B-A3B-Claude-4.7-Opus-abliterated-MTP-GGUF) | huihui-ai | Derivado sin censura | GGUF | Texto e imagen | Apache 2.0 |
| 44 | [Gemma 4 31B Unfiltered](https://huggingface.co/TrevorJS/gemma-4-31B-it-uncensored-GGUF) | TrevorJS | Derivado sin censura | GGUF | Texto | Apache 2.0 |
| 45 | [Gemma 4 26B MoE Heretic](https://huggingface.co/nohurry/gemma-4-26B-A4B-it-heretic-GUFF) | nohurry | Derivado sin censura | GGUF | Texto e imagen | Apache 2.0 |
| 46 | [Gemma 4 31B Heretic](https://huggingface.co/Stabhappy/gemma-4-31B-it-heretic-Gguf) | Stabhappy | Derivado sin censura | GGUF | Texto e imagen | Propia (ver ficha) |
| 47 | [Gemma 4 31B Abliterated](https://huggingface.co/LiconStudio/Gemma-4-31B-it-abliterated-GGUF) | LiconStudio | Derivado sin censura | GGUF | Texto | Apache 2.0 |
| 48 | [GLM 4.7 Flash Heretic](https://huggingface.co/DavidAU/GLM-4.7-Flash-Uncensored-Heretic-NEO-CODE-Imatrix-MAX-GGUF) | DavidAU | Derivado sin censura | GGUF | Texto | MIT |
| 49 | [Rocinante XL 16B](https://huggingface.co/TheDrummer/Rocinante-XL-16B-v1-GGUF) | TheDrummer | Derivado sin censura | GGUF | Texto | Propia (ver ficha) |
| 50 | [Gemma 4 E4B HauhauCS](https://huggingface.co/HauhauCS/Gemma-4-E4B-Uncensored-HauhauCS-Aggressive) | HauhauCS | Derivado sin censura | GGUF | Texto e imagen | Gemma |
| 51 | [GPT-OSS 120B Abliterated](https://huggingface.co/mradermacher/gpt-oss-120b-abliterated-GGUF) | mradermacher | Derivado sin censura | GGUF | Texto | Apache 2.0 |
| 52 | [Qwen 3.5 9B Abliterated](https://huggingface.co/mradermacher/Qwen3.5-9B-abliterated-GGUF) | mradermacher | Derivado sin censura | GGUF | Texto e imagen | Apache 2.0 |
| 53 | [GPT-OSS 20B Abliterated](https://huggingface.co/bartowski/huihui-ai_Huihui-gpt-oss-20b-BF16-abliterated-GGUF) | bartowski | Derivado sin censura | GGUF | Texto | Propia (ver ficha) |
| 54 | [Qwen 3.5 4B Abliterated](https://huggingface.co/mradermacher/Huihui-Qwen3.5-4B-abliterated-GGUF) | mradermacher | Derivado sin censura | GGUF | Texto e imagen | Apache 2.0 |
| 55 | [Qwen3-VL 8B Abliterated](https://huggingface.co/mradermacher/Qwen3-VL-8B-Instruct-abliterated-GGUF) | mradermacher | Derivado sin censura | GGUF | Texto e imagen | Apache 2.0 |
| 56 | [Llama 3.3 70B Abliterated](https://huggingface.co/bartowski/Llama-3.3-70B-Instruct-abliterated-GGUF) | bartowski | Derivado sin censura | GGUF | Texto | Llama 3.3 |
| 57 | [Llama 3.2 3B Abliterated](https://huggingface.co/mradermacher/Llama-3.2-3B-Instruct-abliterated-GGUF) | mradermacher | Derivado sin censura | GGUF | Texto | Llama 3.2 |
| 58 | [Qwen 2.5 7B Abliterated](https://huggingface.co/QuantFactory/Qwen2.5-7B-Instruct-abliterated-v2-GGUF) | QuantFactory | Derivado sin censura | GGUF | Texto | Apache 2.0 |
| 59 | [Qwen 4 35B-A3B](https://huggingface.co/bartowski/Qwen4-35B-A3B-GGUF) | bartowski | Cuantización de la comunidad | GGUF | Texto | Apache 2.0 |
| 60 | [Inkling 2 Mini](https://huggingface.co/bartowski/Inkling-2-Mini-GGUF) | bartowski | Cuantización de la comunidad | GGUF | Texto e imagen | Apache 2.0 |
| 61 | [LFM3 1.7B](https://huggingface.co/LiquidAI/LFM3-1.7B-GGUF) | LiquidAI | Oficial | GGUF | Texto | Propia (ver ficha) |
| 62 | [LFM3 VL 2B](https://huggingface.co/LiquidAI/LFM3-VL-2B-GGUF) | LiquidAI | Oficial | GGUF | Texto e imagen | Propia (ver ficha) |
| 63 | [LFM3 Omni 2B](https://huggingface.co/LiquidAI/LFM3-Omni-2B-GGUF) | LiquidAI | Oficial | GGUF | Multimodal | Propia (ver ficha) |
| 64 | [LFM3 Audio 2B](https://huggingface.co/LiquidAI/LFM3-Audio-2B-GGUF) | LiquidAI | Oficial | GGUF | Multimodal | Propia (ver ficha) |
| 65 | [Qwen 3.8 35B MoE Distill](https://huggingface.co/empero-ai/Qwen3.8-35B-A3B-Distill-GGUF) | empero-ai | Derivado de la comunidad | GGUF | Texto | Apache 2.0 |
| 66 | [FrogNano 4B](https://huggingface.co/bartowski/FrogNano-4B-2609-GGUF) | bartowski | Cuantización de la comunidad | GGUF | Texto e imagen | MIT |
| 67 | [MiMo V2.6 Distill 9B](https://huggingface.co/bartowski/MiMo-V2.6-Distill-Qwen-9B-GGUF) | bartowski | Cuantización de la comunidad | GGUF | Texto e imagen | Propia (ver ficha) |
| 68 | [Holo4 35B MoE](https://huggingface.co/bartowski/Hcompany_Holo4-35B-A3B-GGUF) | bartowski | Cuantización de la comunidad | GGUF | Texto e imagen | Apache 2.0 |
| 69 | [Qwen 3.8 27B (unsloth)](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto e imagen | Apache 2.0 |
| 70 | [Qwen 3.8 9B Distill](https://huggingface.co/empero-ai/Qwen3.8-9B-Distill-GGUF) | empero-ai | Derivado de la comunidad | GGUF | Texto | Apache 2.0 |
| 71 | [GLM 5.3 744B](https://huggingface.co/unsloth/GLM-5.3-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto | Propia (ver ficha) |
| 72 | [Ornith 1.5 9B](https://huggingface.co/ornith-ai/Ornith-1.5-9B-GGUF) | ornith-ai | Oficial | GGUF | Texto | MIT |
| 73 | [Ornith 1.5 35B MoE](https://huggingface.co/ornith-ai/Ornith-1.5-35B-A3B-GGUF) | ornith-ai | Oficial | GGUF | Texto | MIT |
| 74 | [IBM Granite 4.2 3B](https://huggingface.co/lmstudio-community/granite-4.2-3b-GGUF) | lmstudio-community | Cuantización de la comunidad | GGUF | Texto | Apache 2.0 |
| 75 | [IBM Granite 4.2 8B](https://huggingface.co/ibm-granite/granite-4.2-8b-GGUF) | ibm-granite | Oficial | GGUF | Texto | Apache 2.0 |
| 76 | [IBM Granite 4.2 30B](https://huggingface.co/ibm-granite/granite-4.2-30b-GGUF) | ibm-granite | Oficial | GGUF | Texto | Apache 2.0 |
| 77 | [Nemotron 3.5 Lightning 30B](https://huggingface.co/unsloth/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto | Propia (ver ficha) |
| 78 | [LFM 2.5 2.6B](https://huggingface.co/LiquidAI/LFM2.5-2.6B-GGUF) | LiquidAI | Oficial | GGUF | Texto | Propia (ver ficha) |
| 79 | [Agents A1 35B](https://huggingface.co/InternScience/Agents-A1-Q4_K_M-GGUF) | InternScience | Oficial | GGUF | Texto | Apache 2.0 |
| 80 | [Agents A1 4B](https://huggingface.co/InternScience/Agents-A1-4B-Q4_K_M-GGUF) | InternScience | Oficial | GGUF | Texto | Apache 2.0 |
| 81 | [DeepSeek V4 Flash 0731](https://huggingface.co/unsloth/DeepSeek-V4-Flash-0731-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto | MIT |
| 82 | [Kimi K2.7 Code 1T](https://huggingface.co/unsloth/Kimi-K2.7-Code-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto e imagen | Propia (ver ficha) |
| 83 | [Gemma 4 12B QAT](https://huggingface.co/google/gemma-4-12B-it-qat-q4_0-gguf) | google | Oficial | GGUF | Multimodal | Apache 2.0 |
| 84 | [Holo 3.1 9B](https://huggingface.co/mradermacher/Holo-3.1-9B-GGUF) | mradermacher | Cuantización de la comunidad | GGUF | Texto e imagen | Apache 2.0 |
| 85 | [LFM 2.5 8B MoE](https://huggingface.co/LiquidAI/LFM2.5-8B-A1B-GGUF) | LiquidAI | Oficial | GGUF | Texto | Propia (ver ficha) |
| 86 | [Qwen 3.5 9B DeepSeek V4 Distill](https://huggingface.co/Jackrong/Qwen3.5-9B-DeepSeek-V4-Flash-GGUF) | Jackrong | Derivado de la comunidad | GGUF | Texto e imagen | Apache 2.0 |
| 87 | [Gemma 4 31B](https://huggingface.co/unsloth/gemma-4-31B-it-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto e imagen | Apache 2.0 |
| 88 | [Gemma 4 26B MoE](https://huggingface.co/unsloth/gemma-4-26B-A4B-it-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto e imagen | Apache 2.0 |
| 89 | [Gemma 4 12B](https://huggingface.co/lmstudio-community/gemma-4-12b-it-GGUF) | lmstudio-community | Cuantización de la comunidad | GGUF | Texto e imagen | Apache 2.0 |
| 90 | [Gemma 4 E4B](https://huggingface.co/unsloth/gemma-4-E4B-it-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto e imagen | Apache 2.0 |
| 91 | [Gemma 4 E2B](https://huggingface.co/unsloth/gemma-4-E2B-it-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto e imagen | Apache 2.0 |
| 92 | [Qwen 3.6 27B](https://huggingface.co/unsloth/Qwen3.6-27B-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto e imagen | Apache 2.0 |
| 93 | [GLM 4.7 Flash](https://huggingface.co/bartowski/zai-org_GLM-4.7-Flash-GGUF) | bartowski | Cuantización de la comunidad | GGUF | Texto | MIT |
| 94 | [Mistral Medium 3.5 128B](https://huggingface.co/unsloth/Mistral-Medium-3.5-128B-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto e imagen | Propia (ver ficha) |
| 95 | [Qwen 3.5 9B (unsloth)](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto e imagen | Apache 2.0 |
| 96 | [GPT-OSS 20B](https://huggingface.co/unsloth/gpt-oss-20b-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto | Apache 2.0 |
| 97 | [Qwen3-Coder-Next](https://huggingface.co/unsloth/Qwen3-Coder-Next-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto | Apache 2.0 |
| 98 | [Qwen 3.5 4B (unsloth)](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto e imagen | Apache 2.0 |
| 99 | [Mistral Small 4 119B (unsloth)](https://huggingface.co/unsloth/Mistral-Small-4-119B-2603-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto e imagen | Apache 2.0 |
| 100 | [Qwen3-Coder 30B](https://huggingface.co/unsloth/Qwen3-Coder-30B-A3B-Instruct-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto | Apache 2.0 |
| 101 | [Nemotron 3 Nano 4B](https://huggingface.co/unsloth/NVIDIA-Nemotron-3-Nano-4B-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto | Propia (ver ficha) |
| 102 | [Ministral 3 3B](https://huggingface.co/mistralai/Ministral-3-3B-Instruct-2512-GGUF) | mistralai | Oficial | GGUF | Texto e imagen | Apache 2.0 |
| 103 | [Ministral 3 8B](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512-GGUF) | mistralai | Oficial | GGUF | Texto e imagen | Apache 2.0 |
| 104 | [Ministral 3 14B](https://huggingface.co/mistralai/Ministral-3-14B-Instruct-2512-GGUF) | mistralai | Oficial | GGUF | Texto e imagen | Apache 2.0 |
| 105 | [Devstral Small 2 24B](https://huggingface.co/unsloth/Devstral-Small-2-24B-Instruct-2512-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto e imagen | Propia (ver ficha) |
| 106 | [Hermes 4.3 36B](https://huggingface.co/NousResearch/Hermes-4.3-36B-GGUF) | NousResearch | Oficial | GGUF | Texto | Apache 2.0 |
| 107 | [GPT-OSS 120B](https://huggingface.co/unsloth/gpt-oss-120b-GGUF) | unsloth | Cuantización de la comunidad | GGUF | Texto | Apache 2.0 |
| 108 | [Phi-4 Mini](https://huggingface.co/lmstudio-community/Phi-4-mini-instruct-GGUF) | lmstudio-community | Cuantización de la comunidad | GGUF | Texto | Propia (ver ficha) |
| 109 | [Llama 3.3 70B](https://huggingface.co/bartowski/Llama-3.3-70B-Instruct-GGUF) | bartowski | Cuantización de la comunidad | GGUF | Texto | Llama 3.3 |
| 110 | [Hermes 3 Llama 3.2 3B](https://huggingface.co/mradermacher/Hermes-3-Llama-3.2-3B-GGUF) | mradermacher | Cuantización de la comunidad | GGUF | Texto | Llama 3 |

Notas:

- **7. Qwen 3.6 40B Claude 4.6 Opus Deckard**: Tiene "Claude 4.6 Opus" en el nombre, pero no es un modelo de Anthropic: es un derivado de la comunidad hecho sobre Qwen3.6-27B.
- **9. Qwen3 235B-A22B Thinking**: Los archivos vienen partidos (.part1of3, .part2of3...): hay que unir las partes antes de usarlos. `modelos-ia info 9` te da los comandos.
- **33. Qwythos 9B Mythos Abliterated**: El repositorio dice "Claude" en el nombre, pero no es un modelo de Anthropic: es un derivado de la comunidad hecho sobre empero-ai/Qwythos-9B-Claude-Mythos-5-1M.
- **43. Qwen 3.6 35B MoE Opus Abliterated**: El repositorio dice "Claude" en el nombre, pero no es un modelo de Anthropic: es un derivado de la comunidad hecho sobre lordx64/Qwen3.6-35B-A3B-Claude-4.7-Opus-Reasoning-Distilled.
<!-- tabla:fin -->

"Entrada" y "Licencia" son lo que declara cada ficha en Hugging Face. Antes de usar un modelo en un proyecto comercial, leé la licencia completa.

### Qué significa cada columna

- **Oficial**: lo publica la empresa o el laboratorio que entrenó el modelo.
- **Derivado sin censura**: una versión que la comunidad hizo a partir de un modelo oficial, con los rechazos de seguridad quitados (por eso los nombres llevan "uncensored" o "heretic"). Puede responder cosas que el original rechazaría.
- **Cuantización de la comunidad**: el modelo oficial comprimido por otra persona para que ocupe menos memoria.
- **Derivado de la comunidad**: un modelo que otra persona reentrenó o destiló a partir de uno oficial.
- **GGUF**: formato para llama.cpp, [LM Studio](https://lmstudio.ai) u [Ollama](https://ollama.com).
- **GGUF en partes**: el archivo viene dividido y hay que unir las partes antes de usarlo.
- **Pesos originales / BF16**: los pesos como los publicó el autor, para [Transformers](https://github.com/huggingface/transformers) o vLLM. Piden más memoria que un GGUF.

Los modelos sin censura no tienen los filtros del original. Quien los use es responsable de lo que hace con ellos y de respetar la ley y la licencia de cada uno. Este repositorio no aloja ningún modelo: solo enlaza a Hugging Face, Ollama y a cada proveedor.

## Modelos gratis por API

Si tu compu no alcanza, hay proveedores que dan acceso gratis a modelos por API: algunos sin clave, otros con una clave que sacás en un minuto y la mayoría con un cupo por día o por mes. `modelos-ia gratis` los lista del más capaz al más chico y se puede filtrar:

```
modelos-ia gratis --vision --herramientas --contexto 128   # ven imágenes, usan herramientas, 128K de contexto o más
modelos-ia gratis --proveedor groq                          # los de un proveedor
modelos-ia gratis --tarea embeddings                        # también: transcripcion, video, decision, traduccion
modelos-ia proveedores                                      # cuántos modelos tiene cada uno y dónde sacar la clave
```

La lista completa, con los límites de cada modelo, está en [docs/gratis.md](docs/gratis.md). Sale del catálogo público que publica cada mes [freellmapi](https://github.com/tashfeenahmed/freellmapi), y se actualiza con:

```
python scripts/importar_gratis.py
modelos-ia readme --escribir
```

freellmapi también es un servidor que junta todos estos proveedores detrás de una sola dirección compatible con OpenAI y pasa al siguiente cuando uno se queda sin cupo. Si querés usarlos así, instalalo desde su repositorio. Su catálogo pago tiene más modelos que el público; acá solo está el público.

## Imagen, video, audio y 3D

`modelos-ia medios` lista paquetes para [ComfyUI](https://github.com/comfyanonymous/ComfyUI): generar imágenes, video, voz y música, sincronizar labios, escalar imágenes y armar modelos 3D. Cada paquete dice cuánta memoria de video pide y trae todos los archivos que hacen falta.

```
modelos-ia medios --vram 12             # los que entran en una placa de 12 GB
modelos-ia medios --tarea video
modelos-ia medios 1                     # los comandos para bajar cada archivo a su carpeta de ComfyUI
```

La lista completa está en [docs/medios.md](docs/medios.md). Los datos (enlaces, tamaños, sumas SHA-256 y memoria de video) vienen del catálogo de [locally-uncensored](https://github.com/PurpleDoubleD/locally-uncensored).

## Cómo sumar un modelo

Los modelos para correr en tu compu están en [`src/modelos_ia/catalogo.toml`](src/modelos_ia/catalogo.toml) y los de imagen, video y audio en [`src/modelos_ia/medios.toml`](src/modelos_ia/medios.toml). Los gratis por API los genera el script de arriba. Mirá [CONTRIBUTING.md](CONTRIBUTING.md) para sumar uno o corregir un dato. Si preferís no tocar código, abrí un issue con el enlace.

## De dónde salen los datos

- [freellmapi](https://github.com/tashfeenahmed/freellmapi), de Tashfeen Ahmed (licencia MIT): la lista de modelos gratis por API y de proveedores.
- [locally-uncensored](https://github.com/PurpleDoubleD/locally-uncensored), de PurpleDoubleD (licencia AGPL-3.0): los modelos locales del 19 en adelante, los de Ollama y los de imagen, video y audio. De ese catálogo tomamos solo datos (nombres, enlaces, tamaños, sumas SHA-256 y memoria de video), no su código ni sus textos.
- [Hugging Face](https://huggingface.co): licencias, modelo base y tamaño real de los archivos, consultados con su API pública.

Más detalle en [AVISOS.md](AVISOS.md).

## Licencia

[MIT](LICENSE). Cada modelo tiene su propia licencia, que es la que vale para usarlo.
