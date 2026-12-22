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


def test_solo_tablas_si_no_se_piden_fuentes():
    from app.asistente import herramientas_para
    nombres = {c["function"]["name"] for c in herramientas_para("¿Cuántos pacientes tienen el ClCr bajo 30?")}
    assert nombres == {"listar_tablas", "describir_tabla", "consultar_sql"}


def test_todas_si_se_pide_una_fuente():
    from app.asistente import herramientas_para
    assert len(herramientas_para("Busca en PubMed artículos de vancomicina")) == len(FUNCIONES)
    assert len(herramientas_para("reacciones adversas de vancomycin")) == len(FUNCIONES)


def test_sinonimos_de_fuentes_activan_el_catalogo_completo():
    from app.asistente import herramientas_para
    for q in ["¿Qué RAM se han descrito con amiodarona?", "efectos secundarios de metformina",
              "¿Qué dice el prospecto del ibuprofeno?", "busca literatura sobre vancomicina AUC",
              "ensayos en curso con tafenoquina", "¿hay un metanálisis de primaquina?"]:
        assert len(herramientas_para(q)) == len(FUNCIONES), q


def test_ram_no_se_confunde_con_otras_palabras():
    from app.asistente import herramientas_para
    nombres = {c["function"]["name"] for c in herramientas_para("¿Cuántos registros hay en la tabla programa?")}
    assert nombres == {"listar_tablas", "describir_tabla", "consultar_sql"}
