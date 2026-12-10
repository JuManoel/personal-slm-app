<!--
Sync Impact Report
- Version change: 1.2.0 → 1.2.1
- Modified principles:
  - I. Arquitectura por features e inversión de dependencias
    (el layout, las capas y el catálogo HTTP quedan en AGENTS.md;
    aquí quedan el sentido de las dependencias y la referencia)
- Added principles: ninguno
- Added sections: ninguna
- Removed sections: ninguna
- Modified sections:
  - Stack tecnológico: el detalle queda en AGENTS.md
  - Governance: AGENTS.md es la fuente vinculante de layout y stack
- Follow-up TODOs: ninguno
-->

# SLM Constitution

## Core Principles

### I. Arquitectura por features e inversión de dependencias

Las dependencias apuntan al puerto (`interface`). El layout de directorios, las
capas y el catálogo HTTP están en `AGENTS.md`. Esa guía desarrolla este
principio y es vinculante. Se lee cuando el cambio toca carpetas, dependencias
entre capas o el catálogo HTTP. MUST NOT copiarse en esta constitución.

- `routes` y `pages` MUST NOT importar el `provider`.
- El composition root vive fuera de la feature. `backend/app/di.py` y
  `frontend/src/di/` construyen el `provider` e inyectan el puerto hacia adentro.
- `services` MUST NOT importar FastAPI ni el `provider`.
- `pages` y `components` MUST NOT llamar al `provider` ni al cliente HTTP.
- La fuente del dibujo es la página **Arquitecture** de
  `docs/drawio/schema.drawio`, alineada con `docs/mermaid/backend-slice.md` y
  `docs/mermaid/frontend-slice.md`.

Rationale: el principio fija el sentido de las dependencias. El layout se
consulta en la guía de trabajo, en lugar de repetirse en cada lectura de esta
constitución.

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

Versiones, gestores de paquetes, runtime y el carácter de SPA están en
`AGENTS.md` (Backend, Frontend y Herramientas). Esa guía es vinculante. Se lee
cuando el cambio toca dependencias, versiones o la forma de ejecutar cada lado.
MUST NOT duplicarse en esta constitución.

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
layout de trabajo y el stack están en `AGENTS.md` y MUST permanecer alineados
con esta constitución y con la página **Arquitecture**.

- Quien enmiende solo directorios, catálogo HTTP o stack actualiza `AGENTS.md`.
  Esta constitución cambia cuando cambia un principio.
- Un plan, una tarea o una implementación que toque layout o stack MUST leer
  `AGENTS.md` y cumplir esa guía. MUST NOT tratar el silencio de esta
  constitución como permiso para inventar otra estructura o otro stack.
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

**Version**: 1.2.1 | **Ratified**: 2026-11-29 | **Last Amended**: 2026-12-10
