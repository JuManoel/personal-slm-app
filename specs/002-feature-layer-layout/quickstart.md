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

Abrir la pantalla de acceso y contrastar con `contracts/access-appearance.md`:

- El lienzo y la tarjeta son `#F7F9FF`. La tarjeta tiene marco `#2453FF`.
- El título, las etiquetas y las descripciones son `#111827`.
- «Entrar» y «Crear cuenta» son `#2453FF` con rótulo `#F7F9FF`.
- «¿Aún no tienes cuenta? Créala.» es `#5A6DFF`, sin relleno. Al pulsarla se ve el alta, y «Ya tengo cuenta» vuelve a la entrada con el mismo azul de texto.
- El botón de mostrar contraseña no es un cuadrado azul.
- Textos y orden coinciden con el contrato de `specs/001-user-signup-login/contracts/access-ui.md`.
- Forzar esquema oscuro del navegador no cambia estos colores.

Crear una cuenta, entrar, ver la sesión y salir sigue dando el mismo resultado que antes del traslado.
