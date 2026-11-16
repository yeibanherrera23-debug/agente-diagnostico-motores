"""Evaluación del módulo 1 con los 20 casos de prueba tomados de la bibliografía.

Uso: python src/evaluar_reglas.py
Lee data/reglas.csv y data/casos_prueba_reglas.csv; genera experiments/reglas_resultados.csv.
Umbral de éxito de la propuesta: al menos 16 de 20 casos con el sistema correcto (80 %).
"""

import csv

import pandas as pd

from datos import CARPETA_DATOS, CARPETA_EXPERIMENTOS
from reglas import cargar_reglas, diagnosticar, separar_sintomas, validar_sintomas

UMBRAL = 0.80


def cargar_casos() -> list[dict]:
    with open(CARPETA_DATOS / "casos_prueba_reglas.csv", encoding="utf-8") as f:
        casos = list(csv.DictReader(f))
    for caso in casos:
        validar_sintomas(separar_sintomas(caso["sintomas"]), f"Caso {caso['caso']}")
    return casos


def main() -> None:
    reglas = cargar_reglas()
    casos = cargar_casos()

    filas = []
    for caso in casos:
        resultado = diagnosticar(separar_sintomas(caso["sintomas"]), reglas)
        filas.append({
            "caso": int(caso["caso"]),
            "sintomas": caso["sintomas"],
            "dificultad": caso["dificultad"],
            "sistema_esperado": caso["sistema_esperado"],
            "sistema_agente": resultado["sistema"],
            "acierto": resultado["sistema"] == caso["sistema_esperado"],
            "reglas_disparadas": ", ".join(resultado["reglas_disparadas"]),
        })
    tabla = pd.DataFrame(filas)

    CARPETA_EXPERIMENTOS.mkdir(exist_ok=True)
    tabla.to_csv(CARPETA_EXPERIMENTOS / "reglas_resultados.csv", index=False)

    aciertos = int(tabla["acierto"].sum())
    total = len(tabla)
    print(f"Reglas en la base: {len(reglas)}")
    print(f"Aciertos: {aciertos} de {total} ({aciertos / total:.0%}) — umbral {UMBRAL:.0%}: "
          f"{'cumple' if aciertos / total >= UMBRAL else 'no cumple'}")
    print("\nAciertos por sistema esperado:")
    print(tabla.groupby("sistema_esperado")["acierto"].agg(["sum", "count"]).to_string())
    print("\nAciertos por dificultad:")
    print(tabla.groupby("dificultad")["acierto"].agg(["sum", "count"]).to_string())
    fallos = tabla[~tabla["acierto"]]
    if len(fallos):
        print("\nCasos fallados:")
        print(fallos[["caso", "sintomas", "sistema_esperado", "sistema_agente", "reglas_disparadas"]].to_string(index=False))


if __name__ == "__main__":
    main()
