# Quickstart: Organización y paleta de acceso

Comprueba el traslado y los colores. No implementa la feature. Los recorridos de alta y acceso siguen en `specs/001-user-signup-login/quickstart.md`.

## Antes

- Backend: `uv sync --group dev` en `backend/`.
- Frontend: `pnpm install` en `frontend/`.
- Node `>= 22`.

## 1. Carpetas

Desde la raíz del repo:

```bash
find backend/app/users frontend/src/app/users -type f | sort
```

Se espera el árbol de `contracts/layout.md`. No quedan `routes.py`, `services.py`, `interface.py`, `provider.py`, `schemas.py`, `dtos.py`, `models.py` ni `mappers.py` sueltos en `backend/app/users/`. No quedan `interface.ts`, `provider.ts`, `dtos.ts`, `models.ts`, `mappers.ts`, `credentials.ts`, `messages.ts` ni `endpoints.ts` sueltos en `frontend/src/app/users/`.

```bash
test ! -e frontend/src/app/users/endpoints.ts
test -e frontend/src/http/endpoints.ts
```

## 2. Dependencias

```bash
rg -n "users\.(routes|services|interface|provider|schemas|dtos|models|mappers) import" backend
rg -n "@/app/users/(endpoints|provider|interface|dtos|models|mappers|credentials|messages)\"" frontend/src
```

El primer comando no debe encontrar los imports planos antiguos. El segundo tampoco: esas piezas ya no viven en la raíz de la feature. Páginas y componentes no importan el provider ni `httpClient`.

## 3. Compuerta

```bash
make ci
```

Tiene que terminar en verde. Cubre lint, tipos, tests y build del frontend, y ruff, formato y pytest del backend.

## 4. Pantalla

```bash
make up front
```

Abrir la pantalla de acceso:

- El campo detrás de la tarjeta es `#2453FF`.
- La tarjeta es `#F7F9FF`.
- El título y el botón primario son `#111827`. El rótulo del botón se lee en claro.
- Bordes y la acción secundaria usan `#AAB8FF`.
- Etiquetas y descripciones, sobre la tarjeta, son `#5A6DFF`.
- Textos y orden coinciden con el contrato de `specs/001-user-signup-login/contracts/access-ui.md`.
- Forzar esquema oscuro del navegador no devuelve la paleta gris anterior.

Crear una cuenta, entrar, ver la sesión y salir sigue dando el mismo resultado que antes del traslado.
