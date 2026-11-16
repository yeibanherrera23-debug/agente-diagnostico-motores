"""Módulo 1 del agente: diagnóstico por síntomas con una base de reglas SI-ENTONCES.

Cada regla dice: SI el motor presenta TODOS estos síntomas, ENTONCES el sistema afectado es X,
la causa probable es Y y se recomienda revisar Z. Las reglas viven en data/reglas.csv.

Inferencia (encadenamiento hacia adelante):
1. Se disparan todas las reglas cuyos síntomas estén presentes en lo que reporta el usuario.
2. Cada regla disparada suma a su sistema un puntaje igual a su número de síntomas
   (una regla más específica pesa más que una general).
3. El sistema con mayor puntaje es el diagnóstico. Si hay empate, el diagnóstico es «indeterminado».
"""

import csv
from collections import defaultdict
from dataclasses import dataclass

from datos import CARPETA_DATOS

SISTEMAS = ["combustible", "lubricación", "enfriamiento"]

SINTOMAS_VALIDOS = [
    "humo negro",
    "humo blanco",
    "humo azul",
    "pérdida de potencia",
    "arranque difícil",
    "ralentí inestable",
    "consumo alto de combustible",
    "recalentamiento",
    "pérdida de refrigerante",
    "aceite en el refrigerante",
    "presión de aceite baja",
    "consumo de aceite",
    "aceite diluido con combustible",
    "aceite lechoso o espumoso",
    "ruido o golpeteo en el motor",
]


@dataclass
class Regla:
    id: str
    sintomas: frozenset
    sistema: str
    causa: str
    revisar: str


def separar_sintomas(texto: str) -> frozenset:
    """Convierte 'humo azul; consumo de aceite' en un conjunto de síntomas normalizados."""
    return frozenset(s.strip().lower() for s in texto.split(";") if s.strip())


def validar_sintomas(sintomas: frozenset, origen: str) -> None:
    desconocidos = sintomas - set(SINTOMAS_VALIDOS)
    if desconocidos:
        raise ValueError(f"{origen}: síntomas fuera del vocabulario: {sorted(desconocidos)}")


def cargar_reglas(ruta=CARPETA_DATOS / "reglas.csv") -> list[Regla]:
    """Lee la base de reglas y verifica que use el vocabulario y los sistemas definidos."""
    reglas = []
    with open(ruta, encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            sintomas = separar_sintomas(fila["sintomas"])
            validar_sintomas(sintomas, f"Regla {fila['regla']}")
            sistema = fila["sistema"].strip().lower()
            if sistema not in SISTEMAS:
                raise ValueError(f"Regla {fila['regla']}: sistema desconocido '{sistema}'")
            reglas.append(Regla(fila["regla"], sintomas, sistema, fila["causa"], fila["revisar"]))
    if not reglas:
        raise ValueError("La base de reglas está vacía")
    return reglas


def diagnosticar(sintomas_reportados, reglas: list[Regla]) -> dict:
    """Aplica las reglas a los síntomas reportados y devuelve el diagnóstico con su explicación."""
    presentes = frozenset(s.strip().lower() for s in sintomas_reportados)
    validar_sintomas(presentes, "Síntomas reportados")

    disparadas = [r for r in reglas if r.sintomas <= presentes]
    puntaje = defaultdict(int)
    for regla in disparadas:
        puntaje[regla.sistema] += len(regla.sintomas)

    ganadores = []
    if not puntaje:
        sistema = "sin diagnóstico"
    else:
        maximo = max(puntaje.values())
        ganadores = [s for s, p in puntaje.items() if p == maximo]
        sistema = ganadores[0] if len(ganadores) == 1 else "indeterminado"

    # Causas y revisiones agrupadas por sistema, ordenadas de mayor a menor puntaje
    por_sistema = {}
    for s in sorted(puntaje, key=puntaje.get, reverse=True):
        reglas_s = [r for r in disparadas if r.sistema == s]
        por_sistema[s] = {
            "puntaje": puntaje[s],
            "reglas": [r.id for r in reglas_s],
            "causas": list(dict.fromkeys(r.causa for r in reglas_s)),
            "revisar": list(dict.fromkeys(item for r in reglas_s for item in r.revisar.split("; "))),
        }

    return {
        "sistema": sistema,
        "sistemas_empatados": ganadores if sistema == "indeterminado" else [],
        "puntajes": dict(puntaje),
        "reglas_disparadas": [r.id for r in disparadas],
        "causas": [r.causa for r in disparadas if r.sistema == sistema],
        "revisar": [r.revisar for r in disparadas if r.sistema == sistema],
        "por_sistema": por_sistema,
    }
