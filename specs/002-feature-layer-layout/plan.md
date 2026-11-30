# Implementation Plan: Organización por responsabilidades y catálogo de direcciones

**Branch**: `002-feature-layer-layout` | **Date**: 2026-11-30 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/002-feature-layer-layout/spec.md`

## Summary

La feature de cuentas deja de ser un cajón de archivos. Cada caja del slice que ya usa pasa a una carpeta, y el único servicio vive en su propio módulo, en backend y en frontend. Las direcciones salen de la feature y quedan en un catálogo compartido, navegable por feature, recurso y acción.

La paleta sigue siendo la de [modern-16](https://colorslabs.com/website-templates/modern-16/): background `#2453FF`, surface `#F7F9FF`, accent `#111827`, support `#AAB8FF`, text `#5A6DFF`. La revisión de este plan corrige solo cómo se usan. El export de ColorsLabs no dice dónde va cada color: son nombres en `tailwind.config.js` y variables CSS. La vista previa (`assets/16-wqqg5qix.png`, la misma imagen compartida) es una landing clara, no un campo azul. `#2453FF` es el azul de marca: botones llenos, marco y franja. La página y las tarjetas son `#F7F9FF`. Los títulos y el texto que se lee son `#111827`. `#5A6DFF` queda para la acción de texto. `#AAB8FF` no pinta el lienzo. Textos, orden y resultados de acceso no cambian. No se copia la landing.

La rama de git de trabajo es `feat/impruve/architecture-css`. Este comando no la crea ni la cambia. `002-feature-layer-layout` es el nombre de la especificación.

## Technical Context

**Language/Version**: Python 3.13 (FastAPI) y TypeScript en React 19 (Vite, Node 22)

**Primary Dependencies**: Las que ya usa `users`. FastAPI, Pydantic y los clientes async de Mongo, Vault y Blob. En el frontend, React 19, Tailwind 4 y los tokens de shadcn en `frontend/src/index.css`. No se añaden paquetes.

**Storage**: N/A. No cambia Mongo, Vault ni Blob.

**Testing**: pytest sobre el servicio de cuentas, con los imports nuevos. Vitest y Testing Library sobre la pantalla de acceso. `make ci` es la compuerta. No se añaden tests de schemas, DTOs, models ni de las cadenas de URL.

**Target Platform**: El mismo de la app. Linux con Compose. En local, Vite y Uvicorn.

**Project Type**: Aplicación web (SPA + API)

**Performance Goals**: El traslado no añade trabajo por petición. La pantalla de acceso sigue mostrándose en una sola vista, sin una carga nueva.

**Constraints**: Un servicio por módulo. Sin carpetas vacías. Sin `any`. El catálogo no llama a la red y solo lo importa el provider. El lienzo de acceso es claro. El azul `#2453FF` es el botón primario y el marco de la tarjeta, no el fondo de la página. El texto que se lee es `#111827`. El color de error se conserva. Sin tema oscuro alterno, sin `tailwind.config.js` y sin copiar la landing.

**Scale/Scope**: Una feature, `users`, en los dos lados. Ocho archivos de backend que pasan a carpetas. En frontend, cinco capas que hoy son un archivo, dos ayudas del formulario y el catálogo. Más `AGENTS.md` y los tokens de `frontend/src/index.css`.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio | Resultado |
| --- | --- |
| I. Arquitectura por features e inversión de dependencias | Pasa. Cada caja usada es un directorio y el servicio es su módulo. `endpoints.ts` sale de la feature y queda en `frontend/src/http/endpoints.ts`. Rutas y páginas no importan el provider. El composition root sigue fuera. |
| II. Tipos explícitos | Pasa. El traslado no introduce `any` ni `unknown`. Las hojas actuales no tienen parámetros. Una hoja futura tipa ruta y consulta, y omite el argumento que no usa. |
| III. Tests de valor | Pasa. Se mantienen los tests del servicio y de la pantalla. No se cubre el catálogo con asserts de cadenas. |
| IV. SOLID, eje en S, O, I y D | Pasa. Un módulo por servicio. Los adaptadores del provider de cuenta siguen detrás del puerto y los construye `di.py`. No se añade herencia. |
| V. Privilegios mínimos por scope | Pasa. Este cambio no toca credenciales ni scopes. |
| VI. Backend asíncrono | Pasa. Mover `services.py` a `services/account.py` no cambia `async def` ni los clientes. Los mappers siguen síncronos. |
| Stack | Pasa. Siguen FastAPI, React + Vite, `uv` y `pnpm`. Sin Next.js. |
| Compuertas | Pasa. El cierre es `make ci`. El aspecto se mira con `make up front`. |

### Revisión después del diseño

Los contratos de carpetas, de catálogo y de color no añaden una capa, un puerto vacío ni un import prohibido. La excepción de la tabla no existe. La congelación de color de FR-013 queda levantada solo para estos cinco roles. La revisión de color sustituye el mapeo de la decisión 6 por el de la decisión 9 en `research.md`. El alcance de esa revisión es `frontend/src/index.css` y las dos clases de color en `frontend/src/app/users/components/AccessForms.tsx`. No se vuelve a mover código.

## Project Structure

### Documentation (this feature)

```text
specs/002-feature-layer-layout/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── layout.md
│   ├── endpoints.md
│   └── access-appearance.md
└── tasks.md             # lo crea /speckit-tasks, no este comando
```

### Source Code (repository root)

```text
backend/app/users/
├── __init__.py
├── routes/account.py
├── services/account.py
├── interface/account.py
├── provider/account.py
├── schemas/account.py
├── dtos/account.py
├── models/account.py
└── mappers/account.py

frontend/src/app/users/
├── pages/AccessPage.tsx
├── components/AccessForms.tsx
├── components/credentials.ts
├── components/messages.ts
├── hooks/useAccess.ts
├── services/accessService.ts
├── interface/access.ts
├── provider/access.ts
├── dtos/access.ts
├── models/access.ts
└── mappers/access.ts

frontend/src/http/
├── httpClient.ts
└── endpoints.ts

frontend/src/index.css          # tokens de la paleta
AGENTS.md                       # la guía queda alineada con este árbol
```

Cada directorio nuevo de backend incluye su `__init__.py` vacío. No aparece en el árbol para no confundirlo con un módulo de servicio.

**Structure Decision**: Se reorganiza la feature `users` que ya existe, en `backend/app/users/` y `frontend/src/app/users/`. No hay un proyecto nuevo. El catálogo comparte carpeta con el cliente HTTP porque la constitución los deja juntos y fuera de la feature. `credentials.ts` y `messages.ts` entran en `components/` porque no son cajas del slice y solo los usa el formulario.

## Complexity Tracking

No hay violaciones de la constitución que justificar.
