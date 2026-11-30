# Quickstart: Alta y acceso de cuentas

Comprueba el recorrido de punta a punta. Los cuerpos y los códigos están en [contracts/http-api.md](./contracts/http-api.md). Los campos persistidos, en [data-model.md](./data-model.md).

## Requisitos

Docker Compose v2, y el repo en la raíz. Para la compuerta de código, además, `uv` y `pnpm`.

```bash
make ci
make up
```

`make up` construye frontend y backend y deja sanos `mongo`, `vault`, `blob`, `backend` y `frontend`. El frontend responde en `http://localhost:8080`. El backend directo, en `http://localhost:8000/health`.

La pantalla de la persona es `http://localhost:8080`. Las llamadas de abajo usan ese mismo origen. `/api` lo atiende Nginx.

## Alta válida

1. Abrir `http://localhost:8080`.
2. Ver el acceso y el texto «¿Aún no tienes cuenta? Créala.»
3. Crear la cuenta con nombre `Ana`, contraseña `Abcdef1!` y un día de nacimiento de hoy o anterior.
4. La página queda dentro y muestra `Ana`.

Equivalente por HTTP:

```bash
curl -sS -D - -o /tmp/slm-account.json \
  -H 'content-type: application/json' \
  -c /tmp/slm.cookies \
  -X POST http://localhost:8080/api/accounts \
  -d '{"username":"Ana","password":"Abcdef1!","birth_date":"1990-01-01"}'
```

Resultado esperado: estado `201`, cuerpo `{"username":"Ana"}` y cabecera `Set-Cookie` de `slm_session`.

```bash
curl -sS -b /tmp/slm.cookies http://localhost:8080/api/sessions/current
```

Resultado esperado: `200` y `{"username":"Ana"}`.

## Reglas que no crean cuenta

Repetir el alta con `ana` o con ` Ana ` devuelve `409` y `username_taken`. Sigue existiendo una sola cuenta.

Una contraseña `abcdefg!` (sin mayúscula), `ABCDEFG!` (sin minúscula), `Abcdefg!` (sin número), `Abcdefg1` (sin carácter especial) o `Abcdef1! ` (con espacio) devuelve `422` y el código de la regla en `fields.password`. No aparece otra cuenta.

Sin `birth_date`, con `1990-02-31` o con una fecha posterior a mañana UTC, la respuesta es `422`.

## Acceso

Borrar la cookie o usar otro tarro y entrar con `ana` y `Abcdef1!`. Estado `200`, `username` igual a `Ana`.

Contraseña incorrecta, y también un nombre que no existe, devuelven `401` con el mismo cuerpo `invalid_credentials`.

## Cierre

```bash
curl -sS -o /dev/null -w '%{http_code}\n' \
  -b /tmp/slm.cookies -c /tmp/slm.cookies \
  -X DELETE http://localhost:8080/api/sessions/current
```

Resultado esperado: `204`. Un `GET` siguiente de la sesión actual responde `401`. La página vuelve al formulario de acceso.

## Reserva de espacio

Con Vault y Blob sanos, el alta de `Ana` deja un secreto `scope` bajo `accounts/` y un blob `Ana/.keep` en el contenedor `accounts`. El secreto no contiene el texto `Ana`.

Parar el contenedor `vault` o `blob` y crear otra cuenta válida sigue devolviendo `201`. La persona entra. El alta no se presenta como fallida.

## Compose

`docker compose ps` muestra los cinco servicios en ejecución y los healthchecks en sano. `http://localhost:8000/health` sigue respondiendo `{"status":"ok"}` después del cambio. `make up front` y `make up back` siguen levantando su parte.
