# AGENTS.md

Guía de arquitectura, stack y verificación. Desarrolla el principio I y la sección de stack de `.specify/memory/constitution.md`. Es vinculante: la constitución no repite este detalle.

Fuente del dibujo: página **Arquitecture** de `docs/drawio/schema.drawio`, alineada con `docs/mermaid/backend-slice.md` y `docs/mermaid/frontend-slice.md`.

El código nuevo sigue el layout de abajo. Cada caja del slice es una carpeta. Dentro, cada servicio es su propio módulo. No se acumulan los servicios de una capa en un solo archivo ni se dejan las capas como archivos sueltos en la raíz de la feature. Una capa que la feature no usa no se crea vacía.

## Arquitectura

Frontend y backend se organizan por feature. Cada feature es el bloque del diagrama: tiene un puerto (`interface`), un adaptador (`provider`) y mappers entre capas. El composition root (`DI`) vive **fuera** de la feature: construye el `provider` e inyecta el puerto hacia adentro.

Las dependencias apuntan hacia el puerto. `routes` y `pages` no importan el `provider`. Esa dirección es obligatoria. Las capas y los mappers se crean cuando hay una frontera real; una pantalla sin esa frontera no necesita abstracciones vacías.

Otras features siguen el mismo patrón que `users`, cada una en su carpeta.

## Backend

Python `>=3.13`, FastAPI. Cada feature vive bajo `backend/app/`. Users, por ejemplo, en `backend/app/users/`. El servicio de cuentas es el módulo `account` de cada capa:

```text
backend/app/users/
  routes/account.py → services/account.py → interface/account.py ← provider/account.py
  schemas/account.py → routes
  dtos/account.py → services
  models/account.py → interface
  mappers/account.py   # traducen entre capas; sin reglas de negocio
```

- `schemas` solo entran por `routes`. `dtos` solo por `services`. `models` solo por `interface`.
- Los mappers traducen entre capas y no contienen reglas de negocio. Cuando el directorio existe, también parte un módulo por servicio.
- `services` no importa FastAPI ni el `provider`. Depende del puerto.
- `DI` en `backend/app/di.py` construye el `provider` y lo inyecta en `routes`.
- Tipos compartidos entre features van en `backend/app/shared/` (ya existe `shared/domain/page.py`).

## Frontend

Vite SPA con React 19. `frontend/src/app/` no es App Router: no usar server components ni `next/*`.

Cada feature vive bajo `frontend/src/app/`. Users, por ejemplo, en `frontend/src/app/users/`. El servicio de acceso es el módulo `access` de cada capa:

```text
frontend/src/app/users/
  pages → components → hooks → services/accessService.ts → interface/access.ts ← provider/access.ts
  dtos/access.ts → services
  models/access.ts → interface
  mappers/access.ts
```

- `pages` y `components` no llaman al `provider` ni al cliente HTTP. Pasan por `hooks`.
- El catálogo de direcciones vive en `frontend/src/http/endpoints.ts`, fuera de la feature. Es un solo objeto TypeScript. La clave de primer nivel es la feature. Debajo se anida por recurso o acción, sin tope de profundidad, hasta la hoja.
- La hoja es una función que devuelve la URL. Los parámetros de ruta van primero y los de query después. Si uno de los dos no existe, ese argumento no se declara. Esos parámetros son tipos explícitos de TypeScript. No se usa `any`.
- El catálogo devuelve la URL y no ejecuta la petición. Eso queda en `httpClient`. El `provider` no construye la URL por su cuenta.
- `httpClient` compartido en `frontend/src/http/httpClient.ts`. El catálogo y el `httpClient` solo los usa el `provider`. La caja `endpoints` del diagrama conserva esa dependencia y no vuelve a la carpeta de la feature.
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

Levantar la app: `make up`, `make up front` o `make up back`. Parar el stack: `make down`. Node `>=22`.

La skill de FastAPI (`.agents/skills/fastapi`) es un symlink al paquete dentro de `backend/.venv`. Después de clonar: `uv sync` en `backend/` y, desde la raíz, `uvx library-skills --check` (`--yes` si hay que reparar el enlace). No copiar esa skill fuera del venv.

## CI

Después de cada cambio de código, correr el target del Makefile que cubra lo tocado. Es el mismo conjunto que `.github/workflows/ci.yml`.

- Solo frontend: `make ci front`
- Solo backend: `make ci back`
- Ambos, o si hay duda: `make ci`

Eso ejecuta:

- Frontend: `pnpm install --frozen-lockfile`, `pnpm lint`, `pnpm typecheck`, `pnpm test`, `pnpm build`
- Backend: `uv sync --group dev`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest --cov=app --cov-fail-under=70`

## Documentación

Antes de un cambio grande, leer `docs/features/` y `docs/README.md`.

Después de cualquier cambio, evaluar si el impacto exige documentación. Importa el contrato, los datos, la seguridad o la arquitectura, no la cantidad de líneas.

Documentar features, refactors que cambian responsabilidades, arquitectura, esquema de datos, contratos de API, breaking changes, autenticación, lógica de negocio difícil de seguir, integraciones e infraestructura.

Si hace falta:

1. Leer y seguir `.agents/skills/technical-documentation/SKILL.md`.
2. Crear o actualizar el manual en `docs/features/{feature}.md` (backend y frontend juntos). En este repo la ruta es `docs/features/`, no `docs/modules/`.
3. Contrastar el texto con el código y actualizar `docs/README.md` si el índice cambia.
4. Mencionar los docs en el resumen final.

No abrir un documento nuevo por un typo, un cambio de estilo, un rename o un fix que no altera un contrato. Si ese cambio invalida un manual, actualizar el manual existente.

Un cambio significativo no está cerrado si su manual falta o quedó desactualizado. Si no se puede documentar, decir por qué y qué queda pendiente.
