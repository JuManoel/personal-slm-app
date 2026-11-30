---
description: "Task list for the access palette correction"
---

# Tasks: Corregir el uso de la paleta de acceso

**Input**: Design documents from `/specs/002-feature-layer-layout/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: No se escriben tests nuevos. La spec no los pide. El aspecto se comprueba con `specs/002-feature-layer-layout/quickstart.md`.

**Organization**: Las historias de carpetas, catálogo y guía ya están hechas. Esta lista no las vuelve a abrir. La única implementación nueva es el color de la decisión 9 de `research.md`.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Puede correr en paralelo (otro archivo, sin depender de una tarea incompleta)
- **[Story]**: Historia a la que pertenece (`US1`, `US2`, `US3`)
- Las fases Setup, Foundational y Polish no llevan etiqueta de historia

## Path Conventions

- Color: `frontend/src/index.css`, `frontend/src/app/users/components/AccessForms.tsx`
- Lo ya cerrado y que no se toca: `backend/app/users/`, `frontend/src/http/endpoints.ts`, `AGENTS.md`

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Cerrar el alcance. No hay dependencia nueva ni archivo de configuración de Tailwind.

- [X] T001 No añadir paquetes en `frontend/package.json` ni en `backend/pyproject.toml`, y no crear `frontend/tailwind.config.js`. El color se declara en `frontend/src/index.css`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Conservar el color de error y no reabrir el traslado de carpetas.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Dejar `--destructive` como está en `frontend/src/index.css`. No es uno de los cinco roles de `data-model.md` `Rol de color`. No mover archivos bajo `backend/app/users/` ni bajo `frontend/src/app/users/` salvo la clase que nombra T004

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Encontrar cada servicio en su sitio (Priority: P1) 🎯 MVP

**Goal**: La pantalla de acceso usa la paleta como la vista previa de modern-16. Las carpetas de esta historia no se vuelven a mover.

**Independent Test**: El lienzo es claro, el botón primario es el azul de marca, el texto que se lee es oscuro y la invitación a crear cuenta es el azul de texto. Alta, entrada, sesión y salida siguen igual.

### Implementation for User Story 1

- [X] T003 [US1] Reasignar los tokens de `frontend/src/index.css` según `data-model.md` `Rol de color.surface` (lienzo y tarjeta), `Rol de color.background` (relleno del botón primario, marco de `[data-slot=card]` y anillo de foco; no es el lienzo), `Rol de color.accent` (título, etiquetas, descripciones y texto de campo; no es el relleno del botón) y `Rol de color.support` (borde de campo; no es el lienzo ni el texto). No restaurar `prefers-color-scheme` ni `.dark`. Depende de T002
- [X] T004 [US1] En `frontend/src/app/users/components/AccessForms.tsx`, quitar `bg-card text-card-foreground` del botón de mostrar u ocultar contraseña. Pintar «¿Aún no tienes cuenta? Créala.» y «Ya tengo cuenta» con `data-model.md` `Rol de color.text`, sin relleno de `Rol de color.background`. Depende de T003

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Buscar una dirección en el catálogo (Priority: P2)

**Goal**: El catálogo ya cumple la historia. Esta corrección no lo cambia.

**Independent Test**: `frontend/src/http/endpoints.ts` sigue igual que antes de esta lista.

### Implementation for User Story 2

- [X] T005 [P] [US2] No editar `frontend/src/http/endpoints.ts`. Las tres hojas de `data-model.md` `Entrada del catálogo.Camino` y `Entrada del catálogo.Devuelve` se quedan

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Leer la misma organización en la guía (Priority: P3)

**Goal**: La guía ya describe las carpetas. El color no la cambia.

**Independent Test**: `AGENTS.md` no gana ni pierde reglas de layout en esta lista.

### Implementation for User Story 3

- [X] T006 [P] [US3] No editar `AGENTS.md`

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Comprobar la pantalla contra el contrato nuevo

- [X] T007 Recorrer la sección 4 de `specs/002-feature-layer-layout/quickstart.md` y `contracts/access-appearance.md`. Depende de T004

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Sin dependencias
- **Foundational (Phase 2)**: Depende de Setup. Bloquea el resto
- **User Stories**: US1 depende de Foundational. US2 y US3 no tienen código nuevo
- **Polish**: Depende de T004

### User Story Dependencies

- **User Story 1 (P1)**: Es la única que cambia color. No depende de US2 ni US3
- **User Story 2 (P2)**: Ya está hecha. T005 solo la protege
- **User Story 3 (P3)**: Ya está hecha. T006 solo la protege

### Within Each User Story

- No hay tests nuevos
- T003 antes que T004, porque el botón de texto usa el token que T003 deja en `frontend/src/index.css`

### Parallel Opportunities

- T005 y T006 tocan archivos distintos y pueden ir juntas, también mientras corre T003
- T003 y T004 no van en paralelo: T004 edita la clase después del token

---

## Parallel Example: User Story 2 y User Story 3

```bash
# No cambian código. Pueden cerrarse juntas:
Task: "No editar frontend/src/http/endpoints.ts"
Task: "No editar AGENTS.md"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Completar T001 y T002
2. Completar T003 y T004
3. **STOP and VALIDATE**: la pantalla de acceso contra `contracts/access-appearance.md`
4. T005 y T006 no aportan color

### Incremental Delivery

1. Setup + Foundational
2. User Story 1 → color corregido
3. User Story 2 y 3 → confirmar que no se tocaron
4. Polish → quickstart

### Parallel Team Strategy

1. Una persona hace T003 y después T004
2. Otra puede cerrar T005 y T006 a la vez, sin esperar el color

---

## Notes

- [P] = otro archivo, sin depender de una tarea incompleta
- No rehacer el traslado de carpetas. Esa lista anterior ya se ejecutó
- La decisión 6 de `research.md` está superada. La que manda es la 9
- Parar en el checkpoint de US1 para mirar la pantalla antes de dar la lista por cerrada
