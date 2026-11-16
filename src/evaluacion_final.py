"""Paso 7: evaluación final en el conjunto de prueba, análisis de errores y desempeño por subgrupos.

Uso: python src/evaluacion_final.py   (requiere haber ejecutado antes src/modelos.py)

1. Entrena los cuatro modelos con el conjunto de entrenamiento.
2. Elige el umbral de decisión de cada modelo en el conjunto de VALIDACIÓN: el que maximiza
   F1-macro con recall de la clase defectuosa >= 0,70 (umbral de la propuesta).
3. Evalúa una sola vez en el conjunto de PRUEBA.
4. Mide F1-macro por terciles de RPM y guarda los errores del mejor modelo para su análisis.
"""

import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (ConfusionMatrixDisplay, RocCurveDisplay, accuracy_score, f1_score,
                             precision_score, recall_score, roc_auc_score)

from datos import CARPETA_EXPERIMENTOS, VARIABLES, cargar_particion
from lineas_base import modelos_base
from modelos import mejores_modelos

RECALL_MINIMO = 0.70
UMBRALES_PROPUESTA = {"f1_macro": 0.60, "mejora_f1_sobre_linea_base": 0.05, "auc": 0.65,
                      "recall_defectuoso": 0.70, "brecha_subgrupos": 0.10}
CARPETA = CARPETA_EXPERIMENTOS / "evaluacion_final"


def elegir_umbral(probabilidad, y) -> float:
    """Umbral que maximiza F1-macro con recall de la clase defectuosa >= RECALL_MINIMO."""
    mejor_umbral, mejor_f1 = 0.5, -1.0
    for umbral in np.round(np.arange(0.30, 0.71, 0.01), 2):
        prediccion = (probabilidad >= umbral).astype(int)
        if recall_score(y, prediccion) < RECALL_MINIMO:
            continue
        f1 = f1_score(y, prediccion, average="macro")
        if f1 > mejor_f1:
            mejor_umbral, mejor_f1 = float(umbral), f1
    return mejor_umbral


def metricas(y, prediccion, probabilidad) -> dict:
    return {
        "f1_macro": round(f1_score(y, prediccion, average="macro"), 4),
        "auc": round(roc_auc_score(y, probabilidad), 4),
        "recall_defectuoso": round(recall_score(y, prediccion), 4),
        "precision_defectuoso": round(precision_score(y, prediccion, zero_division=0), 4),
        "exactitud": round(accuracy_score(y, prediccion), 4),
    }


def terciles_rpm(rpm_entrenamiento, rpm):
    """Asigna terciles de RPM con cortes calculados solo en entrenamiento."""
    cortes = np.quantile(rpm_entrenamiento, [1 / 3, 2 / 3])
    return pd.cut(rpm, [-np.inf, cortes[0], cortes[1], np.inf], labels=["bajas", "medias", "altas"])


def tipo_error(fila, umbral) -> str:
    if fila["real"] == 1:
        base = "Falso negativo"
        confianza = "alta confianza" if fila["probabilidad"] < umbral - 0.20 else "cerca del umbral"
    else:
        base = "Falso positivo"
        confianza = "alta confianza" if fila["probabilidad"] >= umbral + 0.20 else "cerca del umbral"
    return f"{base} ({confianza})"


def marcar_atipicos(fila) -> str:
    marcas = []
    for var in ["presion_aceite", "presion_combustible", "presion_refrigerante"]:
        if fila[var] <= 0.05:
            marcas.append(f"{var} casi nula")
    if fila["temp_refrigerante"] > 100:
        marcas.append("temp_refrigerante > 100 °C")
    return "; ".join(marcas)


