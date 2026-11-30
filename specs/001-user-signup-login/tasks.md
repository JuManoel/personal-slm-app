---
description: "Task list for account signup and sign-in"
---

# Tasks: Alta y acceso de cuentas

**Input**: Design documents from `/specs/001-user-signup-login/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Incluidos los de comportamiento que exigen la constitución III y `plan.md`. El servicio se prueba en `backend/tests/users/test_account_service.py`. La pantalla, en `frontend/src/app/users/pages/AccessPage.test.tsx`. No hay tests de schemas, DTOs ni models.

**Organization**: Una fase por historia de `spec.md`, para implementarlas y probarlas por separado.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Puede correr en paralelo (otro archivo, sin depender de una tarea incompleta)
- **[Story]**: Historia a la que pertenece (`US1`–`US4`)
- Las fases Setup, Foundational y Polish no llevan etiqueta de historia

## Path Conventions

- Backend: `backend/app/users/`, `backend/app/di.py`, `backend/tests/users/`
- Frontend: `frontend/src/app/users/`, `frontend/src/http/`, `frontend/src/di/`, `frontend/src/store/`
- Infra: `compose.yaml`, `frontend/nginx.conf`, `frontend/vite.config.ts`

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Dependencias y el entrypoint asíncrono que el resto de la API va a seguir

- [ ] T001 Añadir `argon2-cffi`, `hvac` y `azure-storage-blob` con `uv add` en `backend/pyproject.toml`
- [ ] T002 Añadir `pytest-asyncio` al grupo dev y `asyncio_mode = "auto"` en `backend/pyproject.toml`
- [ ] T003 [P] Añadir los componentes shadcn card, field, input y label en `frontend/src/components/ui/` (button ya está en `frontend/src/components/ui/button.tsx`)
- [ ] T004 [P] Declarar `async def` en `GET /` y `GET /health` de `backend/main.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Origen único, Mongo sin root y los composition roots. Ninguna historia empieza antes de cerrar esta fase.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T005 Crear `docker/mongo/init-app-user.js` con el usuario `slm_app` y `readWrite` solo sobre la base `slm`, montarlo en `compose.yaml`, y apuntar `MONGO_URI` del backend a `slm_app` en `compose.yaml` y `.env.example`. El healthcheck de Mongo sigue con el usuario root. Añadir `SCOPE_PEPPER` y separar el token de bootstrap de Vault del token de runtime en esos dos archivos
- [ ] T006 [P] Proxy de `/api/` hacia el backend en `frontend/nginx.conf` y en `frontend/vite.config.ts`, sin reescribir el path
- [ ] T007 [P] Crear `frontend/src/http/httpClient.ts` para JSON same-origin bajo `/api` con `credentials: "include"`. Las firmas públicas no usan `any` ni `unknown`
- [ ] T008 Crear `backend/app/di.py` con el lifespan de `AsyncMongoClient` (`from pymongo import AsyncMongoClient`) listo para inyectar los puertos de users
- [ ] T009 [P] Crear `frontend/src/store/session.ts` (solo el username de la sesión) y el cableado vacío de `frontend/src/di/users.ts`

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Crear la cuenta desde el acceso (Priority: P1) 🎯 MVP

**Goal**: En la pantalla de acceso, «¿Aún no tienes cuenta? Créala.» abre el alta. Con datos válidos queda una cuenta, la contraseña no se puede leer y la persona entra.

**Independent Test**: Con la aplicación vacía de esa persona, el alta con nombre libre, contraseña válida y un día pasado o de hoy deja una sola cuenta y una sesión. Una contraseña que incumple una regla, o un día inválido, no crea cuenta.

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T010 [P] [US1] Escribir tests que fallen en `backend/tests/users/test_account_service.py` para el alta. Cubren `data-model.md` `Cuenta.username`, `Cuenta.username_key`, `Cuenta.password_hash`, `Cuenta.birth_date`, `Sesión.id` y `Sesión.account_id`. El hash guardado no es la contraseña escrita. El choque de `username_key` no deja una segunda cuenta
- [ ] T011 [P] [US1] Escribir un test que falle en `frontend/src/app/users/pages/AccessPage.test.tsx` para la invitación «¿Aún no tienes cuenta? Créala.» y el cambio al formulario de alta descrito en `contracts/access-ui.md`

### Implementation for User Story 1

