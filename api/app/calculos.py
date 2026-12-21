"""Cálculos puros, sin base de datos: aquí se prueban con pytest.

Ejemplo docente. No validado para uso clínico.
"""


def cockcroft_gault(edad: int, peso_kg: float, creatinina_mg_dl: float, sexo: str) -> float:
    """Aclaramiento de creatinina estimado (mL/min) por Cockcroft-Gault.

    ClCr = (140 - edad) x peso / (72 x creatinina), x 0,85 si es mujer.
    """
    if edad <= 0 or peso_kg <= 0 or creatinina_mg_dl <= 0:
        raise ValueError("edad, peso y creatinina deben ser mayores que cero")
    if sexo not in ("H", "M"):
        raise ValueError("sexo debe ser 'H' (hombre) o 'M' (mujer)")
    clcr = (140 - edad) * peso_kg / (72 * creatinina_mg_dl)
    if sexo == "M":
        clcr *= 0.85
    return round(clcr, 1)
