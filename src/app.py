"""Prototipo del agente: diagnóstico por síntomas (reglas) y evaluación por sensores (Random Forest).

Uso: streamlit run src/app.py
Requiere haber ejecutado antes src/particion.py, src/modelos.py y src/evaluacion_final.py.

Pestañas:
- Diagnóstico completo: combina los dos módulos en una sola conclusión.
- Módulo 1 · Síntomas: solo el sistema de reglas.
- Módulo 2 · Sensores: solo el modelo de aprendizaje automático.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from datos import CARPETA_EXPERIMENTOS, VARIABLES, cargar_particion
from modelos import mejores_modelos
from reglas import SINTOMAS_VALIDOS, cargar_reglas, diagnosticar

ETIQUETAS = {
    "rpm": "RPM del motor",
    "presion_aceite": "Presión de aceite",
    "presion_combustible": "Presión de combustible",
    "presion_refrigerante": "Presión de refrigerante",
    "temp_aceite": "Temperatura de aceite (°C)",
    "temp_refrigerante": "Temperatura de refrigerante (°C)",
}
SISTEMAS_DIAGNOSTICABLES = ("combustible", "lubricación", "enfriamiento")

st.set_page_config(page_title="Agente de diagnóstico de motores", layout="centered")


@st.cache_resource
def cargar_modelo():
    X, y = cargar_particion("entrenamiento")
    modelo = mejores_modelos()["Random Forest"]
    modelo.fit(X, y)
    with open(CARPETA_EXPERIMENTOS / "evaluacion_final" / "umbrales_decision.json", encoding="utf-8") as f:
        umbral = json.load(f)["Random Forest"]
    normales = X[y == 0]
    rangos = pd.DataFrame({"p5": normales.quantile(0.05), "p95": normales.quantile(0.95)})
    return modelo, umbral, X.median(), rangos


@st.cache_resource
def cargar_base_reglas():
    return cargar_reglas()


# ---------- Módulo 1: presentación del resultado de las reglas ----------

def mostrar_sistema(resultado, nombre):
    datos_sistema = resultado["por_sistema"][nombre]
    st.markdown("**Causas probables**")
    for causa in datos_sistema["causas"]:
        st.markdown(f"- {causa}")
    st.markdown("**Qué revisar**")
    for item in datos_sistema["revisar"]:
        st.markdown(f"- {item}")


def mostrar_resultado_reglas(resultado):
    sistema = resultado["sistema"]
    por_sistema = resultado["por_sistema"]
    if sistema == "sin diagnóstico":
        st.warning("Ninguna regla aplica a esta combinación de síntomas.")
    elif sistema == "indeterminado":
        empatados = resultado["sistemas_empatados"]
        st.warning(f"Los síntomas apuntan con la misma fuerza a {len(empatados)} sistemas: "
                   f"**{' y '.join(empatados)}**. Se recomienda inspeccionar ambos, empezando por "
                   "la revisión más sencilla.")
        for columna, nombre in zip(st.columns(len(empatados)), empatados):
            with columna:
                st.subheader(nombre.capitalize())
                mostrar_sistema(resultado, nombre)
    else:
        st.success(f"Sistema probablemente afectado: **{sistema}**")
        mostrar_sistema(resultado, sistema)
        otros = [s for s in por_sistema if s != sistema]
        if otros:
            st.markdown("**También es posible, con menos evidencia:**")
            for nombre in otros:
                with st.expander(f"{nombre.capitalize()} (puntaje {por_sistema[nombre]['puntaje']} "
                                 f"frente a {por_sistema[sistema]['puntaje']})"):
                    mostrar_sistema(resultado, nombre)
    with st.expander("Explicación del razonamiento"):
        st.write("Reglas disparadas:", ", ".join(resultado["reglas_disparadas"]) or "ninguna")
        st.write("Puntaje por sistema (suma de síntomas de las reglas disparadas):", resultado["puntajes"])


# ---------- Módulo 2: formulario y presentación del modelo ----------

def formulario_sensores(clave):
    _, _, medianas, _ = cargar_modelo()
    columnas = st.columns(2)
    lectura = {}
    for i, var in enumerate(VARIABLES):
        lectura[var] = columnas[i % 2].number_input(ETIQUETAS[var], value=float(round(medianas[var], 2)),
                                                    min_value=0.0, step=0.1, format="%.2f",
                                                    key=f"{clave}_{var}")
    return lectura


def evaluar_sensores(lectura):
    modelo, umbral, _, rangos = cargar_modelo()
    X = pd.DataFrame([lectura])[VARIABLES]
    probabilidad = float(modelo.predict_proba(X)[0, 1])
    fuera = [var for var in VARIABLES if not rangos.loc[var, "p5"] <= lectura[var] <= rangos.loc[var, "p95"]]
    return {"probabilidad": probabilidad, "umbral": umbral, "defectuoso": probabilidad >= umbral,
            "fuera_de_rango": fuera}


def mostrar_resultado_modelo(lectura, evaluacion):
    modelo, umbral, _, rangos = cargar_modelo()
    p = evaluacion["probabilidad"]
    if evaluacion["defectuoso"]:
        st.error(f"Estado estimado: **defectuoso** (probabilidad de falla {p:.0%}, umbral {umbral:.0%})")
    else:
        st.success(f"Estado estimado: **normal** (probabilidad de falla {p:.0%}, umbral {umbral:.0%})")
    with st.expander("Explicación de la decisión"):
        tabla = rangos.copy()
        tabla.insert(0, "lectura", pd.Series(lectura))
        tabla["fuera del rango normal"] = ["sí" if v in evaluacion["fuera_de_rango"] else "" for v in tabla.index]
        tabla.index = [ETIQUETAS[v] for v in tabla.index]
        tabla.columns = ["Lectura", "Normal p5", "Normal p95", "Fuera del rango normal"]
        st.write("Rango de lecturas del 90 % central de los motores normales del conjunto de entrenamiento:")
        st.dataframe(tabla.round(2))
        importancias = pd.Series(modelo.feature_importances_, index=[ETIQUETAS[v] for v in VARIABLES])
        st.write("Peso de cada variable en el modelo:")
        fig, ax = plt.subplots(figsize=(6, 2.8))
        importancias.sort_values().plot.barh(ax=ax, color="#4C72B0")
        ax.set_xlabel("Importancia")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    st.caption("Limitación: el desempeño es menor en motores a RPM altas, donde el modelo detecta "
               "menos fallas. Ante una sospecha, complemente con el módulo de síntomas.")


# ---------- Integración de los dos módulos ----------

def conclusion_combinada(resultado_reglas, evaluacion):
    """Une las salidas de los dos módulos en una sola recomendación.

    El módulo 2 responde SI hay riesgo de falla; el módulo 1 responde DÓNDE buscarla.
    Los síntomas observados tienen prioridad cuando los sensores no detectan riesgo,
    porque el modelo tiene baja detección en algunas condiciones (RPM altas).
    """
    if resultado_reglas is None:
        sistemas = []
    elif resultado_reglas["sistema"] in SISTEMAS_DIAGNOSTICABLES:
        sistemas = [resultado_reglas["sistema"]]
    else:
        sistemas = resultado_reglas["sistemas_empatados"]
    donde = " y ".join(f"**{s}**" for s in sistemas)

    if evaluacion is None:
        if sistemas:
            return "info", f"Solo con síntomas: revise el sistema de {donde}. Agregue lecturas de sensores para estimar el riesgo de falla."
        return "info", "Los síntomas ingresados no permiten señalar un sistema. Agregue más síntomas o lecturas de sensores."

    p = evaluacion["probabilidad"]
    if evaluacion["defectuoso"] and sistemas:
        return "error", (f"Riesgo de falla: los sensores indican un motor defectuoso (probabilidad {p:.0%}) "
                         f"y los síntomas señalan el sistema de {donde}. Priorice esa revisión.")
    if evaluacion["defectuoso"]:
        fuera = ", ".join(ETIQUETAS[v].lower() for v in evaluacion["fuera_de_rango"])
        detalle = f" Empiece por las lecturas fuera de rango: {fuera}." if fuera else ""
        return "error", (f"Riesgo de falla: los sensores indican un motor defectuoso (probabilidad {p:.0%}), "
                         f"pero no hay síntomas que señalen un sistema. Haga una inspección general.{detalle}")
    if sistemas:
        return "warning", (f"Los sensores no indican riesgo (probabilidad {p:.0%}), pero los síntomas señalan el "
                           f"sistema de {donde}. Revíselo: los síntomas observados tienen prioridad, porque el "
                           "modelo detecta menos fallas en algunas condiciones, como RPM altas.")
    return "success", f"Sin indicios de falla: los sensores no indican riesgo (probabilidad {p:.0%}) y no hay síntomas que señalen un sistema."


# ---------- Interfaz ----------

st.title("Agente de diagnóstico de motores")
st.caption("Herramienta de apoyo al diagnóstico. No reemplaza la inspección de un mecánico calificado.")

pestana_completo, pestana_sintomas, pestana_sensores = st.tabs(
    ["Diagnóstico completo", "Módulo 1 · Síntomas", "Módulo 2 · Sensores"])

with pestana_completo:
    st.subheader("Diagnóstico completo")
    st.write("Ingrese los síntomas que observa, las lecturas de los sensores o ambos. "
             "Los sensores indican **si** hay riesgo de falla; los síntomas indican **dónde** buscarla.")
    sintomas = st.multiselect("Síntomas observados (opcional)", SINTOMAS_VALIDOS, key="completo_sintomas")
    usa_sensores = st.checkbox("Tengo lecturas de los sensores del motor", value=True)
    lectura = formulario_sensores("completo") if usa_sensores else None
    if st.button("Diagnosticar motor", key="btn_completo", disabled=not sintomas and not usa_sensores):
        resultado_reglas = diagnosticar(sintomas, cargar_base_reglas()) if sintomas else None
        evaluacion = evaluar_sensores(lectura) if usa_sensores else None
        tipo, mensaje = conclusion_combinada(resultado_reglas, evaluacion)
        getattr(st, tipo)(mensaje)
        if resultado_reglas is not None:
            st.markdown("#### Detalle del módulo 1 · Síntomas")
            mostrar_resultado_reglas(resultado_reglas)
        if evaluacion is not None:
            st.markdown("#### Detalle del módulo 2 · Sensores")
            mostrar_resultado_modelo(lectura, evaluacion)

with pestana_sintomas:
    st.subheader("Diagnóstico basado en reglas")
    st.write("Seleccione los síntomas que observa en el motor.")
    seleccion = st.multiselect("Síntomas", SINTOMAS_VALIDOS, key="reglas_sintomas")
    if st.button("Diagnosticar", key="btn_reglas", disabled=not seleccion):
        mostrar_resultado_reglas(diagnosticar(seleccion, cargar_base_reglas()))

with pestana_sensores:
    st.subheader("Evaluación con aprendizaje automático")
    st.write("Ingrese las lecturas de los sensores del motor.")
    lectura_sola = formulario_sensores("sensores")
    if st.button("Evaluar", key="btn_modelo"):
        mostrar_resultado_modelo(lectura_sola, evaluar_sensores(lectura_sola))