- [ ] T012 [P] [US1] Crear los models de cuenta y sesión en `backend/app/users/models.py` para `data-model.md` `Cuenta.id`, `Cuenta.username`, `Cuenta.username_key`, `Cuenta.password_hash`, `Cuenta.birth_date`, `Sesión.id`, `Sesión.account_id` y `Sesión.created_at`
- [ ] T013 [P] [US1] Crear los schemas de `POST /api/accounts` en `backend/app/users/schemas.py` según `contracts/http-api.md`
- [ ] T014 [P] [US1] Crear los DTOs de alta en `backend/app/users/dtos.py`
- [ ] T015 [US1] Crear mappers síncronos en `backend/app/users/mappers.py` entre schemas, DTOs y models. Sin reglas de negocio
- [ ] T016 [US1] Declarar los puertos `async def` de repositorio, hasher y sesiones en `backend/app/users/interface.py`
- [ ] T017 [US1] Implementar el alta en `backend/app/users/services.py`. Ahí viven el nombre canónico, las reglas de contraseña y la fecha. Persiste `data-model.md` `Cuenta.username`, `Cuenta.username_key`, `Cuenta.password_hash` y `Cuenta.birth_date`, y abre `Sesión.id` ligada a `Sesión.account_id`. Un `username_key` repetido responde `username_taken`
- [ ] T018 [US1] Implementar el provider async en `backend/app/users/provider.py` con `AsyncMongoClient`, el índice `accounts_username_key_unique` sobre `data-model.md` `Cuenta.username_key`, y Argon2id dentro de `asyncio.to_thread`. No guarda la contraseña en claro
- [ ] T019 [US1] Inyectar el provider de users desde `backend/app/di.py`
- [ ] T020 [US1] Publicar `POST /api/accounts` en `backend/app/users/routes.py` e incluir el router en `backend/main.py`. `201` con `Set-Cookie`, `409` y `422` según `contracts/http-api.md`. La ruta es `async def`
- [ ] T021 [P] [US1] Crear `frontend/src/app/users/models.ts`, `dtos.ts`, `endpoints.ts`, `interface.ts` y `mappers.ts` para el alta. Sin `any` ni `unknown`
- [ ] T022 [P] [US1] Sustituir el acento violeta del scaffold por los tokens de `research.md` en `frontend/src/index.css`. `#89A1D1` solo rellena superficie. Borde y foco usan `#3648BF`
- [ ] T023 [US1] Implementar `frontend/src/app/users/services/accessService.ts` y `frontend/src/app/users/provider.ts`. Solo el provider importa `frontend/src/http/httpClient.ts` y `endpoints.ts`
- [ ] T024 [US1] Implementar `frontend/src/app/users/hooks/useAccess.ts` y escribir el username en `frontend/src/store/session.ts`
- [ ] T025 [US1] Componer el alta en `frontend/src/app/users/components/AccessForms.tsx` y `frontend/src/app/users/pages/AccessPage.tsx` según `contracts/access-ui.md`, cableados desde `frontend/src/di/users.ts`
- [ ] T026 [US1] Montar `AccessPage` en `frontend/src/App.tsx` y quitar el markup del scaffold de `frontend/src/App.tsx` y `frontend/src/App.css`

**Checkpoint**: El alta se prueba sola. La persona entra como la cuenta recién creada

---

## Phase 4: User Story 2 - Volver a entrar (Priority: P2)

**Goal**: Quien ya tiene cuenta entra con su nombre y su contraseña. Un fallo no dice si el nombre existe.

**Independent Test**: Con una cuenta ya creada, el nombre en otro caso y la contraseña correcta abren esa cuenta. Contraseña incorrecta y nombre desconocido devuelven el mismo `401`.

### Tests for User Story 2

- [ ] T027 [US2] Añadir tests que fallen en `backend/tests/users/test_account_service.py` para el acceso. `ana` entra en la cuenta `Ana`. El cuerpo de `invalid_credentials` es el mismo si falta la cuenta o si falla la contraseña. Cada acceso crea un `data-model.md` `Sesión.id` nuevo

### Implementation for User Story 2

- [ ] T028 [US2] Añadir el acceso en `backend/app/users/services.py` y la operación que falta en `backend/app/users/interface.py`. Compara contra `data-model.md` `Cuenta.password_hash` y devuelve `Cuenta.username` guardado
- [ ] T029 [US2] Implementar la búsqueda por `data-model.md` `Cuenta.username_key` y la verificación Argon2 en `backend/app/users/provider.py`. Si la cuenta no existe, igual se verifica un hash de relleno
- [ ] T030 [US2] Publicar `POST /api/sessions` en `backend/app/users/routes.py` y su schema en `backend/app/users/schemas.py`, según `contracts/http-api.md`. La ruta es `async def`
- [ ] T031 [US2] Conectar el formulario de entrada en `frontend/src/app/users/hooks/useAccess.ts`, `frontend/src/app/users/services/accessService.ts` y `frontend/src/app/users/components/AccessForms.tsx`. El aviso único es «El nombre o la contraseña no son correctos.»

