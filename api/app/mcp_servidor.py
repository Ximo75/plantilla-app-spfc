"""Servidor MCP de la aplicación: su IA de terminal (OpenCode, Claude Code…) lee TODAS sus tablas
y consulta las APIs públicas de medicamentos.

Arranca por stdio dentro del contenedor de la API:
    docker compose exec -T api python -m app.mcp_servidor
(ya está configurado en opencode.json y .mcp.json con el nombre «mi_app»).
Usa el SDK oficial de Python, versión 2 (MCPServer; en la versión 1 se llamaba FastMCP).
"""
from mcp.server.mcpserver import MCPServer

from .herramientas import CATALOGO, FUNCIONES

mcp = MCPServer("mi_app", instructions="Base de datos de una aplicación de farmacia clínica con pacientes inventados.")

for item in CATALOGO:  # mismas herramientas y descripciones que el asistente de la aplicación
    f = item["function"]
    mcp.tool(name=f["name"], description=f["description"])(FUNCIONES[f["name"]])

if __name__ == "__main__":
    mcp.run()
