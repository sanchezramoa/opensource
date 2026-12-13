# Cómo colaborar

## Sumar o corregir un modelo

1. Revisá que el modelo no esté ya en [`src/modelos_ia/catalogo.toml`](src/modelos_ia/catalogo.toml).
2. Agregá un bloque `[[modelo]]` al final, con los datos de la ficha de Hugging Face. Los campos están explicados arriba de todo en el archivo.
3. Actualizá la tabla del README y corré los tests:

```
pip install -e ".[dev]"
modelos-ia readme --escribir
modelos-ia verificar
python -m pytest
```

4. Abrí un pull request.

Entran modelos que se puedan descargar sin pedir acceso y que tengan la licencia declarada en su ficha. Si no es oficial, completá `base` con el modelo del que deriva. No se suben archivos de pesos a este repositorio: solo enlaces.

Si no querés tocar código, abrí un issue con la plantilla "Sumar un modelo".

## Imagen, video y audio

Los paquetes para ComfyUI están en [`src/modelos_ia/medios.toml`](src/modelos_ia/medios.toml). Cada `[[medio]]` lleva sus archivos en bloques `[[medio.archivo]]` con el enlace directo, la carpeta de `ComfyUI/models` donde va y el tamaño. Si tenés la suma SHA-256, sumala.

## Modelos gratis por API

No se editan a mano: `src/modelos_ia/gratis.toml` lo genera `python scripts/importar_gratis.py` con el catálogo público de freellmapi. Si aparece una condición de proveedor nueva, queda en inglés: agregá la traducción en `TRADUCCIONES`, dentro del script, y volvé a correrlo.

## Cambios en la herramienta

Los tests no usan la red: las consultas a Hugging Face se reemplazan por datos de prueba. Si cambiás cómo se agrupan los archivos o cómo se estima la memoria, sumá un test con el caso nuevo.

Si una estimación de memoria no se parece a lo que pasa en tu equipo, abrí un issue con el modelo, la variante, tu RAM y tu placa de video.
