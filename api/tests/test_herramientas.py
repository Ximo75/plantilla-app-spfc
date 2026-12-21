import pytest
from fastapi.testclient import TestClient

from app.herramientas import CATALOGO, FUNCIONES, consultar_sql, listar_tablas
from app.main import app


def test_catalogo_y_funciones_coinciden():
    assert {c["function"]["name"] for c in CATALOGO} == set(FUNCIONES)


def test_lista_las_tablas_con_recuento():
    with TestClient(app):  # crea las tablas
        nombres = {t["tabla"] for t in listar_tablas()}
    assert "calculos_clcr" in nombres


@pytest.mark.parametrize("sql", ["DELETE FROM calculos_clcr", "SELECT 1; DROP TABLE calculos_clcr",
                                 "UPDATE calculos_clcr SET edad = 1", "WITH x AS (DELETE FROM calculos_clcr RETURNING *) SELECT * FROM x"])
def test_consultar_sql_solo_lectura(sql):
    with pytest.raises(ValueError):
        consultar_sql(sql)


def test_consultar_sql_select():
    with TestClient(app):
        r = consultar_sql("SELECT count(*) AS n FROM calculos_clcr")
    assert r["n"] == 1 and isinstance(r["filas"][0]["n"], int) and r["recortado"] is False


def test_asistente_sin_clave_lo_dice(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "")
    monkeypatch.setenv("LLM_BASE_URL", "https://openrouter.ai/api/v1")
    with TestClient(app) as c:
        r = c.post("/api/asistente", json={"mensajes": [{"role": "user", "content": "hola"}]})
    assert r.status_code == 503 and "LLM_API_KEY" in r.json()["detail"]


def test_servidor_mcp_registra_todas_las_herramientas():
    import asyncio
    from app.mcp_servidor import mcp
    nombres = {t.name for t in asyncio.run(mcp.list_tools())}
    assert nombres == set(FUNCIONES)
