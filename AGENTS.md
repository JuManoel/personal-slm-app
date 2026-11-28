# AGENTS.md

Guía de arquitectura y verificación. Fuente: página **Arquitecture** de `docs/drawio/schema.drawio`, alineada con `docs/mermaid/backend-slice.md` y `docs/mermaid/frontend-slice.md`.

El árbol actual es un esqueleto (FastAPI mínimo y scaffold de Vite). El código nuevo sigue el layout de abajo. No reestructurar lo existente salvo que el cambio lo pida.

## Arquitectura

Frontend y backend se organizan por feature. Cada feature es el bloque del diagrama: tiene un puerto (`interface`), un adaptador (`provider`) y mappers entre capas. El composition root (`DI`) vive **fuera** de la feature: construye el `provider` e inyecta el puerto hacia adentro.

Las dependencias apuntan hacia el puerto. `routes` y `pages` no importan el `provider`.

Otras features siguen el mismo patrón que `users`, cada una en su carpeta.

## Backend

Python `>=3.13`, FastAPI. Cada feature vive bajo `backend/app/`. Users, por ejemplo, en `backend/app/users/`, con la arquitectura de sus endpoints:

```text
backend/app/users/
  routes → services → interface ← provider
  schemas → routes
  dtos → services
  models → interface
  mappers   # traducen entre capas; sin reglas de negocio
```

- `schemas` solo entran por `routes`. `dtos` solo por `services`. `models` solo por `interface`.
- `services` no importa FastAPI ni el `provider`. Depende del puerto.
- `DI` en `backend/app/di.py` construye el `provider` y lo inyecta en `routes`.
- Tipos compartidos entre features van en `backend/app/shared/` (ya existe `shared/domain/page.py`).

## Frontend

Vite SPA con React 19. `frontend/src/app/` no es App Router: no usar server components ni `next/*`.

Cada feature vive bajo `frontend/src/app/`. Users, por ejemplo, en `frontend/src/app/users/`, con todo lo de users:

```text
frontend/src/app/users/
  pages → components → hooks → services → interface ← provider
  dtos → services
  models → interface
  endpoints → provider
  httpClient → provider
  mappers
```

- `pages` y `components` no llaman al `provider` ni al cliente HTTP. Pasan por `hooks`.
- `endpoints` y el `httpClient` solo los usa el `provider`.
- `httpClient` compartido en `frontend/src/http/`. Cada feature declara sus `endpoints`.
- `services`, `interface`, `models` y `mappers` no importan React ni el cliente HTTP.
- Estado global con Zustand, leído y escrito desde `hooks` (`frontend/src/store/`).
- `DI` en `frontend/src/di/` cablea el `provider` hacia los `hooks`.
- Primitivos de shadcn siguen en `frontend/src/components/ui/`. La UI de una feature va en su carpeta `components/`.

## Herramientas

Dependencias y ejecución solo con el gestor de cada lado. No usar pip, poetry, npm ni yarn.

| Lado | Dónde | Cómo |
| --- | --- | --- |
| Backend | `backend/` | `uv add`, `uv sync --group dev`, `uv run …` |
| Frontend | `frontend/` | `pnpm add`, `pnpm install`, scripts de `package.json` |

Levantar la app: `make up`, `make up front` o `make up back`. Node `>=22`.

## CI

Después de cada cambio de código, correr el target del Makefile que cubra lo tocado. Es el mismo conjunto que `.github/workflows/ci.yml`.

- Solo frontend: `make ci front`
- Solo backend: `make ci back`
- Ambos, o si hay duda: `make ci`

Eso ejecuta:

- Frontend: `pnpm install --frozen-lockfile`, `pnpm lint`, `pnpm typecheck`, `pnpm test`, `pnpm build`
- Backend: `uv sync --group dev`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest --cov=app --cov-fail-under=70`
