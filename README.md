# Mi aplicación SPFC

Plantilla del Taller de IA de la Sociedad Peruana de Farmacia Clínica (Lima, 2027).

- **El curso, con todos los prompts listos para copiar:** https://spfc-apps.github.io/taller-ia/
- **Galería de apps de la SPFC y foro de ayuda:** https://github.com/spfc-apps/galeria-apps

Docker + PostgreSQL + FastAPI + Vite/React, lista para trabajar con una IA de terminal y GitHub.

> Ejemplo docente con pacientes inventados. No validado para uso clínico.

## Arrancar

| Dónde | Cómo |
|---|---|
| En la nube (cualquier portátil) | En GitHub: botón **Code → Codespaces → Create codespace on main**. En unos 5 minutos arranca sola. Si VS Code pregunta si confía en la carpeta, pulse «Confiar». |
| En su portátil (16 GB de RAM o más, Docker Desktop) | `docker compose up -d` |

- Pantalla: http://localhost:5173 (en Codespaces se abre sola, pestaña «Puertos»).
- API y su documentación: http://localhost:8000/docs

## Trabajar con la IA

Abra la terminal en esta carpeta y escriba `opencode` (gratis) o `claude` (plan de pago).
La IA lee `AGENTS.md`: ahí están las normas (datos inventados, ciclo issue → rama → PR → merge, pruebas, navegador).

## Pruebas

```
docker compose exec -T api pytest -q
docker compose exec -T web npm test
```

GitHub las ejecuta solas en cada pull request (pestaña **Actions**).
