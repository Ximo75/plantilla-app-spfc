"""Conexión a PostgreSQL y creación de tablas al arrancar."""
import os

import psycopg
from psycopg.rows import dict_row

DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://app:app_local@localhost:5432/app")


def conectar():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def crear_tablas() -> None:
    with conectar() as con:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS calculos_clcr (
                id SERIAL PRIMARY KEY,
                paciente TEXT NOT NULL,          -- siempre un nombre inventado
                edad INTEGER NOT NULL,
                peso_kg NUMERIC NOT NULL,
                creatinina_mg_dl NUMERIC NOT NULL,
                sexo CHAR(1) NOT NULL,
                clcr_ml_min NUMERIC NOT NULL,
                creado_en TIMESTAMPTZ NOT NULL DEFAULT now()
            )
            """
        )
