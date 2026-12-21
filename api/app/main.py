"""API de la aplicación. Documentación automática en http://localhost:8000/docs"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .asistente import router as router_asistente
from .calculos import cockcroft_gault
from .db import conectar, crear_tablas


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    crear_tablas()
    yield


app = FastAPI(title="Mi aplicación SPFC", lifespan=ciclo_de_vida)
app.include_router(router_asistente)


class EntradaClCr(BaseModel):
    paciente: str = Field(min_length=1, description="Nombre inventado, nunca uno real")
    edad: int = Field(gt=0, lt=120)
    peso_kg: float = Field(gt=0, lt=400)
    creatinina_mg_dl: float = Field(gt=0, lt=30)
    sexo: str = Field(pattern="^[HM]$")


@app.get("/api/salud")
def salud():
    with conectar() as con:
        con.execute("SELECT 1")
    return {"estado": "ok", "base_de_datos": "ok"}


@app.post("/api/clcr")
def calcular_y_guardar(e: EntradaClCr):
    try:
        clcr = cockcroft_gault(e.edad, e.peso_kg, e.creatinina_mg_dl, e.sexo)
    except ValueError as err:
        raise HTTPException(status_code=422, detail=str(err))
    with conectar() as con:
        fila = con.execute(
            """INSERT INTO calculos_clcr (paciente, edad, peso_kg, creatinina_mg_dl, sexo, clcr_ml_min)
               VALUES (%s, %s, %s, %s, %s, %s) RETURNING *""",
            (e.paciente, e.edad, e.peso_kg, e.creatinina_mg_dl, e.sexo, clcr),
        ).fetchone()
    return fila


@app.get("/api/clcr")
def listar():
    with conectar() as con:
        return con.execute("SELECT * FROM calculos_clcr ORDER BY creado_en DESC LIMIT 100").fetchall()
