# Contrato HTTP: cuentas y sesión

Origen único. El navegador llama a `/api` en el mismo host que la SPA. Nginx y el proxy de Vite reenvían ese prefijo al backend, sin reescribir el path.

Cookie de sesión: `slm_session`. `HttpOnly`. `SameSite=Lax`. `Path=/`. Sin `Max-Age`. `Secure` solo en HTTPS.

Ninguna respuesta incluye `password`, `password_hash` ni el día de nacimiento. La persona autenticada solo recibe su `username`.

Los cuerpos son JSON. Los tipos de frontera son modelos Pydantic. No hay `any` ni `unknown` al otro lado.

## POST /api/accounts

Alta. Si los datos valen, crea la cuenta, abre sesión y reserva espacio y carpeta en segundo plano de la misma petición. La reserva no cambia el resultado.

Petición:

```json
{
  "username": "Ana",
  "password": "Abcdef1!",
  "birth_date": "1990-01-01"
}
```

`201` y `Set-Cookie` con la sesión nueva.

```json
{ "username": "Ana" }
```

`409` si el nombre canónico ya existe. El cuerpo no crea otra cuenta.

```json
{ "code": "username_taken", "fields": { "username": ["username_taken"] } }
```

`422` si falla una regla. `fields` nombra el campo y el código de [data-model.md](../data-model.md). Puede haber varios códigos en `password`.

```json
{
  "code": "validation",
  "fields": { "password": ["missing_digit", "contains_whitespace"] }
}
```

## POST /api/sessions

Acceso con una cuenta ya creada.

Petición:

```json
{ "username": "ana", "password": "Abcdef1!" }
```

`200` y `Set-Cookie` con una sesión nueva. El nombre devuelto es el guardado, no el tecleado.

```json
{ "username": "Ana" }
```

`401` si el nombre no existe o la contraseña no coincide. El cuerpo es idéntico. No dice cuál de los dos falló.

```json
{ "code": "invalid_credentials" }
```

## GET /api/sessions/current

`200` si la cookie identifica una sesión viva.

```json
{ "username": "Ana" }
```

`401` si no hay cookie o la sesión ya no existe.

```json
{ "code": "unauthenticated" }
```

## DELETE /api/sessions/current

Cierra la sesión. Borra el documento y envía la cookie vacía.

`204` sin cuerpo.

`401` con `unauthenticated` si no había sesión. La pantalla igual vuelve al acceso.

## Lo que este contrato no hace

No hay listado de cuentas, edición, borrado, recuperación de contraseña ni hueco de proveedor. No hay cabecera de rol.
