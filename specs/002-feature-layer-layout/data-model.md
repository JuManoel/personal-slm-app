# Data Model: Organización por responsabilidades y catálogo de direcciones

No hay datos nuevos de cuenta ni de sesión. Esos siguen en `specs/001-user-signup-login/data-model.md`. Aquí se modela la organización que este cambio deja en disco, y los roles de color.

## Feature

La única feature existente.

| Campo | Valor |
| --- | --- |
| Nombre | `users` |
| Lados | Quien la usa (`frontend/src/app/users/`) y quien la atiende (`backend/app/users/`) |
| Servicios | Uno. Backend: cuenta. Frontend: acceso |

## Responsabilidad

Una caja del slice que la feature usa. Si no la usa, no existe como carpeta.

| Caja | Backend | Frontend |
| --- | --- | --- |
| routes | `routes/account.py` | — |
| pages | — | `pages/` (ya existe) |
| components | — | `components/` (ya existe) |
| hooks | — | `hooks/` (ya existe) |
| services | `services/account.py` | `services/accessService.ts` (ya existe) |
| interface | `interface/account.py` | `interface/access.ts` |
| provider | `provider/account.py` | `provider/access.ts` |
| schemas | `schemas/account.py` | — |
| dtos | `dtos/account.py` | `dtos/access.ts` |
| models | `models/account.py` | `models/access.ts` |
| mappers | `mappers/account.py` | `mappers/access.ts` |

Cada directorio nuevo de backend lleva un `__init__.py` vacío. No reexporta el módulo: el import nombra la carpeta y el servicio (`app.users.services.account`).

`credentials.ts` y `messages.ts` no son cajas. Quedan en `components/` porque solo los usa el formulario.

## Servicio

| Lado | Módulo | Qué contiene al moverlo |
| --- | --- | --- |
| Backend | `account` | `AccountService` y el rechazo de cuenta. Los adaptadores del mismo servicio viajan en `provider/account.py` |
| Frontend | `access` | `createAccessService` y el provider HTTP de ese acceso |

No hay transición de estado. Alta, entrada, sesión abierta y salida no cambian de resultado.

## Entrada del catálogo

Objeto único en `frontend/src/http/endpoints.ts`. La primera clave es la feature. La hoja es una función que devuelve la URL. Estas tres no tienen parámetros, así que no declaran argumentos.

| Camino | Devuelve |
| --- | --- |
| `users.accounts.create()` | `/api/accounts` |
| `users.sessions.create()` | `/api/sessions` |
| `users.sessions.current()` | `/api/sessions/current` |

Reglas: ruta antes que consulta cuando existan; el argumento ausente no se declara; los parámetros llevan tipo explícito; pedir la dirección no ejecuta la llamada. Solo el provider importa el catálogo.

## Rol de color

Cinco tokens. No son entidades guardadas. El nombre del token no es el fondo de la página: el uso sale de la vista previa, como fija `research.md` decisión 9.

| Rol | Hex | Se lee sobre | En la pantalla de acceso |
| --- | --- | --- | --- |
| background | `#2453FF` | surface, como relleno de botón y marco | Botón primario y marco de la tarjeta |
| surface | `#F7F9FF` | — (es el lienzo) | Página y tarjeta |
| accent | `#111827` | surface | Título, etiquetas, descripciones y texto de campo |
| support | `#AAB8FF` | surface | Borde de campo. No es el lienzo ni el texto |
| text | `#5A6DFF` | surface | Solo la acción que cambia entre entrada y alta |

`accent` no se coloca como relleno del botón primario. `text` no se usa como color de etiquetas ni de descripciones. `background` no es el lienzo. El color de error ya existente no entra en estos cinco y no se reemplaza.
