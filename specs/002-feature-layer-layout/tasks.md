---
description: "Task list for feature layout and access palette"
---

# Tasks: Organización por responsabilidades y catálogo de direcciones

**Input**: Design documents from `/specs/002-feature-layer-layout/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: No se escriben tests nuevos. La spec no los pide y `research.md` rechaza asserts de cadenas de URL. Al mover módulos se actualizan los imports de `backend/tests/users/test_account_service.py` y se deja `frontend/src/app/users/pages/AccessPage.test.tsx` donde está. La compuerta sigue siendo `make ci`.

**Organization**: Una fase por historia de `spec.md`. La paleta, pedida en el plan y no como historia, cierra en Polish.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Puede correr en paralelo (otro archivo, sin depender de una tarea incompleta)
- **[Story]**: Historia a la que pertenece (`US1`, `US2`, `US3`)
- Las fases Setup, Foundational y Polish no llevan etiqueta de historia

## Path Conventions

- Backend: `backend/app/users/`, `backend/app/di.py`, `backend/main.py`, `backend/tests/users/`
- Frontend: `frontend/src/app/users/`, `frontend/src/http/`, `frontend/src/di/`, `frontend/src/index.css`
- Guía: `AGENTS.md`

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Cerrar el alcance antes de mover archivos. No hay proyecto nuevo ni dependencias nuevas.

- [ ] T001 No añadir paquetes en `backend/pyproject.toml` ni en `frontend/package.json`. El traslado y la paleta usan el stack que ya está

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Dejar quietos el cliente HTTP y los composition roots. Las historias solo cambian imports de esos roots, no los mueven.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T002 Dejar `frontend/src/http/httpClient.ts` en su sitio y sin cambiar `postJson`, `getJson` ni `deleteJson`. El catálogo de US2 se coloca al lado, no dentro del cliente
- [ ] T003 Mantener el cableado solo en `backend/app/di.py` y `frontend/src/di/users.ts`. No mover DI dentro de `backend/app/users/` ni de `frontend/src/app/users/`

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Encontrar cada servicio en su sitio (Priority: P1) 🎯 MVP

**Goal**: Cada responsabilidad en uso de `users` está en su carpeta, y el único servicio es su propio módulo, en los dos lados. Alta, entrada, sesión y salida siguen igual.

**Independent Test**: Se recorre `backend/app/users/` y `frontend/src/app/users/` y cada caja usada es una carpeta, con el servicio en su módulo. Con los mismos datos de antes, crear cuenta, entrar, ver la sesión y salir da el mismo resultado.

### Implementation for User Story 1

- [ ] T004 [P] [US1] Mover `backend/app/users/models.py` a `backend/app/users/models/account.py` y crear `backend/app/users/models/__init__.py` vacío, sin reexportar. Destino de `data-model.md` `Responsabilidad.models` (backend), `Feature.Nombre`, `Feature.Lados` y `Feature.Servicios` (cuenta), `Servicio.Módulo` (`account`)
- [ ] T005 [P] [US1] Mover `backend/app/users/dtos.py` a `backend/app/users/dtos/account.py` con `backend/app/users/dtos/__init__.py` vacío, sin reexportar. Destino de `data-model.md` `Responsabilidad.dtos` (backend)
- [ ] T006 [P] [US1] Mover `backend/app/users/schemas.py` a `backend/app/users/schemas/account.py` con `backend/app/users/schemas/__init__.py` vacío, sin reexportar. Destino de `data-model.md` `Responsabilidad.schemas` (backend)
- [ ] T007 [P] [US1] Mover `frontend/src/app/users/dtos.ts` a `frontend/src/app/users/dtos/access.ts`. Destino de `data-model.md` `Responsabilidad.dtos` (frontend), `Feature.Lados` y `Feature.Servicios` (acceso), `Servicio.Módulo` (`access`)
- [ ] T008 [P] [US1] Mover `frontend/src/app/users/models.ts` a `frontend/src/app/users/models/access.ts`. Destino de `data-model.md` `Responsabilidad.models` (frontend)
- [ ] T009 [P] [US1] Mover `frontend/src/app/users/credentials.ts` a `frontend/src/app/users/components/credentials.ts`. No es caja del slice; `data-model.md` `Responsabilidad.components` lo deja en esa carpeta
- [ ] T010 [P] [US1] Mover `frontend/src/app/users/messages.ts` a `frontend/src/app/users/components/messages.ts`. No es caja del slice; `data-model.md` `Responsabilidad.components` lo deja en esa carpeta
- [ ] T011 [US1] Mover `backend/app/users/interface.py` a `backend/app/users/interface/account.py` con `__init__.py` vacío, sin reexportar, e importar modelos desde `app.users.models.account`. Depende de T004. Destino de `data-model.md` `Responsabilidad.interface` (backend)
- [ ] T012 [US1] Mover `backend/app/users/mappers.py` a `backend/app/users/mappers/account.py` con `__init__.py` vacío, sin reexportar, e importar desde `app.users.dtos.account` y `app.users.schemas.account`. Depende de T005 y T006. Destino de `data-model.md` `Responsabilidad.mappers` (backend)
- [ ] T013 [US1] Mover `frontend/src/app/users/interface.ts` a `frontend/src/app/users/interface/access.ts` e importar los DTO desde `@/app/users/dtos/access`. Depende de T007. Destino de `data-model.md` `Responsabilidad.interface` (frontend)
- [ ] T014 [US1] Mover `frontend/src/app/users/mappers.ts` a `frontend/src/app/users/mappers/access.ts` e importar los DTO desde `@/app/users/dtos/access`. Depende de T007. Destino de `data-model.md` `Responsabilidad.mappers` (frontend)
- [ ] T015 [US1] Mover `backend/app/users/services.py` a `backend/app/users/services/account.py` con `__init__.py` vacío, sin reexportar. Corregir imports a `app.users.dtos.account`, `app.users.interface.account` y `app.users.models.account`. Depende de T004, T005 y T011. Destino de `data-model.md` `Responsabilidad.services` (backend) y de la columna `Servicio` `Qué contiene al moverlo` (`AccountService` y el rechazo)
- [ ] T016 [US1] Mover `backend/app/users/provider.py` a `backend/app/users/provider/account.py` con `__init__.py` vacío, sin reexportar. Los adaptadores de la misma cuenta viajan en ese único módulo. Corregir imports a `app.users.interface.account` y `app.users.models.account`. Depende de T004 y T011. Destino de `data-model.md` `Responsabilidad.provider` (backend) y de la columna `Servicio` `Qué contiene al moverlo`
- [ ] T017 [US1] Mover `backend/app/users/routes.py` a `backend/app/users/routes/account.py` con `__init__.py` vacío, sin reexportar. Corregir imports a `app.users.mappers.account`, `app.users.schemas.account` y `app.users.services.account`. Depende de T006, T012 y T015. Destino de `data-model.md` `Responsabilidad.routes` (backend)
- [ ] T018 [US1] Actualizar imports en `backend/app/di.py`, `backend/main.py` y `backend/tests/users/test_account_service.py` hacia `app.users.provider.account`, `app.users.services.account`, `app.users.routes.account`, `app.users.dtos.account`, `app.users.interface.account` y `app.users.models.account`. Depende de T015, T016 y T017. No añadir casos de test
- [ ] T019 [US1] Corregir imports en `frontend/src/app/users/services/accessService.ts` hacia `@/app/users/interface/access` y `@/app/users/dtos/access`. El archivo no se mueve. Depende de T007 y T013. Destino de `data-model.md` `Responsabilidad.services` (frontend) y `Servicio.Módulo` (`access`, `createAccessService`)
- [ ] T020 [US1] Mover `frontend/src/app/users/provider.ts` a `frontend/src/app/users/provider/access.ts`. Corregir imports de interface, mappers y DTO. Seguir importando las direcciones desde `frontend/src/app/users/endpoints.ts` hasta US2. Depende de T007, T013 y T014. Destino de `data-model.md` `Responsabilidad.provider` (frontend) y de la columna `Servicio` `Qué contiene al moverlo` (provider HTTP de acceso)
- [ ] T021 [US1] Corregir imports en `frontend/src/app/users/components/AccessForms.tsx`, `frontend/src/app/users/hooks/useAccess.ts` y `frontend/src/di/users.ts`. No mover `frontend/src/app/users/pages/AccessPage.tsx`, `frontend/src/app/users/pages/AccessPage.test.tsx` ni `frontend/src/app/users/hooks/useAccess.ts`. Depende de T009, T010, T013 y T020. Cajas ya existentes de `data-model.md`: `Responsabilidad.pages`, `Responsabilidad.components` y `Responsabilidad.hooks`
- [ ] T022 [US1] No crear las cajas que `data-model.md` `Responsabilidad` marca vacías: sin `pages/`, `components/` ni `hooks/` en `backend/app/users/`, y sin `routes/` ni `schemas/` en `frontend/src/app/users/`. Citar `Responsabilidad.pages`, `Responsabilidad.components` y `Responsabilidad.hooks` (backend) y `Responsabilidad.routes` y `Responsabilidad.schemas` (frontend)

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Buscar una dirección en el catálogo (Priority: P2)

**Goal**: Las tres direcciones del acceso se leen en un catálogo compartido, fuera de la feature, bajando por feature, recurso y acción. Pedir la dirección no llama a la red.

**Independent Test**: Desde `frontend/src/http/endpoints.ts` se llega a las tres direcciones de `data-model.md` `Entrada del catálogo`. `frontend/src/app/users/` ya no las define. Alta, entrada, sesión y salida siguen igual.

### Implementation for User Story 2

- [ ] T023 [US2] Crear `frontend/src/http/endpoints.ts` con el objeto de `data-model.md` `Entrada del catálogo.Camino` y `Entrada del catálogo.Devuelve` (las tres filas). Sin argumentos en esas hojas, sin `any`, y sin ejecutar la llamada. Depende de T020
- [ ] T024 [US2] Hacer que `frontend/src/app/users/provider/access.ts` pida esas hojas y no arme la URL. Borrar `frontend/src/app/users/endpoints.ts`. Depende de T023. Solo este provider importa el catálogo, como `data-model.md` `Entrada del catálogo`
- [ ] T025 [US2] Comprobar que `frontend/src/app/users/pages/AccessPage.tsx`, `frontend/src/app/users/components/AccessForms.tsx`, `frontend/src/app/users/hooks/useAccess.ts` y `frontend/src/app/users/services/accessService.ts` no importan `frontend/src/http/endpoints.ts` ni `frontend/src/http/httpClient.ts`. Depende de T024

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Leer la misma organización en la guía (Priority: P3)

**Goal**: `AGENTS.md` describe carpeta por responsabilidad, módulo por servicio y el catálogo compartido, y no contradice el árbol ya movido.

**Independent Test**: Quien lee solo `AGENTS.md` dice dónde está cada responsabilidad de `users` y dónde están las direcciones. Comparado con el árbol, no hay contradicción.

### Implementation for User Story 3

- [ ] T026 [US3] Reescribir el layout de `AGENTS.md` para que coincida con `contracts/layout.md` y con `data-model.md` `Responsabilidad`: carpetas y módulos de `backend/app/users/` y `frontend/src/app/users/`, catálogo en `frontend/src/http/endpoints.ts`, y `frontend/src/http/httpClient.ts` solo usado por el provider. No redibujar `docs/drawio/schema.drawio` ni `docs/mermaid/frontend-slice.md`. Depende de T022 y T025

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Aplicar la paleta que el plan añadió y recorrer `quickstart.md`

- [ ] T027 Sustituir la paleta de la pantalla de acceso en `frontend/src/index.css` con `data-model.md` `Rol de color.background`, `Rol de color.surface`, `Rol de color.accent`, `Rol de color.support` y `Rol de color.text`, respetando `Rol de color` `Se lee sobre`. No pintar `text` sobre `background`. No reemplazar el color de error. Quitar de ese archivo el esquema oscuro que devuelve la paleta anterior. El mapa de tokens está en `contracts/access-appearance.md`. No cambiar textos ni orden en `frontend/src/app/users/pages/AccessPage.tsx` ni en `frontend/src/app/users/components/AccessForms.tsx`
- [ ] T028 Recorrer `specs/002-feature-layer-layout/quickstart.md` (`make ci` y la pantalla con `make up front`). Depende de T018, T021, T022, T025, T026 y T027

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Sin dependencias
- **Foundational (Phase 2)**: Depende de Setup. Bloquea las historias
- **User Stories (Phase 3+)**: Dependen de Foundational
- **Polish (Phase 6)**: Depende de las historias que se quieran cerrar. `make ci` del quickstart exige US1 y US2. La comparación de la guía exige US3. El color exige T027

### User Story Dependencies

- **User Story 1 (P1)**: Empieza tras Foundational. No depende de US2 ni US3
- **User Story 2 (P2)**: Empieza tras T020. Edita `frontend/src/app/users/provider/access.ts`, así que no corre en paralelo con el traslado de ese archivo
- **User Story 3 (P3)**: Empieza tras T022 y T025. La guía se compara con el árbol ya movido y con el catálogo ya fuera de la feature

### Within Each User Story

- No hay tests nuevos que escribir antes
- En US1, modelos, DTO y schemas antes que interface, mappers, servicio, provider y routes
- En US2, el catálogo antes que el provider
- US3 después de que el árbol y el catálogo existan

### Parallel Opportunities

- T004, T005, T006, T007, T008, T009 y T010 tocan archivos distintos y pueden ir juntas
- Tras esa ola, T011 puede ir con T012, y T013 con T014
- T015 puede ir con T016 cuando T011 ya terminó
- T019 puede ir con T020 cuando T013 y T014 ya terminaron
- US2 no se paraleliza con T020
- T027 solo toca `frontend/src/index.css` y puede adelantarse junto a US1 si no se espera al cierre del quickstart

---

## Parallel Example: User Story 1

```bash
# Primera ola, archivos distintos:
Task: "Mover backend/app/users/models.py a backend/app/users/models/account.py"
Task: "Mover backend/app/users/dtos.py a backend/app/users/dtos/account.py"
Task: "Mover backend/app/users/schemas.py a backend/app/users/schemas/account.py"
Task: "Mover frontend/src/app/users/dtos.ts a frontend/src/app/users/dtos/access.ts"
Task: "Mover frontend/src/app/users/models.ts a frontend/src/app/users/models/access.ts"
Task: "Mover frontend/src/app/users/credentials.ts a frontend/src/app/users/components/credentials.ts"
Task: "Mover frontend/src/app/users/messages.ts a frontend/src/app/users/components/messages.ts"

