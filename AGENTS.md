# Normas para la IA que trabaja en este repositorio

Lo leen OpenCode, Codex y Copilot (AGENTS.md) y Claude Code (CLAUDE.md, que lo incluye).
Quien manda es la persona: usted propone, ella decide. Hable siempre en español y con palabras sencillas:
la persona es farmacéutica, no programadora.

## La aplicación

- Stack: Docker Compose con tres servicios: `db` (PostgreSQL 16), `api` (FastAPI, Python 3.12) y `web` (Vite + React 18, JSX).
- Arrancar: `docker compose up -d`. Ver: pantalla en http://localhost:5173, API en http://localhost:8000/docs.
- Tras cambiar dependencias: `docker compose up -d --build`.
- **Nunca** `docker compose down -v` (borra la base de datos) sin que la persona lo pida con esas palabras.
- La pantalla llama a `/api/...` en el mismo origen; Vite lo pasa a la API. Nunca `http://localhost:8000` en el código de la pantalla.
- Tablas: se crean en `api/app/db.py` con `CREATE TABLE IF NOT EXISTS`. Para cambiar una tabla existente, `ALTER TABLE ... ADD COLUMN IF NOT EXISTS`.

## Datos y secretos (innegociable)

- **Sólo pacientes inventados.** Nunca nombres, DNI, historias clínicas ni datos reales, ni en código, ni en pruebas, ni en la conversación. Si la persona pega datos reales, pare y avísela.
- Las claves y contraseñas van en `.env` (está en `.gitignore`) y nunca en el código ni en la conversación. Las variables nuevas se añaden a `.env.example` sin valor.
- La persona escribe sus contraseñas y códigos ella misma; usted nunca los teclea.
- Ley 29733 (datos personales) y Ley 31814 (IA): toda decisión clínica la toma un profesional. La pantalla dice «Ejemplo docente. No validado para uso clínico» mientras no se valide.

## Cómo se trabaja con GitHub (siempre igual)

Cada cambio, por pequeño que sea, sigue este ciclo. Use `gh` (GitHub CLI):

1. **Issue**: `gh issue create --title "..." --body "..."` con qué se quiere y cómo se sabrá que está hecho.
2. **Rama**: `git switch main && git pull && git switch -c tipo/NN-descripcion-corta` (tipo: `feat`, `fix`, `docs`).
3. **Cambio + prueba**: escriba o actualice la prueba primero, luego el código.
4. **Comprobar** (las tres cosas, en este orden):
   - pruebas: `docker compose exec -T api pytest -q` y `docker compose run --rm web npm test`;
   - que la API responde: `curl -s http://localhost:8000/api/salud`;
   - **que la pantalla funciona**: abra http://localhost:5173 con la herramienta de navegador (MCP `navegador`), haga lo que haría la persona y mire el resultado. Si no tiene navegador, dígalo: no dé por probado lo que no ha visto.
5. **Commit** en español, estilo Conventional Commits: `feat(clcr): el cálculo se guarda con la fecha`. Añada ficheros por su nombre (`git add ruta`), nunca `git add -A` ni `git add .`.
6. **Pull request**: `git push -u origin HEAD` y `gh pr create --fill --body "...\n\nCloses #NN"`. El cuerpo dice qué cambia, cómo se probó y qué NO se probó, y termina en `Closes #NN`.
7. **Esperar las pruebas de GitHub**: `gh pr checks --watch`. Si fallan, se arreglan en la misma rama.
8. **Merge** cuando estén en verde y la persona esté de acuerdo: `gh pr merge --squash --delete-branch`, y `git switch main && git pull`.
9. Diga a la persona en dos líneas qué ha cambiado y cómo verlo.

Nunca `git push` directo a `main`. Nunca `--force`.

## Cómo explicar

- Antes de un cambio grande, un plan de 3-5 líneas y espere el «sí».
- Si algo falla, diga qué falló, por qué cree que falló y qué va a probar. No repita lo mismo más de dos veces: pregunte.
- Una cifra clínica (dosis, fórmula, rango) lleva su fuente. Si no la tiene, dígalo: no la invente.