**Checkpoint**: Alta y acceso funcionan por separado. El día de nacimiento no se pide para entrar

---

## Phase 5: User Story 3 - Cerrar la sesión y no ver a los demás (Priority: P3)

**Goal**: La persona cierra la sesión y vuelve al acceso. Dentro solo ve su username. No hay roles ni listado de cuentas.

**Independent Test**: Con una sesión abierta, cerrarla devuelve al acceso y el siguiente `GET` de la sesión actual responde `401`. Desde la sesión no aparece otra cuenta.

### Tests for User Story 3

- [ ] T032 [US3] Añadir tests que fallen en `backend/tests/users/test_account_service.py` para la sesión actual y el cierre. Borrar `data-model.md` `Sesión.id` deja el siguiente current en `unauthenticated`. La respuesta solo lleva `Cuenta.username`

### Implementation for User Story 3

- [ ] T033 [US3] Implementar current y logout en `backend/app/users/services.py`. Leen `data-model.md` `Sesión.id` y `Sesión.account_id`. No devuelven `Cuenta.password_hash` ni `Cuenta.birth_date`
- [ ] T034 [US3] Publicar `GET /api/sessions/current` y `DELETE /api/sessions/current` en `backend/app/users/routes.py` según `contracts/http-api.md`. Ambas rutas son `async def`. El `DELETE` limpia la cookie
- [ ] T035 [US3] Mostrar el username y «Cerrar sesión» en `frontend/src/app/users/pages/AccessPage.tsx`, llamados desde `frontend/src/app/users/hooks/useAccess.ts`. Sin listado, sin roles y sin el día de nacimiento

**Checkpoint**: Las tres historias de acceso quedan cerradas. Cada una se prueba sin las otras

---

## Phase 6: User Story 4 - Reservar el espacio privado (Priority: P4)

**Goal**: Tras un alta válida, si Vault y Blob responden, queda un espacio de secretos y una carpeta. Si no responden, la cuenta y la entrada siguen válidas.

**Independent Test**: Con los dos almacenes disponibles, el alta deja un marcador de secretos sin el nombre en claro y un blob `{username}/.keep`. Con un almacén caído, el alta sigue en `201`.

### Tests for User Story 4

- [ ] T036 [US4] Añadir tests que fallen en `backend/tests/users/test_account_service.py` para la reserva. Citan `data-model.md` `Espacio de secretos.Path`, `Espacio de secretos.HMAC`, `Espacio de secretos.Marcador`, `Carpeta de archivos.Blob marcador`, `Carpeta de archivos.Cuerpo` y `Carpeta de archivos.Nombre`. Un fallo de reserva no impide devolver la cuenta

### Implementation for User Story 4

- [ ] T037 [US4] Añadir el puerto async de reserva en `backend/app/users/interface.py`
- [ ] T038 [US4] Implementar Vault y Blob en `backend/app/users/provider.py`. El path sale de `data-model.md` `Espacio de secretos.HMAC` sobre `Cuenta.username_key` con `SCOPE_PEPPER`. El marcador es `Espacio de secretos.Marcador` y no contiene `Cuenta.username`. El blob es `Carpeta de archivos.Blob marcador` con `Carpeta de archivos.Cuerpo` vacío y `Carpeta de archivos.Nombre`. `hvac` va en `asyncio.to_thread`. Blob usa `azure.storage.blob.aio`. La escritura repetida es idempotente. El error se traga
- [ ] T039 [US4] Llamar a la reserva al final del alta en `backend/app/users/services.py` sin convertir su fallo en un alta fallida
- [ ] T040 [US4] Crear en el arranque de `backend/app/di.py` el token de runtime de Vault limitado al prefijo `accounts/`, y no usar el token root en las peticiones

**Checkpoint**: La reserva es de prioridad baja. El alta de la historia 1 sigue verde si Vault o Blob no están

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Cierre del contrato y de las compuertas

