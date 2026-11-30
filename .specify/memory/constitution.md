<!--
Sync Impact Report
- Version change: 1.1.0 → 1.2.0
- Modified principles:
  - I. Arquitectura por features e inversión de dependencias
    (directorio por caja del slice, módulo por servicio, catálogo de
    endpoints fuera de la feature)
- Added principles: ninguno
- Added sections: ninguna
- Removed sections: ninguna
- Follow-up TODOs:
  - AGENTS.md sigue describiendo las capas como archivos de la feature y
    dice que cada feature declara sus endpoints.
  - La página Arquitecture y docs/mermaid/frontend-slice.md dibujan
    endpoints dentro del slice. La dependencia se mantiene; el directorio
    pasa a frontend/src/http/endpoints.ts.
  - El código de users no se mueve en esta enmienda: backend plano y
    frontend/src/app/users/endpoints.ts siguen como están.
-->

# SLM Constitution

## Core Principles

### I. Arquitectura por features e inversión de dependencias

La fuente de verdad de las dependencias es la página **Arquitecture** de
`docs/drawio/schema.drawio`, alineada con `docs/mermaid/backend-slice.md` y
`docs/mermaid/frontend-slice.md`. Cada feature vive en su carpeta y sigue
ese slice. El directorio en disco lo fija esta constitución.

- Las dependencias apuntan al puerto (`interface`). `routes` y `pages` MUST NOT
  importar el `provider`.
- El composition root vive fuera de la feature. `backend/app/di.py` y
  `frontend/src/di/` construyen el `provider` e inyectan el puerto hacia adentro.
- Backend: `routes → services → interface ← provider`. `schemas` solo entran por
  `routes`. `dtos` solo por `services`. `models` solo por `interface`.
  `services` MUST NOT importar FastAPI ni el `provider`.
- Frontend: `pages → components → hooks → services → interface ← provider`.
  `pages` y `components` MUST NOT llamar al `provider` ni al cliente HTTP.
- Cada caja del slice es un directorio bajo la feature, en backend y en
  frontend. MUST NOT dejarse las capas como archivos hermanos en la raíz de
  la feature.
- Dentro de ese directorio, cada servicio es su propio módulo. MUST NOT
  acumularse los servicios de una capa en un solo archivo.
- Una capa que la feature no usa MUST NOT crearse vacía. Capas y mappers se
  crean cuando hay una frontera real. Una pantalla sin esa frontera MUST NOT
  recibir puertos ni adaptadores vacíos.
- Los mappers traducen entre capas y MUST NOT contener reglas de negocio.
  Cuando el directorio existe, también parte un módulo por servicio.
- `httpClient` vive en `frontend/src/http/httpClient.ts`. El catálogo de
  endpoints vive en `frontend/src/http/endpoints.ts`. Ninguno vive bajo
  `frontend/src/app/{feature}/`. Solo el `provider` los importa.
- La caja `endpoints` del diagrama conserva esa dependencia. Cambia el
  directorio: MUST NOT volver a la carpeta de la feature.
- El catálogo es un solo objeto TypeScript. La clave de primer nivel es la
  feature. Debajo se anida por recurso o acción, sin tope de profundidad,
  hasta la hoja. La hoja es una función que devuelve la URL. Los parámetros
  de ruta van primero y los de query después. Si uno de los dos no existe,
  ese argumento MUST NOT declararse.
- Esos parámetros MUST ser tipos explícitos de TypeScript. MUST NOT usarse
  `any`. El `provider` MUST NOT construir la URL por su cuenta.
- El catálogo devuelve la URL. MUST NOT ejecutar la petición. Eso queda en
  `httpClient`.

Rationale: el diagrama fija el sentido de las dependencias. El directorio por
caja y el módulo por servicio evitan el cajón único de archivos cuando la
feature gana servicios. Las URLs se navegan por feature desde un catálogo
compartido. No pertenecen al código de una sola feature.

### II. Tipos explícitos

Los datos de dominio, de API y de frontera MUST tener un tipo definido.

- En backend, esos tipos MUST ser modelos Pydantic (`BaseModel`) u otro modelo
  explícito ya usado en esa frontera.
- En frontend, MUST ser tipos de TypeScript.
- `any` y `unknown` MUST NOT aparecer en models, DTOs, schemas, parámetros ni
  valores de retorno.
- La entrada externa MUST parsearse a un modelo definido en la frontera, antes
  de entrar a `services`. Si una firma de terceros obliga a `unknown` o `any`,
  el call site MUST estrecharlo de inmediato a un tipo definido y MUST NOT
  propagarlo.

Rationale: un tipo explícito hace fallar el contrato en la frontera. `any` y
`unknown` empujan esa falla a tiempo de ejecución, dentro de la lógica.

### III. Tests de valor

Un test MUST proteger lógica de negocio o una traducción cuyas reglas pueden
fallar de forma significativa.

- Un test de `service`, o de un mapper con reglas de traducción no triviales,
  cumple este principio.
- MUST NOT añadirse tests de models, DTOs o schemas que solo reafirman el
  sistema de tipos o la validación del framework.
- MUST NOT añadirse tests redundantes que repiten el mismo comportamiento.
- La cobertura que exige `make ci` MUST alcanzarse con tests de comportamiento,
  no con tests de models, DTOs o schemas.

Rationale: un test que no puede fallar por una regla de negocio no detecta
regresiones. Ocupa la suite y empuja a cubrir tipos que el compilador ya cubre.

### IV. SOLID con eje en S, O, I y D

S, O, I y D son obligatorios. L se exige solo donde hay sustitución real.

