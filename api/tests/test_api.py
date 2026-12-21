"""Pruebas contra la API con la base de datos real del docker compose."""
from fastapi.testclient import TestClient

from app.main import app


def test_salud_y_calculo_guardado():
    with TestClient(app) as cliente:
        assert cliente.get("/api/salud").json()["estado"] == "ok"
        r = cliente.post("/api/clcr", json={"paciente": "Paciente inventado A", "edad": 60,
                                             "peso_kg": 70, "creatinina_mg_dl": 1.0, "sexo": "H"})
        assert r.status_code == 200
        assert float(r.json()["clcr_ml_min"]) == 77.8
        assert any(f["paciente"] == "Paciente inventado A" for f in cliente.get("/api/clcr").json())


def test_rechaza_sexo_invalido():
    with TestClient(app) as cliente:
        r = cliente.post("/api/clcr", json={"paciente": "X", "edad": 60, "peso_kg": 70,
                                             "creatinina_mg_dl": 1.0, "sexo": "Z"})
        assert r.status_code == 422
