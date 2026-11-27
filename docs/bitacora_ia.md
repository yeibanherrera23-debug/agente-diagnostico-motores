# Bitácora humano-IA

Registro del uso de herramientas de IA generativa durante el proyecto *Agente inteligente para el diagnóstico y evaluación del estado de motores automotrices*.

## Integrantes y reparto de trabajo

| Integrante | Pasos a cargo |
|---|---|
| Yeiban Camilo Herrera Pérez | Repositorio y entorno, exploración de datos, base de reglas, modelos, evaluación final y prototipo (pasos 1, 2, 7, 8 y 9) |
| Valerie Jireth Pájaro Fernández | Propuesta del Hito 1 y página de avance del Hito 2 (pasos 0, 6 y 5) |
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
### Entrada 6 · 2026-11-26

| Campo | Detalle |
|---|---|
| Integrante | Valerie Jireth Pajaro Fernandez |
| Herramienta | Claude |
| Para qué se usó | Confirmar que el proyecto fuera adecuado para el curso: que el alcance (dos módulos y motores automotrices) y el conjunto de datos de Kaggle se ajustaran a la ruta C y a lo que requiere la guía |
| Qué se aceptó, modificó o descartó | Se aceptó la ruta C como principal y la ruta B como adicional. Se eliminaron las cifras del conjunto de datos obtenidas de copias externas |
| Cómo se verificó | Se examinó el archivo `engine_data.csv`: registros, balance de clases (63,05 % defectuosos), valores nulos, duplicados y atípicos. El equipo decidió los umbrales |

### Entrada 7 · 2026-11-26

| Campo | Detalle |
|---|---|
| Integrante | Salvador Simarra Cassiani |
| Herramienta | Claude |
| Para qué se usó | Preparar el entorno (carpeta aparte, entorno virtual e instalación) y escribir el notebook `02_particion_y_lineas_base.ipynb`: partición estratificada sin fuga de datos con semilla 42 y dos líneas base (clase predominante y regresión logística con estandarización dentro de un Pipeline), con validación cruzada de 5 pliegues solo sobre entrenamiento |
| Qué se aceptó, modificó o descartó | Se desarrolló el código con las conclusiones de las cifras obtenidas. Se usó Command Prompt en lugar de PowerShell para activar el entorno, por la restricción de scripts de Windows |
| Cómo se verificó | Se ejecutó cada celda y se comprobó la salida esperada (19.535 filas; partición de 13.674, 2.930 y 2.931 registros; F1-macro de 0,387 y 0,576; AUC de 0,500 y 0,688; recall de 0,875). Se reinició el kernel y se ejecutó todo desde cero |

### Entrada 8 · 2026-11-26

| Campo | Detalle |
|---|---|
| Integrante | Salvador Simarra Cassiani |
| Herramienta | Claude |
| Para qué se usó | Buscar fuentes de diagnóstico de motores y construir 20 casos de prueba para el módulo de reglas |
| Qué se aceptó, modificó o descartó | Se usaron seis fuentes (IPD, 2009; Perkins, 2025; UTI, 2026; Diesel Pro Power, 2025, sobre presión de aceite; HVI, 2026; y el manual de taller del Ford Mustang 2014, sección 303-00). Se descartaron tres: la guía Cummins de Diesel Pro Power por redundante, AA1Car por no tener fecha y el manual técnico del ejército porque solo se vio su índice de fallas |


### Entrada 9 · 2026-11-26

| Campo | Detalle |
|---|---|
| Integrante | Salvador Simarra Cassiani |
| Herramienta | Claude |
| Para qué se usó | Buscar fuentes de relevancia sobre el costo de las paradas no programadas y referencias para el apoyo documentado |
| Qué se aceptó, modificó o descartó | Se aprobaron las siete referencias propuestas (Russell y Norvig; Jardine et al.; Carvalho et al.; Vergara et al.; Zheng et al.; Ahmad et al.; Breiman) y el informe de Siemens (2024) como fuente de relevancia. Los párrafos redactados se usan como guía de contenido y el texto final lo redacta el estudiante con sus propias palabras |
| Cómo se verificó | Se abrieron las páginas de cada fuente para comprobar autores, revista y año, y se contrastaron las cifras de Siemens en el PDF original (2,3 millones de dólares por hora en la industria automotriz; 1,4 billones de dólares anuales, el 11 % de los ingresos de las 500 mayores empresas). Limitaciones: de Zheng solo se vio el resumen, para Ahmad no se encontró DOI y el DOI de Vergara proviene de la propuesta |