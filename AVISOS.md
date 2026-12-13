# Avisos de terceros

modelos-ia usa datos de otros proyectos. Este archivo dice cuáles y bajo qué licencia.

## freellmapi

`src/modelos_ia/gratis.toml` se genera con `scripts/importar_gratis.py` a partir del catálogo público de freellmapi (https://github.com/tashfeenahmed/freellmapi) y de la lista de proveedores de su archivo `client/src/components/keys/shared.tsx`. Las condiciones de cada proveedor están traducidas al castellano. Su licencia:

```
MIT License

Copyright (c) 2026 Tashfeen Ahmed

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## locally-uncensored

Los modelos del 19 en adelante de `src/modelos_ia/catalogo.toml`, los bloques `[[ollama]]` del mismo archivo y `src/modelos_ia/medios.toml` salen del catálogo de modelos de locally-uncensored (https://github.com/PurpleDoubleD/locally-uncensored), que tiene licencia AGPL-3.0. Tomamos solo datos: nombres de modelos, enlaces de descarga, tamaños, sumas SHA-256, carpetas de ComfyUI, memoria de video y etiquetas. No copiamos su código, sus descripciones ni sus imágenes.

## Hugging Face

La licencia, el modelo base y el tipo de entrada de cada modelo salen de la API pública de Hugging Face (https://huggingface.co/docs/hub/api) y de lo que declara la ficha de cada modelo. Cada modelo tiene su propia licencia, que es la que vale para usarlo.
