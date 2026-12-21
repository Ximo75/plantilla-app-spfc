"""Asistente dentro de la aplicación: un LLM por API que usa las mismas herramientas que el MCP.

Funciona con cualquier proveedor compatible con la API de OpenAI. Se elige en .env:
  - OpenRouter gratis (por defecto): LLM_API_KEY=<su clave de openrouter.ai>, LLM_MODEL=openrouter/free
  - Modelo local con Ollama:         LLM_BASE_URL=http://host.docker.internal:11434/v1, LLM_MODEL=<modelo>
  - Otro de pago (DeepSeek, OpenAI…): su URL, su clave y su modelo.
"""
import json
import os

import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from .herramientas import CATALOGO, FUNCIONES

router = APIRouter()

SISTEMA = (
    "Eres el asistente de una aplicación de farmacia clínica hecha por un farmacéutico de la SPFC. "
    "Respondes en español, breve y con la fuente de cada dato. Usas las herramientas para leer la base de datos "
    "(primero listar_tablas y describir_tabla, luego consultar_sql) y las fuentes públicas. "
    "Los pacientes son inventados. Si no sabes algo, lo dices; no inventas dosis ni referencias. "
    "Toda decisión clínica la toma el profesional."
)


class Mensaje(BaseModel):
    role: str
    content: str


class Peticion(BaseModel):
    mensajes: list[Mensaje]


def _config():
    return (os.environ.get("LLM_BASE_URL", "https://openrouter.ai/api/v1").rstrip("/"),
            os.environ.get("LLM_API_KEY", ""), os.environ.get("LLM_MODEL", "openrouter/free"))


@router.get("/api/asistente/estado")
def estado():
    base, clave, modelo = _config()
    local = "openrouter.ai" not in base
    return {"configurado": bool(clave) or local, "modelo": modelo, "proveedor": base}


@router.post("/api/asistente")
def preguntar(p: Peticion):
    base, clave, modelo = _config()
    if not clave and "openrouter.ai" in base:
        raise HTTPException(503, "Falta LLM_API_KEY en el fichero .env (clave gratuita de openrouter.ai).")
    mensajes = [{"role": "system", "content": SISTEMA}] + [m.model_dump() for m in p.mensajes]
    usadas = []
    for _ in range(6):  # como mucho 6 rondas de herramientas
        r = httpx.post(f"{base}/chat/completions", timeout=120,
                       headers={"Authorization": f"Bearer {clave}"} if clave else {},
                       json={"model": modelo, "messages": mensajes, "tools": CATALOGO})
        if r.status_code != 200:
            raise HTTPException(502, f"El proveedor del modelo respondió {r.status_code}: {r.text[:300]}")
        msg = r.json()["choices"][0]["message"]
        llamadas = msg.get("tool_calls") or []
        if not llamadas:
            return {"respuesta": msg.get("content") or "", "herramientas": usadas, "modelo": r.json().get("model")}
        mensajes.append(msg)
        for ll in llamadas:
            nombre = ll["function"]["name"]
            try:
                args = json.loads(ll["function"].get("arguments") or "{}")
                resultado = FUNCIONES[nombre](**args)
            except Exception as e:  # el error vuelve al modelo para que lo corrija
                resultado = {"error": str(e)}
            usadas.append(nombre)
            mensajes.append({"role": "tool", "tool_call_id": ll["id"],
                             "content": json.dumps(resultado, ensure_ascii=False, default=str)[:12000]})
    return {"respuesta": "He llegado al máximo de consultas sin una respuesta final.", "herramientas": usadas}
