# Implementation Plan: Alta y acceso de cuentas

**Branch**: `001-user-signup-login` | **Date**: 2026-11-30 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-user-signup-login/spec.md`

## Summary

Una persona crea su cuenta en la misma pantalla de acceso y vuelve a entrar con nombre y contraseña. No hay roles. La contraseña se guarda solo como Argon2id. El nombre canónico tiene un índice único. El día de nacimiento es una fecha de calendario, sin hora ni zona.

Tras el alta, si Vault y Blob responden, se reserva un espacio de secretos identificado con un HMAC del nombre y una carpeta de archivos con el nombre guardado. Si no responden, la cuenta sigue creada.

El backend es FastAPI, con el slice de la página Arquitecture de `docs/drawio/schema.drawio`. El frontend es la SPA de Vite. La pantalla usa shadcn (Field, Input, Button, Card) y la paleta `#DAE0E7`, `#89A1D1`, `#3C60D7`, `#3648BF`, `#1D3853`. El navegador habla con un solo origen. Nginx en Compose, y el proxy de Vite en local, reenvían `/api` al backend.

## Technical Context

**Language/Version**: Python 3.13 (FastAPI) y TypeScript en React 19 (Vite, Node 22)

**Primary Dependencies**: FastAPI, Pydantic, PyMongo `AsyncMongoClient`, argon2-cffi, hvac, `azure.storage.blob.aio`. En tests del backend, pytest-asyncio. En el frontend, React 19, shadcn (`base-nova`, iconos Lucide) y Zustand solo para la sesión.

**Storage**: MongoDB 9 para cuentas y sesiones. Vault KV v2 para el espacio de secretos. Azurite (API de Blob) para la carpeta de archivos.

**Testing**: pytest-asyncio sobre el servicio de cuentas. Vitest y Testing Library sobre la pantalla de acceso. `make ci` es la compuerta. No se testean schemas, DTOs ni models por sí solos.

**Target Platform**: Linux en Docker Compose. El navegador entra por el frontend. En local, Vite y Uvicorn.

**Project Type**: Aplicación web (SPA + API)

**Performance Goals**: Una persona con datos válidos termina el alta y queda dentro en menos de 2 minutos (SC-001). Argon2id se configura para que un alta o un acceso quepan en una petición interactiva, por debajo de 1 segundo en el host de Compose, sin perseguir un volumen alto.

**Constraints**: Contraseña de 8 a 128 caracteres, con mayúscula, minúscula, número y un carácter que no sea letra ni número, y sin blancos. Nombre único sin distinguir mayúsculas. Sin roles. El alta no falla si Vault o Blob no reservan el espacio. La sesión termina al cerrarla o al cerrar el navegador. Sin «recordarme». Paleta azul plana, sin neón, sin brillos y sin degradados.

**Scale/Scope**: Una pantalla, cuatro operaciones HTTP y el primer uso real de Mongo, Vault y Blob. Pensado para el uso local del stack, no para miles de altas concurrentes. La unicidad bajo dos altas simultáneas la garantiza el índice, no un bloqueo de aplicación.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio | Resultado |
| --- | --- |
| I. Arquitectura por features e inversión de dependencias | Pasa. `users` sigue el slice. `di.py` y `frontend/src/di/` inyectan los puertos. Rutas y páginas no importan el provider. |
| II. Tipos explícitos | Pasa. Schemas, DTOs y models son `BaseModel` o tipos de TypeScript. La fecha es un `IsoDate` de calendario, no `unknown` ni `Date`. |
| III. Tests de valor | Pasa. Se prueba el servicio (reglas, unicidad, acceso genérico, reserva que no tumba el alta). La pantalla se prueba por lo que la persona ve. No hay tests de schema. |
| IV. SOLID, eje en S, O, I y D | Pasa. Hasher, repositorio, sesiones y reserva son puertos. L solo se exige si un adaptador sustituye un puerto. No hay jerarquía de herencia. |
| V. Privilegios mínimos por scope | Pasa con la excepción justificada abajo. La identidad de runtime de Mongo no es root. Vault no usa el token root en las peticiones. Azurite no ofrece una clave por persona. |
| VI. Backend asíncrono | Pasa. Rutas, servicios, puertos y providers son `async def`. Mongo y Blob usan el cliente asyncio. `hvac` y Argon2, que no tienen cliente async, salen del event loop con `asyncio.to_thread`. Los mappers siguen síncronos. |
| Stack | Pasa. FastAPI, React + Vite, `uv`, `pnpm`. Sin Next.js. |
| Compuertas | Pasa. `make ci` y `make up` siguen siendo el cierre. Nginx debe seguir sirviendo la SPA y, además, proxy `/api`. |

### Revisión después del diseño

Los contratos, el modelo y la guía de arranque no cambian con el paso a `async def`. La excepción de abajo sigue siendo la única. El principio VI queda cubierto en research.md.

## Project Structure

### Documentation (this feature)

```text
specs/001-user-signup-login/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── http-api.md
│   └── access-ui.md
└── tasks.md             # lo crea /speckit-tasks, no este comando
```

### Source Code (repository root)

```text
backend/app/users/
├── routes.py
├── schemas.py
├── services.py
├── dtos.py
├── interface.py
├── models.py
├── provider.py
└── mappers.py
backend/app/di.py
backend/tests/users/test_account_service.py

frontend/src/app/users/
├── pages/AccessPage.tsx
├── components/AccessForms.tsx
├── hooks/useAccess.ts
├── services/accessService.ts
├── interface.ts
├── provider.ts
├── endpoints.ts
├── dtos.ts
├── models.ts
└── mappers.ts
frontend/src/http/httpClient.ts
frontend/src/di/users.ts
frontend/src/store/session.ts
frontend/src/index.css

frontend/nginx.conf          # location /api/ hacia el backend
compose.yaml                 # usuario de Mongo, proxy, variables
.env.example
```

**Structure Decision**: Un feature `users` a cada lado, con el composition root fuera. La SPA no añade router. La misma página muestra el acceso, el alta o la sesión abierta. El cliente HTTP vive en `frontend/src/http/` y solo lo usa el provider.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
| --- | --- | --- |
| Un token de Vault limitado al prefijo `accounts/` y la clave única de Azurite pueden nombrar el espacio de cualquier cuenta. | Vault en modo dev y Azurite entregan una credencial de servicio. Guardar un token por persona en Mongo copiaría todos los scopes a la base. | Usar el token root en cada petición rompe la constitución. Un token por persona persistido en la cuenta concentra los secretos en Mongo. El servicio solo calcula el path de la cuenta autenticada y no tiene una operación de listado. El token de runtime no es root y no alcanza otros mounts. |
