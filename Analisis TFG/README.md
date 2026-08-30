# Análisis del Avance 2 — Valeria Leiva Solano

Cuaderno reproducible del análisis estadístico de la encuesta sobre calidad del servicio,
seguridad digital y protección de datos en usuarios financieros costarricenses (n = 203).

## Cómo correrlo en VS Code

**1. Abrí esta carpeta en VS Code** (File → Open Folder). VS Code te va a sugerir instalar
las dos extensiones que necesita: *Python* y *Jupyter*. Aceptá.

**2. Creá el entorno virtual e instalá las librerías.** En la terminal integrada
(Terminal → New Terminal):

```bash
python3 -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**3. Abrí `Analisis_Avance2_Leiva.ipynb`** y arriba a la derecha elegí el kernel:
*Select Kernel → Python Environments → .venv*.

**4. Corré todo** con *Run All*. Tarda menos de un minuto.

## Qué hace el cuaderno

Doce secciones numeradas: carga y depuración de datos, alfa de Cronbach por escala,
estadística descriptiva, verificación de supuestos, correlaciones, regresión múltiple con
errores robustos HC3 y sus diagnósticos, comparación entre grupos, prueba de Harman para
sesgo de método común, y codificación por contenido de las respuestas abiertas.

Al correrlo reescribe dos carpetas:

- `figuras/` — 9 PNG a 300 ppp, los mismos que usa el documento LaTeX
- `tablas/` — 12 CSV con cada tabla del documento

Los archivos que ya vienen en el ZIP son la salida de la última corrida, así que podés
comparar antes y después.

## Verificar que nada se rompió

```bash
python verificar_resultados.py
```

Recalcula desde cero las 50 cifras que aparecen en el documento —muestra, alfas, medias,
correlaciones, coeficientes de regresión, pruebas de grupo, Harman— y las compara con lo
publicado. Termina con código 0 si todo coincide y con código 1 si algo cambió, indicando
exactamente qué. Usalo después de tocar los datos o de actualizar librerías.

## Un detalle del cuaderno

En la celda de configuración hay una bandera:

```python
TITULOS_EN_FIGURA = False
```

Está en `False` porque en el documento LaTeX el título va en el pie de figura y se
duplicaría. Ponela en `True` si querés las figuras autocontenidas, con su título adentro,
por ejemplo para una presentación.

## Archivos

| Archivo | Qué es |
|---|---|
| `Analisis_Avance2_Leiva.ipynb` | el análisis completo |
| `respuestas_encuesta.xlsx` | exportación cruda del formulario (209 respuestas) |
| `datos_procesados.csv` | datos ya depurados y con los índices por dimensión |
| `verificar_resultados.py` | contraste de las cifras del documento |
| `requirements.txt` | dependencias |

## Nota sobre los datos

`respuestas_encuesta.xlsx` es la exportación directa del formulario y es anónima: no
contiene nombres, correos ni ningún dato que identifique a las personas participantes.