# Segunda ola, cuando la primera terminó:
Task: "Mover backend/app/users/interface.py a backend/app/users/interface/account.py"
Task: "Mover backend/app/users/mappers.py a backend/app/users/mappers/account.py"
Task: "Mover frontend/src/app/users/interface.ts a frontend/src/app/users/interface/access.ts"
Task: "Mover frontend/src/app/users/mappers.ts a frontend/src/app/users/mappers/access.ts"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Completar Phase 1 y Phase 2
2. Completar Phase 3 (T004–T022)
3. **STOP and VALIDATE**: recorrer las carpetas y repetir alta, entrada, sesión y salida
4. El catálogo y la guía pueden esperar

### Incremental Delivery

1. Setup + Foundational
2. User Story 1 → carpetas y flujos de acceso iguales
3. User Story 2 → direcciones fuera de la feature
4. User Story 3 → `AGENTS.md` alineada
5. Polish → paleta y `quickstart.md`

### Parallel Team Strategy

1. Todos cierran Setup y Foundational
2. Una persona mueve el backend (T004–T006, T011, T012, T015–T018) y otra el frontend (T007–T010, T013, T014, T019–T021)
3. US2 empieza cuando T020 terminó
4. US3 empieza cuando el árbol y el catálogo ya están
5. La paleta (T027) puede ir en paralelo porque solo edita `frontend/src/index.css`

---

## Notes

- [P] = otro archivo, sin depender de una tarea incompleta
- Cada historia se puede cerrar y comprobar sola, con la dependencia de US2 sobre T020 y la de US3 sobre el árbol
- No hace falta ver fallar un test nuevo: no se añaden
- Parar en un checkpoint para comprobar esa historia antes de seguir
- No dejar el archivo viejo al lado del nuevo. `git mv` evita la copia
