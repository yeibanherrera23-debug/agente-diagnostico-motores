# Bitácora humano-IA

Registro del uso de herramientas de IA generativa durante el proyecto *Agente inteligente para el diagnóstico y evaluación del estado de motores automotrices*.

## Integrantes y reparto de trabajo

| Integrante | Pasos a cargo |
|---|---|
| Yeiban Camilo Herrera Pérez | Repositorio y entorno, exploración de datos, base de reglas, modelos, evaluación final y prototipo (pasos 1, 2, 6, 7, 8 y 9) |
| Valerie Jireth Pájaro Fernández | Propuesta del Hito 1 y página de avance del Hito 2 (pasos 0 y 5) |
| Salvador Simarra Cassiani | Partición y líneas base, y casos de prueba del módulo de reglas (pasos 3, 4 y 8) |

## Herramientas utilizadas

| Herramienta | Uso principal |
|---|---|
| Claude (Anthropic) | Apoyo en código y explicación de conceptos |

## Registro de uso

### Entrada 1 · 2026-11-9

| Campo | Detalle |
|---|---|
| Integrante | Yeiban Herrera |
| Herramienta | Claude |
| Para qué se usó | Preparar el notebook de exploración de datos |
| Qué se aceptó, modificó o descartó | Se aceptaron los archivos. |
| Cómo se verificó | Instalación en Windows con Python 3.14 y ejecución completa del notebook |
### Entrada 2 · 2026-11-11

| Campo | Detalle |
|---|---|
| Integrante | Yeiban Herrera |
| Herramienta | Claude |
| Para qué se usó | Completar el notebook de partición iniciado por Salvador Simarra, crear los scripts de partición y líneas base |
| Qué se aceptó, modificó o descartó | Se conservó la celda de carga de datos del notebook original. La lógica se movió a `src/` para cumplir el requisito de ejecución desde scripts |
| Cómo se verificó | Ejecución de `src/particion.py` y `src/lineas_base.py` |
### Entrada 3 · 2026-11-15

| Campo | Detalle |
|---|---|
| Integrante | Yeiban Herrera |
| Herramienta | Claude |
| Para qué se usó | ayudar en la creación del motor de inferencia (`src/reglas.py`) y el evaluador del módulo 1 (`src/evaluar_reglas.py`) |
| Qué se aceptó, modificó o descartó | Se aceptaron los casos. Se descartó la sugerencia de reemplazar los casos con síntomas repetidos, porque representan fallas frecuentes en la práctica. Se modificó el síntoma «aceite contaminado o diluido», que se dividió en «aceite diluido con combustible» y «aceite lechoso o espumoso», y se ajustaron los casos 10, 13 y 19 al criterio de causa raíz |
| Cómo se verificó | Revisión de cada caso con experiencia en mecánica; verificación de la existencia de dos fuentes; ejecución del evaluador con reglas de prueba |
### Entrada 4 · 2026-11-16

| Campo | Detalle |
|---|---|
| Integrante | Yeiban Herrera |
| Herramienta | Claude |
| Para qué se usó | Ayudar a crear los scripts de ajuste de hiperparámetros (`src/modelos.py`), evaluación final (`src/evaluacion_final.py`) y el prototipo en Streamlit (`src/app.py`) |
| Qué se aceptó, modificó o descartó | Se aceptaron las correciones y avances de los scripts porque tenían errores. Se modificó la comparación: el umbral de decisión se eligió en validación para todos los modelos, no solo para Random Forest, lo que redujo la mejora sobre la regresión logística de 0,063 a 0,002 |
| Cómo se verificó | Ejecución completa de los scripts; prueba de la app con un navegador automatizado en sus dos pestañas; verificación de las modificaciones en vivo (umbral, profundidad del árbol, eliminación de una regla) |
### Entrada 5 · 2026-11-16

| Campo | Detalle |
|---|---|
| Integrante | Yeiban Herrera |
| Herramienta | Claude |
| Para qué se usó | Corregir un error de la app al mostrar la explicación del módulo 2 |
| Qué se aceptó, modificó o descartó | Se modificó la gráfica de importancia de variables: se cambió `st.bar_chart` (que usa la librería Altair, incompatible con Python 3.14) por una gráfica de matplotlib |
| Cómo se verificó | Ejecución de la app en Windows con Python 3.14; la sección de explicación se muestra sin errores |
