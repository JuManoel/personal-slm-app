# Cuentas

## Propósito

Una persona crea una cuenta en la misma pantalla donde entra, inicia sesión y la cierra. La cuenta guarda el nombre, la contraseña ilegible y la fecha de nacimiento. No hay roles ni listado de cuentas.

## Límites

Incluye el alta, el acceso, la sesión y la reserva best-effort de un espacio en Vault y una carpeta en Blob. No incluye recuperar la contraseña, editar la cuenta, borrar la cuenta ni elegir un proveedor de secretos. La fecha de nacimiento no autoriza el acceso y no se muestra al entrar.

## Flujo de datos

El navegador habla solo con el origen de la SPA. Nginx, y el proxy de Vite en desarrollo, reenvían `/api` al backend sin reescribir la ruta. La cookie `slm_session` es HttpOnly, SameSite=Lax y vive hasta cerrar la visita o pulsar «Cerrar sesión».

`routes` traduce HTTP y cookie. `services` valida y decide. `provider` habla con Mongo, Argon2, Vault y Blob. El servicio no importa FastAPI ni el proveedor: lo recibe por el puerto, cableado en `backend/app/di.py`.

## Archivos clave

- `backend/app/users/services/account.py`: reglas de nombre, contraseña y fecha; alta, acceso, sesión actual y cierre.
- `backend/app/users/provider/account.py`: Mongo, Argon2id, HMAC del espacio y marcadores de Vault y Blob.
- `backend/app/users/routes/account.py`: `POST /api/accounts`, `POST /api/sessions`, `GET` y `DELETE /api/sessions/current`.
- `frontend/src/app/users/pages/AccessPage.tsx`: pantalla de acceso y sesión iniciada.
- `frontend/src/di/users.ts`: une el proveedor HTTP con el hook.

## Contratos

`POST /api/accounts` responde `201` con `{ "username" }` y la cookie. Un nombre equivalente (mayúsculas o espacios alrededor) responde `409` con `username_taken`. Una contraseña o fecha inválida responde `422` con `code: validation` y los códigos del campo.

`POST /api/sessions` responde `200` con el nombre guardado. Si el nombre no existe o la contraseña no coincide, la respuesta es la misma: `401` e `invalid_credentials`.

`GET /api/sessions/current` responde el nombre o `401`. `DELETE` responde `204` y borra la cookie si la sesión existía; si no, `401`.

La respuesta pública no incluye el hash ni la fecha de nacimiento.

## Configuración

- `MONGO_URI`: usuario `slm_app`, base `slm`, `authSource=slm`. El root de Mongo solo arranca el contenedor y el healthcheck.
- `docker/mongo/init-app-user.js`: crea `slm_app` con `readWrite` sobre `slm`. Solo corre si el volumen de Mongo está vacío.
- `VAULT_BOOTSTRAP_TOKEN`: token root de desarrollo. Al arrancar se cambia por un token limitado al prefijo `accounts/`.
- `SCOPE_PEPPER`: secreto del HMAC. No es el nombre de usuario.
- `AZURE_STORAGE_CONNECTION_STRING`: Azurite en local.
- `COOKIE_SECURE`: `false` en HTTP local. En HTTPS debe ser `true`.

## Decisiones

El nombre se guarda con las mayúsculas escritas, ya sin espacios de los extremos. La unicidad usa `username_key` (NFKC y casefold) y el índice `accounts_username_key_unique`. «José» y «Jose» son cuentas distintas.

La contraseña se guarda con Argon2id. El cálculo sale del event loop con `asyncio.to_thread`. Si el acceso no encuentra la cuenta, igual se verifica contra un hash ficticio.

La fecha se guarda como `YYYY-MM-DD`, no como instante. El identificador de la cuenta es un hex aleatorio, no un ObjectId, para que el servicio no dependa de Mongo.

El espacio de Vault es `accounts/{hmac}/scope` con `{"ready": true}`. El HMAC usa el pepper y `username_key`; el marcador no contiene el nombre. Blob crea el blob vacío `{username}/.keep` en el contenedor `accounts`. Si Vault o Blob fallan, el alta sigue en `201` y la pantalla no lo muestra como error.

Vault y Azurite locales comparten una credencial de desarrollo para todos los prefijos de cuenta. El servicio solo escribe el prefijo de la cuenta que se acaba de crear. Esa excepción está anotada en el plan de la feature.

## Cómo probar

```bash
make ci back
make ci front
```

El recorrido con Compose está en `specs/001-user-signup-login/quickstart.md`.

## Limitaciones

El script de Mongo no se reejecuta sobre un volumen que ya tiene datos. Si `slm_app` no existe, hay que crearlo o recrear el volumen. No hay proveedor de secretos dentro del espacio: el hueco futuro sería `accounts/{hmac}/{provider}`, y hoy no se crea.