- [ ] T041 [P] Documentar el contrato de cuentas en `docs/features/users.md` y enlazarlo desde `docs/README.md`
- [ ] T042 Recorrer `quickstart.md` con `make up` y dejar el stack sano
- [ ] T043 Pasar `make ci` con los tests de comportamiento de `backend/tests/users/test_account_service.py` y `frontend/src/app/users/pages/AccessPage.test.tsx`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Sin dependencias
- **Foundational (Phase 2)**: Depende del Setup. Bloquea todas las historias
- **User Stories (Phase 3+)**: Dependen de Foundational. Luego pueden seguir en paralelo o en orden P1 → P4
- **Polish (Phase 7)**: Depende de las historias que se quieran entregar

### User Story Dependencies

- **User Story 1 (P1)**: Solo depende de Foundational. Es el MVP
- **User Story 2 (P2)**: Depende de la cuenta y del hasher de US1. Se prueba con una cuenta ya creada, sin pasar por la pantalla de alta
- **User Story 3 (P3)**: Depende de la sesión que abren US1 o US2. El cierre se prueba con una sesión inyectada, sin repetir el alta
- **User Story 4 (P4)**: Se engancha al final del alta de US1. Si la reserva falla, US1 sigue cumpliendo su prueba

### Within Each User Story

- El test de la historia se escribe primero y falla antes de la implementación
- Models antes que services
- Services antes que routes
- En el frontend, el provider es el único que toca `httpClient` y `endpoints`
- `routes`, `services`, `interface` y `provider` se declaran `async def`. Los mappers no

### Parallel Opportunities

- T003 y T004 pueden ir junto a T001–T002
- T006, T007 y T009 pueden ir en paralelo después de que exista el repo. T005 y T008 no comparten archivo con ellos
- T010 y T011 pueden lanzarse juntos
- T012, T013, T014, T021 y T022 pueden lanzarse juntos
- US2, US3 y US4 no se parten en tareas paralelas: cada una edita los mismos archivos en serie

---

## Parallel Example: User Story 1

```bash
# Tests que deben fallar primero:
Task: "T010 backend/tests/users/test_account_service.py"
Task: "T011 frontend/src/app/users/pages/AccessPage.test.tsx"

# Modelos y contratos de frontera, archivos distintos:
Task: "T012 backend/app/users/models.py"
Task: "T013 backend/app/users/schemas.py"
Task: "T014 backend/app/users/dtos.py"
Task: "T021 frontend/src/app/users/models.ts y vecinos"
Task: "T022 frontend/src/index.css"
```

---

## Parallel Example: User Story 2

```bash
# Secuencial. El test y luego el mismo servicio, provider y rutas:
Task: "T027 backend/tests/users/test_account_service.py"
Task: "T028 backend/app/users/services.py"
Task: "T029 backend/app/users/provider.py"
Task: "T030 backend/app/users/routes.py"
Task: "T031 frontend/src/app/users/components/AccessForms.tsx"
```

---

## Parallel Example: User Story 3

```bash
Task: "T032 backend/tests/users/test_account_service.py"
Task: "T033 backend/app/users/services.py"
Task: "T034 backend/app/users/routes.py"
Task: "T035 frontend/src/app/users/pages/AccessPage.tsx"
```

---

## Parallel Example: User Story 4

```bash
Task: "T036 backend/tests/users/test_account_service.py"
Task: "T037 backend/app/users/interface.py"
Task: "T038 backend/app/users/provider.py"
Task: "T039 backend/app/users/services.py"
Task: "T040 backend/app/di.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Cerrar Phase 1 y Phase 2
2. Cerrar Phase 3 (User Story 1)
3. Parar y probar el alta sola, con `backend/tests/users/test_account_service.py` y la pantalla
4. Seguir solo si esa prueba pasa

### Incremental Delivery

1. Setup + Foundational
2. User Story 1 → alta y entrada inmediata
3. User Story 2 → volver a entrar
4. User Story 3 → cerrar sesión sin ver a los demás
5. User Story 4 → reservar espacio, sin poder tumbar el alta
6. Phase 7 → `quickstart.md` y `make ci`

### Parallel Team Strategy

1. Todo el mundo cierra Setup y Foundational
2. Después, una persona puede seguir en US1 mientras otra prepara los tipos de frontend de T021 y el tema de T022
3. US2, US3 y US4 esperan los archivos de US1 que van a modificar

---

## Notes

- `[P]` significa otro archivo y ninguna dependencia abierta
- La etiqueta de historia sirve para seguir el alcance
- No se testean models, DTOs ni schemas
- Cada historia se puede parar en su checkpoint
- `make ci` es la compuerta de código. `make up` es la de Compose
