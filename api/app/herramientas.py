"""Herramientas que comparten el servidor MCP y el asistente de la aplicación.

Una sola definición: el MCP (para su IA de terminal) y el asistente (dentro de la app)
llaman a las mismas funciones. Si añade una tabla, las herramientas la ven sin tocar nada.
"""
import re

from . import fuentes
from .db import conectar

MAX_FILAS = 200
_SOLO_LECTURA = re.compile(r"^\s*(select|with)\b", re.IGNORECASE)
_PROHIBIDO = re.compile(r"\b(insert|update|delete|drop|alter|truncate|create|grant|revoke|copy)\b", re.IGNORECASE)


def listar_tablas() -> list[dict]:
    """Todas las tablas de la base de datos con su número de filas (recuento exacto)."""
    with conectar() as con:
        tablas = con.execute(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = 'public' AND table_type = 'BASE TABLE' ORDER BY table_name"
        ).fetchall()
        return [{"tabla": t["table_name"],
                 "filas": con.execute(f'SELECT count(*) AS n FROM "{t["table_name"]}"').fetchone()["n"]}
                for t in tablas]


def describir_tabla(tabla: str) -> list[dict]:
    """Columnas de una tabla: nombre, tipo y si admite vacío."""
    with conectar() as con:
        return con.execute(
            "SELECT column_name AS columna, data_type AS tipo, is_nullable = 'YES' AS admite_vacio "
            "FROM information_schema.columns WHERE table_schema = 'public' AND table_name = %s "
            "ORDER BY ordinal_position", (tabla,)
        ).fetchall()


def consultar_sql(sql: str) -> dict:
    """Ejecuta una consulta SELECT en modo SÓLO LECTURA (máximo 200 filas, 5 s)."""
    if not _SOLO_LECTURA.match(sql) or _PROHIBIDO.search(sql) or ";" in sql.strip().rstrip(";"):
        raise ValueError("Sólo se admite una consulta SELECT (o WITH ... SELECT).")
    with conectar() as con:
        con.execute("SET TRANSACTION READ ONLY")
        con.execute("SET LOCAL statement_timeout = '5s'")
        filas = con.execute(sql.strip().rstrip(";")).fetchmany(MAX_FILAS + 1)
    recortado = len(filas) > MAX_FILAS
    return {"filas": filas[:MAX_FILAS], "n": min(len(filas), MAX_FILAS), "recortado": recortado}


# Catálogo para el asistente (formato «tools» de la API de OpenAI, que entienden OpenRouter, Ollama y casi todos).
def _f(nombre, descripcion, props=None, requeridos=None):
    return {"type": "function", "function": {"name": nombre, "description": descripcion,
            "parameters": {"type": "object", "properties": props or {}, "required": requeridos or []}}}


_TXT = {"type": "string"}
CATALOGO = [
    _f("listar_tablas", listar_tablas.__doc__),
    _f("describir_tabla", describir_tabla.__doc__, {"tabla": _TXT}, ["tabla"]),
    _f("consultar_sql", consultar_sql.__doc__ + " Dialecto PostgreSQL.", {"sql": _TXT}, ["sql"]),
    _f("buscar_pubmed", "Busca artículos en PubMed (consulta en inglés).", {"consulta": _TXT}, ["consulta"]),
    _f("ficha_openfda", "Ficha técnica de EE. UU. de un principio activo (nombre genérico en inglés).",
       {"principio_activo": _TXT}, ["principio_activo"]),
    _f("efectos_adversos_openfda", "Reacciones adversas más notificadas en FAERS para un principio activo.",
       {"principio_activo": _TXT}, ["principio_activo"]),
    _f("buscar_ensayos", "Ensayos clínicos en ClinicalTrials.gov.",
       {"condicion": _TXT, "intervencion": _TXT}, ["condicion"]),
    _f("rxnorm", "Identificador RxNorm (RxCUI) de un medicamento.", {"nombre": _TXT}, ["nombre"]),
]

FUNCIONES = {
    "listar_tablas": listar_tablas, "describir_tabla": describir_tabla, "consultar_sql": consultar_sql,
    "buscar_pubmed": fuentes.buscar_pubmed, "ficha_openfda": fuentes.ficha_openfda,
    "efectos_adversos_openfda": fuentes.efectos_adversos_openfda, "buscar_ensayos": fuentes.buscar_ensayos,
    "rxnorm": fuentes.rxnorm,
}
