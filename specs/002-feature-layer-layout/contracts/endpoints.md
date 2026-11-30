# Contract: Catálogo de direcciones

Módulo: `frontend/src/http/endpoints.ts`.

Lo importa solo el provider de acceso. No lo importan páginas, componentes, hooks ni servicios. No vive bajo `frontend/src/app/users/`.

## Forma

Un objeto. Primera clave: la feature. Hacia dentro: recurso y acción. La hoja devuelve la URL y no realiza la llamada.

```text
users
  accounts
    create() -> /api/accounts
  sessions
    create() -> /api/sessions
    current() -> /api/sessions/current
```

Estas tres hojas no reciben argumentos. Una dirección futura con datos de ruta los declara primero, con un tipo explícito. Los de consulta van después. El que no exista no se declara. No se usa `any`.

## Quién llama

El provider de acceso pide la URL al catálogo y la llamada a `frontend/src/http/httpClient.ts`. No construye la URL con una cadena propia.

| Operación | Hoja | Método que ya usa el provider |
| --- | --- | --- |
| Alta | `users.accounts.create()` | POST |
| Entrada | `users.sessions.create()` | POST |
| Sesión abierta | `users.sessions.current()` | GET |
| Salir | `users.sessions.current()` | DELETE |

Los cuerpos, los códigos y los errores siguen el contrato de `specs/001-user-signup-login/contracts/http-api.md`.
