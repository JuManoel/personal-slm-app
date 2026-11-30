# Contract: Carpetas de la feature de cuentas

El contrato HTTP de alta y acceso no cambia. Sigue en `specs/001-user-signup-login/contracts/http-api.md`.

Este contrato fija dónde vive cada pieza después del traslado. Un import que apunte a la ruta vieja no cumple.

## Backend

Raíz: `backend/app/users/`.

| Antes | Después |
| --- | --- |
| `routes.py` | `routes/account.py` |
| `services.py` | `services/account.py` |
| `interface.py` | `interface/account.py` |
| `provider.py` | `provider/account.py` |
| `schemas.py` | `schemas/account.py` |
| `dtos.py` | `dtos/account.py` |
| `models.py` | `models/account.py` |
| `mappers.py` | `mappers/account.py` |

Imports que hay que corregir: `backend/app/di.py`, `backend/main.py` y `backend/tests/users/test_account_service.py`.

La raíz de `users` no conserva esos ocho archivos. Cada carpeta nueva tiene `__init__.py` vacío y no reexporta el servicio.

## Frontend

Raíz: `frontend/src/app/users/`.

| Antes | Después |
| --- | --- |
| `interface.ts` | `interface/access.ts` |
| `provider.ts` | `provider/access.ts` |
| `dtos.ts` | `dtos/access.ts` |
| `models.ts` | `models/access.ts` |
| `mappers.ts` | `mappers/access.ts` |
| `credentials.ts` | `components/credentials.ts` |
| `messages.ts` | `components/messages.ts` |
| `endpoints.ts` | desaparece de la feature |

Se quedan donde están: `pages/AccessPage.tsx`, `pages/AccessPage.test.tsx`, `components/AccessForms.tsx`, `hooks/useAccess.ts`, `services/accessService.ts`.

Imports que hay que corregir: el provider, el formulario, el hook, el servicio, `frontend/src/di/users.ts` y cualquier otro archivo que aún importe las rutas viejas.

`pages` y `components` no importan el provider ni el cliente HTTP. El composition root sigue en `frontend/src/di/` y en `backend/app/di.py`.

## Guía

`AGENTS.md` describe este árbol: carpeta por caja, módulo por servicio, direcciones fuera de la feature. La página Arquitecture y el slice de mermaid no se mueven.
