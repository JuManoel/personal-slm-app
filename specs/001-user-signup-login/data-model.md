# Data model: Alta y acceso de cuentas

Las entidades del spec y lo que se persiste. Los nombres de campo son los del almacenamiento. Las fronteras HTTP están en [contracts/http-api.md](./contracts/http-api.md).

## Cuenta

Colección Mongo `accounts`, base `slm`.

| Campo | Tipo | Regla |
| --- | --- | --- |
| `id` | ObjectId | Identidad interna. No sale en el API. |
| `username` | string | Nombre recortado, con las mayúsculas de la primera alta. 3 a 32 caracteres. Letras Unicode, dígitos y `_`. |
| `username_key` | string | NFKC + `casefold` de `username`. Único. |
| `password_hash` | string | Salida de Argon2id. Nunca es la contraseña escrita. No sale de la base. |
| `birth_date` | string | `YYYY-MM-DD`. Fecha real. No posterior a mañana UTC. Sin hora. |

Índice único: `accounts_username_key_unique` sobre `username_key`.

No hay rol, correo ni estado de cuenta. Crear la cuenta es el único transición. No se edita ni se borra en esta entrega.

Relación: una cuenta tiene como máximo una sesión activa renovada en cada acceso, y un espacio de secretos y una carpeta. Esos dos pueden faltar si la reserva falló.

## Sesión

Colección Mongo `sessions`.

| Campo | Tipo | Regla |
| --- | --- | --- |
| `id` | string opaco | Valor de la cookie `slm_session`. Se genera al entrar y al terminar un alta válida. |
| `account_id` | ObjectId | La cuenta dueña. |
| `created_at` | datetime UTC | Momento de creación. No caduca por reloj. Se borra al cerrar la sesión. |

La cookie no tiene fecha de expiración. Cerrar el navegador la tira. `DELETE` de la sesión actual la borra en el servidor aunque la cookie siguiera viva.

No se listan sesiones de otra cuenta.

## Espacio de secretos

No es un documento de Mongo.

| Pieza | Valor |
| --- | --- |
| Path | `accounts/{hmac}` |
| HMAC | HMAC-SHA256 del `username_key` con `SCOPE_PEPPER` |
| Marcador | secreto `scope` = `{"ready": true}` |
| Proveedor | No se crea en esta entrega. El hueco futuro sería `accounts/{hmac}/{provider}`. |

El marcador no contiene `username`. Dos cuentas distintas producen dos HMAC. `Ana` y `ana` comparten `username_key` y por tanto un solo path, y la segunda alta ni siquiera crea cuenta.

## Carpeta de archivos

Contenedor Blob `accounts`.

| Pieza | Valor |
| --- | --- |
| Blob marcador | `{username}/.keep` |
| Cuerpo | vacío |
| Nombre | `username` guardado, no el `username_key` |

`José` y `Jose` tienen dos carpetas. `Ana` no produce una segunda.

## Reglas que viven en el servicio

La contraseña se rechaza, indicando el código, si ocurre cualquiera de estas:

| Código | Condición |
| --- | --- |
| `too_short` | Menos de 8 caracteres |
| `too_long` | Más de 128 |
| `contains_whitespace` | Cualquier blanco, incluido espacio, tabulador y salto de línea. No se recorta. |
| `missing_uppercase` | Ninguna letra mayúscula |
| `missing_lowercase` | Ninguna letra minúscula |
| `missing_digit` | Ningún número |
| `missing_special` | Ningún carácter que no sea letra, número ni blanco |

Ñ cuenta como letra. Un espacio no cuenta como carácter especial.

El nombre se rechaza con `empty`, `too_short`, `too_long` o `invalid_characters`. Si el índice choca, el código es `username_taken` y no se guarda la segunda cuenta.

El día se rechaza con `required`, `invalid` o `in_the_future`.

## Qué no se persiste

La contraseña en claro. El token root de Vault. El pepper en la cuenta. Un rol. Un listado de otras personas.