def main() -> None:
    X_ent, y_ent = cargar_particion("entrenamiento")
    X_val, y_val = cargar_particion("validacion")
    X_pru, y_pru = cargar_particion("prueba")
    CARPETA.mkdir(parents=True, exist_ok=True)

    modelos = {**modelos_base(), **mejores_modelos()}
    filas, probabilidades, umbrales = [], {}, {}
    for nombre, modelo in modelos.items():
        modelo.fit(X_ent, y_ent)
        umbral = 0.5 if nombre == "Clase predominante" else elegir_umbral(modelo.predict_proba(X_val)[:, 1], y_val)
        probabilidad = modelo.predict_proba(X_pru)[:, 1]
        prediccion = (probabilidad >= umbral).astype(int)
        probabilidades[nombre], umbrales[nombre] = probabilidad, umbral
        filas.append({"modelo": nombre, "umbral": umbral, **metricas(y_pru, prediccion, probabilidad)})
    tabla = pd.DataFrame(filas)
    tabla.to_csv(CARPETA / "metricas_prueba.csv", index=False)
    print("Conjunto de prueba (evaluación única):")
    print(tabla.to_string(index=False))

    mejor = "Random Forest"
    umbral = umbrales[mejor]
    pred_mejor = (probabilidades[mejor] >= umbral).astype(int)

    # Subgrupos por terciles de RPM
    tercil = terciles_rpm(X_ent["rpm"], X_pru["rpm"])
    sub = []
    for grupo in ["bajas", "medias", "altas"]:
        m = (tercil == grupo).to_numpy()
        sub.append({"tercil_rpm": grupo, "registros": int(m.sum()),
                    "porcentaje_defectuoso": round(y_pru[m].mean() * 100, 1),
                    "f1_macro": round(f1_score(y_pru[m], pred_mejor[m], average="macro"), 4),
                    "recall_defectuoso": round(recall_score(y_pru[m], pred_mejor[m]), 4)})
    subgrupos = pd.DataFrame(sub)
    subgrupos.to_csv(CARPETA / "subgrupos_rpm.csv", index=False)
    brecha = round(subgrupos["f1_macro"].max() - subgrupos["f1_macro"].min(), 4)
    print(f"\nF1-macro por terciles de RPM ({mejor}), brecha = {brecha}:")
    print(subgrupos.to_string(index=False))

    # Comparación con los umbrales de la propuesta
    fila_mejor = tabla.set_index("modelo").loc[mejor]
    mejor_base = tabla.set_index("modelo").loc[["Clase predominante", "Regresión logística"], "f1_macro"].max()
    cumplimiento = pd.DataFrame([
        {"criterio": "F1-macro >= 0,60", "valor": fila_mejor["f1_macro"], "cumple": fila_mejor["f1_macro"] >= 0.60},
        {"criterio": "Mejora de F1-macro >= 0,05 sobre la mejor línea base",
         "valor": round(fila_mejor["f1_macro"] - mejor_base, 4), "cumple": fila_mejor["f1_macro"] - mejor_base >= 0.05},
        {"criterio": "AUC-ROC >= 0,65", "valor": fila_mejor["auc"], "cumple": fila_mejor["auc"] >= 0.65},
        {"criterio": "Recall defectuoso >= 0,70", "valor": fila_mejor["recall_defectuoso"],
         "cumple": fila_mejor["recall_defectuoso"] >= 0.70},
        {"criterio": "Brecha de F1-macro entre terciles de RPM <= 0,10", "valor": brecha, "cumple": brecha <= 0.10},
    ])
    cumplimiento.to_csv(CARPETA / "cumplimiento_umbrales.csv", index=False)
    print(f"\nUmbrales de la propuesta ({mejor}):")
    print(cumplimiento.to_string(index=False))

    # Errores del mejor modelo
    errores = X_pru.copy()
    errores["real"], errores["prediccion"] = y_pru.to_numpy(), pred_mejor
    errores["probabilidad"] = probabilidades[mejor].round(3)
    errores["tercil_rpm"] = tercil.astype(str).to_numpy()
    errores = errores[errores["real"] != errores["prediccion"]].copy()
    errores["tipo_error"] = errores.apply(tipo_error, axis=1, umbral=umbral)
    errores["valores_atipicos"] = errores.apply(marcar_atipicos, axis=1)
    errores.to_csv(CARPETA / "errores_prueba.csv", index_label="indice_original")
    print(f"\nErrores de {mejor}: {len(errores)} de {len(y_pru)}")
    print(errores.groupby(["tipo_error", "tercil_rpm"]).size().unstack(fill_value=0).to_string())

    # Muestra de errores para el análisis: los más confiados de cada tipo y los atípicos
    muestra = pd.concat([
        errores[errores["valores_atipicos"] != ""],
        errores[errores["real"] == 1].nsmallest(5, "probabilidad"),
        errores[errores["real"] == 0].nlargest(5, "probabilidad"),
        errores[errores["tipo_error"].str.contains("cerca")].sample(4, random_state=42),
    ]).drop_duplicates()
    muestra.to_csv(CARPETA / "errores_para_analisis.csv", index_label="indice_original")

    # Gráficas
    fig, ax = plt.subplots(figsize=(4.5, 4))
    ConfusionMatrixDisplay.from_predictions(y_pru, pred_mejor, display_labels=["Normal", "Defectuoso"],
                                            cmap="Blues", ax=ax, colorbar=False)
    ax.set_title(f"{mejor} — prueba (umbral {umbral})")
    fig.tight_layout()
    fig.savefig(CARPETA / "matriz_confusion.png", dpi=150)

    fig, ax = plt.subplots(figsize=(5, 4.5))
    for nombre in ["Regresión logística", "Árbol de decisión", "Random Forest"]:
        RocCurveDisplay.from_predictions(y_pru, probabilidades[nombre], name=nombre, ax=ax)
    ax.plot([0, 1], [0, 1], "--", color="gray", label="Azar")
    ax.set_title("Curvas ROC — conjunto de prueba")
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(CARPETA / "curvas_roc.png", dpi=150)

    importancias = pd.Series(modelos[mejor].feature_importances_, index=VARIABLES).sort_values()
    importancias.round(4).to_csv(CARPETA / "importancia_variables.csv", header=["importancia"])
    fig, ax = plt.subplots(figsize=(5.5, 3.5))
    importancias.plot.barh(ax=ax, color="#4C72B0")
    ax.set_title(f"Importancia de variables — {mejor}")
    ax.set_xlabel("Importancia (reducción media de impureza)")
    fig.tight_layout()
    fig.savefig(CARPETA / "importancia_variables.png", dpi=150)

    with open(CARPETA / "umbrales_decision.json", "w", encoding="utf-8") as f:
        json.dump(umbrales, f, indent=2, ensure_ascii=False)
    print(f"\nResultados guardados en {CARPETA}")


if __name__ == "__main__":
    main()
