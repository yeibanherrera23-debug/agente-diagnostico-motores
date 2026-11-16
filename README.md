# Agente inteligente para el diagnóstico y evaluación del estado de motores automotrices

Proyecto final del curso de Inteligencia Artificial, Universidad Tecnológica de Bolívar.

**Integrantes:** Yeiban Camilo Herrera Pérez, Valerie Jireth Pájaro Fernández, Salvador Simarra Cassiani.

## Descripción

Agente de apoyo al diagnóstico de motores con dos módulos:

- **Módulo 1 — Diagnóstico basado en reglas:** a partir de los síntomas que reporta el usuario, identifica el sistema probablemente afectado (combustible, lubricación o enfriamiento), sugiere causas y recomienda revisiones.
- **Módulo 2 — Evaluación con aprendizaje automático:** a partir de seis lecturas de sensores, clasifica el motor como normal o defectuoso y explica su decisión.

Ruta principal: C (aprendizaje automático). Complemento: razonamiento con reglas (ruta B).

## Datos

- **Fuente:** [Automotive Vehicles Engine Health Dataset](https://www.kaggle.com/datasets/parvmodi/automotive-vehicles-engine-health-dataset) (Kaggle, parvmodi).
- **Licencia:** CC0: Public Domain.
- **Tamaño:** 19.535 registros, 6 variables numéricas y la etiqueta `Engine Condition` (0 = normal, 1 = defectuoso).
- **Archivo:** `data/engine_data.csv`. No contiene datos personales.

## Estructura del repositorio

```
data/          Conjunto de datos
notebooks/     Exploración de datos
src/           Código de la solución
experiments/   Resultados de los experimentos y semilla utilizada
docs/          Bitácora de uso de IA generativa
```

## Instalación y ejecución

Requiere Python 3.11 a 3.14.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python src/particion.py
python src/lineas_base.py
python src/evaluar_reglas.py
python src/modelos.py
python src/evaluacion_final.py
streamlit run src/app.py
```

`src/modelos.py` tarda varios minutos (búsqueda de hiperparámetros).

- `src/particion.py` divide los datos en entrenamiento, validación y prueba (70/15/15, estratificada, semilla 42) y los guarda en `data/`.
- `src/lineas_base.py` evalúa el clasificador de clase predominante y la regresión logística con validación cruzada de 5 pliegues y en el conjunto de validación. Los resultados quedan en `experiments/`.
- `src/evaluar_reglas.py` evalúa el módulo de reglas (`data/reglas.csv`) con los 20 casos de prueba de `data/casos_prueba_reglas.csv`, tomados de la bibliografía técnica. El resultado queda en `experiments/reglas_resultados.csv`.
- `src/modelos.py` ajusta los hiperparámetros del árbol de decisión y de Random Forest con `GridSearchCV` (5 pliegues, F1-macro) y los compara con las líneas base.
- `src/evaluacion_final.py` elige el umbral de decisión de cada modelo en validación (máximo F1-macro con recall de la clase defectuosa ≥ 0,70), evalúa una sola vez en prueba, mide el desempeño por terciles de RPM y guarda los errores para su análisis en `experiments/evaluacion_final/`.
- `src/app.py` es el prototipo: diagnóstico por síntomas (módulo 1) y evaluación por sensores (módulo 2).

## Resultados actuales

Líneas base, validación cruzada de 5 pliegues sobre el conjunto de entrenamiento:

| Modelo | F1-macro | AUC | Recall defectuoso | Exactitud |
|---|---|---|---|---|
| Clase predominante | 0,387 | 0,500 | 1,000 | 0,631 |
| Regresión logística | 0,576 ± 0,007 | 0,688 | 0,875 | 0,660 |

Módulo 2, conjunto de prueba (umbral de decisión elegido en validación):

| Modelo | Umbral | F1-macro | AUC | Recall defectuoso | Exactitud |
|---|---|---|---|---|---|
| Clase predominante | 0,50 | 0,387 | 0,500 | 1,000 | 0,631 |
| Regresión logística | 0,62 | 0,637 | 0,696 | 0,699 | 0,655 |
| Árbol de decisión | 0,44 | 0,621 | 0,679 | 0,709 | 0,645 |
| Random Forest | 0,47 | 0,639 | 0,699 | 0,709 | 0,659 |

Módulo 1, diagnóstico basado en reglas (20 reglas, 20 casos de prueba):

| Aciertos | Porcentaje | Umbral de la propuesta |
|---|---|---|
| 17 de 20 | 85 % | 80 % (cumple) |

## Notebooks

- `notebooks/01_exploracion_datos.ipynb`: exploración de datos.
- `notebooks/02_particion_y_lineas_base.ipynb`: partición sin fuga y líneas base.
