"""Paso 6: árbol de decisión y Random Forest con ajuste de hiperparámetros.

Uso: python src/modelos.py   (requiere haber ejecutado antes src/particion.py)
Busca los mejores hiperparámetros con validación cruzada estratificada de 5 pliegues sobre
el conjunto de entrenamiento (métrica de selección: F1-macro), compara con las líneas base y
guarda experiments/comparacion_modelos_cv.csv y experiments/mejores_hiperparametros.json.
El conjunto de prueba no se usa en este paso.
"""

import json

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_validate
from sklearn.tree import DecisionTreeClassifier

from datos import CARPETA_EXPERIMENTOS, SEMILLA, cargar_particion
from lineas_base import METRICAS, modelos_base

REJILLAS = {
    "Árbol de decisión": (
        DecisionTreeClassifier(random_state=SEMILLA),
        {
            "max_depth": [3, 4, 5, 6, 8, 10, None],
            "min_samples_leaf": [1, 10, 20, 50, 100],
            "class_weight": [None, "balanced"],
        },
    ),
    "Random Forest": (
        RandomForestClassifier(random_state=SEMILLA, n_jobs=-1),
        {
            "n_estimators": [200, 400],
            "max_depth": [6, 10, None],
            "min_samples_leaf": [5, 20, 50],
            "class_weight": [None, "balanced"],
        },
    ),
}


def validacion_cruzada():
    return StratifiedKFold(n_splits=5, shuffle=True, random_state=SEMILLA)


def ajustar_hiperparametros(X, y) -> dict:
    """GridSearchCV por modelo; devuelve el mejor estimador y sus hiperparámetros."""
    resultados = {}
    for nombre, (modelo, rejilla) in REJILLAS.items():
        busqueda = GridSearchCV(modelo, rejilla, scoring="f1_macro", cv=validacion_cruzada(), n_jobs=-1)
        busqueda.fit(X, y)
        resultados[nombre] = {
            "estimador": busqueda.best_estimator_,
            "hiperparametros": busqueda.best_params_,
            "combinaciones_probadas": len(busqueda.cv_results_["params"]),
        }
        print(f"{nombre}: {len(busqueda.cv_results_['params'])} combinaciones, mejor {busqueda.best_params_}")
    return resultados


def mejores_modelos() -> dict:
    """Árbol y Random Forest con los hiperparámetros guardados por este script."""
    with open(CARPETA_EXPERIMENTOS / "mejores_hiperparametros.json", encoding="utf-8") as f:
        guardados = json.load(f)
    modelos = {}
    for nombre, (modelo, _) in REJILLAS.items():
        modelos[nombre] = modelo.set_params(**guardados[nombre])
    return modelos


def comparar(modelos: dict, X, y) -> pd.DataFrame:
    filas = []
    for nombre, modelo in modelos.items():
        r = cross_validate(modelo, X, y, cv=validacion_cruzada(), scoring=METRICAS)
        fila = {"modelo": nombre}
        for metrica in METRICAS:
            fila[f"{metrica}_media"] = round(r[f"test_{metrica}"].mean(), 4)
            fila[f"{metrica}_desv"] = round(r[f"test_{metrica}"].std(), 4)
        filas.append(fila)
    return pd.DataFrame(filas)


def main() -> None:
    X, y = cargar_particion("entrenamiento")
    CARPETA_EXPERIMENTOS.mkdir(exist_ok=True)

    ajustados = ajustar_hiperparametros(X, y)
    with open(CARPETA_EXPERIMENTOS / "mejores_hiperparametros.json", "w", encoding="utf-8") as f:
        json.dump({n: r["hiperparametros"] for n, r in ajustados.items()}, f, indent=2, ensure_ascii=False)

    todos = {**modelos_base(), **{n: r["estimador"] for n, r in ajustados.items()}}
    tabla = comparar(todos, X, y)
    tabla.to_csv(CARPETA_EXPERIMENTOS / "comparacion_modelos_cv.csv", index=False)
    print("\nComparación con validación cruzada (5 pliegues, entrenamiento):")
    print(tabla[["modelo", "f1_macro_media", "f1_macro_desv", "auc_media",
                 "recall_defectuoso_media", "exactitud_media"]].to_string(index=False))


if __name__ == "__main__":
    main()