- **S.** Cada unidad MUST tener una sola razón de cambio, alineada con la
  feature y la capa del diagrama.
- **O.** Una variante nueva MUST entrar como otro `provider` detrás del puerto
  cuando el contrato ya la admite. MUST NOT modificarse un caso de uso cerrado
  para colgar esa variante.
- **I.** El puerto MUST exponer solo las operaciones que sus llamadores usan.
  MUST NOT crecer con métodos que una feature no necesita.
- **D.** La política de alto nivel MUST depender del puerto. El `provider`
  MUST inyectarse desde el composition root.
- **L.** Liskov MUST cumplirse cuando un adaptador o un subtipo sustituye un
  puerto: el sustituto honra el contrato completo. L MUST NOT usarse para
  exigir jerarquías de herencia. Donde basta el puerto y la composición, la
  herencia MUST NOT introducirse.

Rationale: S, O, I y D son los que mantienen el slice testeable y sustituible.
L importa en esa sustitución. Fuera de ella no aporta diseño.

### V. Privilegios mínimos por scope

Las credenciales y el acceso a datos de MongoDB, Vault y Blob Storage MUST
seguir el mínimo privilegio. Cada principal —usuario o sistema— MUST acceder
solo a su propio scope.

- MongoDB: la identidad de runtime MUST limitarse a la base y a las colecciones
  de su scope. MUST NOT leer ni escribir documentos de otro scope.
- Vault: la policy MUST permitir leer y escribir solo los secretos del path de
  ese scope. El token root MUST NOT ser la identidad de runtime.
- Blob Storage: lectura y escritura MUST limitarse al prefijo o contenedor de
  ese scope.
- Una credencial compartida MUST NOT otorgar acceso cruzado entre scopes.
- Compose local MAY usar root o un token de desarrollo solo para crear esas
  identidades acotadas. El proceso de la aplicación MUST usar después la
  identidad de su scope.

Rationale: root y cuentas compartidas convierten un fallo o una fuga en acceso
a todos los usuarios. El scope es el límite que hay que poder comprobar.

### VI. Backend asíncrono

El backend MUST ser asíncrono. El camino de una petición, de `routes` al
cliente que usa el `provider`, MUST declararse y ejecutarse con `async`.

- Las operaciones de `routes`, `services`, `interface` y `provider` MUST
  declararse `async def`.
- Un `provider` MUST importar el cliente asíncrono del servicio al que habla
  (MongoDB, Vault, Blob Storage, HTTP u otro). Si el SDK ofrece variante
  síncrona y asíncrona, MUST usarse la asíncrona.
- Esas operaciones MUST esperar al cliente con `await`. MUST NOT invocarse I/O
  bloqueante en el event loop.
- Si un SDK solo publica cliente síncrono, la llamada bloqueante MUST salir
  del event loop y la operación del `provider` MUST seguir siendo `async def`.
- Un mapper o una función pura, sin espera, MUST permanecer síncrona.

Rationale: FastAPI corre sobre un event loop. Un cliente síncrono lo bloquea
y serializa el resto de peticiones. La firma `async` y el cliente asíncrono
dejan ese contrato visible desde el puerto hasta el adaptador.

## Stack tecnológico

- Backend: Python `>= 3.13` y FastAPI. Dependencias y ejecución solo con `uv`
  en `backend/`.
- Frontend: React 19 y Vite, SPA en `frontend/`. Node `>= 22`. Dependencias y
  ejecución solo con `pnpm`.
- `frontend/src/app/` MUST NOT tratarse como App Router. MUST NOT usarse
  server components ni `next/*`.
- MUST NOT usarse pip, poetry, npm ni yarn.
- La infraestructura local vive en `compose.yaml`: MongoDB, Vault y Blob
  Storage. La aplicación MUST hablar con esos servicios a través de sus
  credenciales de scope.

## Compuertas de calidad

- La verificación de código MUST ejecutarse con el target de Makefile que cubra
  lo tocado, el mismo conjunto que `.github/workflows/ci.yml`:
  - solo frontend: `make ci front`
  - solo backend: `make ci back`
  - ambos, o si hay duda: `make ci`
- Un cambio en `compose.yaml`, Dockerfiles o variables de entorno MUST dejar el
  stack arrancable. `make up` MUST levantar la aplicación y la infraestructura.
  `make up front` y `make up back` MUST seguir levantando su parte.
- Una compuerta en rojo MUST corregirse antes de dar el cambio por cerrado.

## Governance

Esta constitución prevalece sobre prácticas locales que la contradigan. El
layout de trabajo está en `AGENTS.md` y MUST permanecer alineado con esta
constitución y con la página **Arquitecture**.

- Una enmienda MUST actualizar `.specify/memory/constitution.md`, incrementar
  la versión y registrar la fecha de enmienda. El informe de impacto es
  material de revisión y MUST retirarse antes de hacer commit de la enmienda.
- Versionado semántico:
  - MAJOR: se elimina o se redefine un principio de forma incompatible.
  - MINOR: se añade un principio o una sección, o se amplía una guía de forma
    material.
  - PATCH: aclaraciones, redacción o correcciones sin cambio de significado.
- Planes, tareas y revisiones MUST comprobar el cumplimiento. Un conflicto se
  resuelve ajustando el spec, el plan o las tareas. MUST NOT debilitarse un
  principio para acomodar una feature.
- Complejidad extra MUST justificarse contra estos principios. Si no cabe en
  el slice, no entra.

**Version**: 1.2.0 | **Ratified**: 2026-11-29 | **Last Amended**: 2026-11-30
