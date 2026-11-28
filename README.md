# SLM

Plataforma para gestionar modelos de lenguaje y usarlos desde un mismo sitio. Cubre modelos locales, con Ollama o Hugging Face, y modelos por API: GPT, Grok, Gemini, Anthropic y otros proveedores.

`compose.yaml` levanta la aplicación y la infraestructura local: MongoDB, Vault y un emulador de Azure Blob Storage.

## Estado

El código de aplicación es un esqueleto. El backend responde en `/` y `/health`. El frontend es el scaffold de Vite con React 19. Proveedores, claves, modelos, chat, conversaciones y métricas están descritos en los diagramas y todavía no tienen pantallas ni endpoints.

El backend ya declara los clientes de OpenAI, Google GenAI, Anthropic, Ollama, Transformers y PyMongo.

## Arquitectura

El navegador entra por el frontend. Nginx sirve la SPA. El backend es quien habla con el resto:

| Pieza | Rol |
| --- | --- |
| Frontend | React 19, Vite, servido por Nginx |
| Backend | FastAPI, Python 3.13 |
| MongoDB | Usuarios, proveedores, modelos, chats y mensajes |
| Vault | Claves de los proveedores de pago |
| Blob Storage | Contenido generado (texto, imagen, audio) |
| Proveedor LLM | Ollama, Hugging Face, Gemini, GPT, Grok y el resto |

Ollama no entra en este Compose: corre en el host cuando se usan modelos locales. Los modelos de Hugging Face se cargan en el proceso del backend.

Los diagramas editables están en [`docs/drawio/schema.drawio`](docs/drawio/schema.drawio). El índice y las copias en Mermaid están en [`docs/README.md`](docs/README.md).

## Requisitos

| Herramienta | Para qué | Versión |
| --- | --- | --- |
| Docker | Levantar el stack | Compose v2 |
| Python y [uv](https://docs.astral.sh/uv/) | Backend en local y en CI | `>= 3.13` |
| Node y pnpm | Frontend en local y en CI | Node `>= 22` |

MongoDB, Vault y Blob Storage los levanta Compose. No hace falta instalarlos en el host.

## Levantar el stack

Desde la raíz del repo:

```bash
make up
```

Construye frontend y backend y arranca también MongoDB, Vault y Blob Storage.

- `make up back` arranca el backend y la infraestructura.
- `make up front` arranca el frontend y, por dependencia, el backend y la infraestructura.
- `make docker compose` solo construye las imágenes de la aplicación.

Para parar, sin borrar datos:

```bash
docker compose down
```

`docker compose down -v` borra los volúmenes de MongoDB y del blob.

## Servicios

| Servicio | Imagen | Dirección en el host |
| --- | --- | --- |
| frontend | build de `./frontend` (Nginx 1.27) | http://localhost:8080 |
| backend | build de `./backend` | http://localhost:8000 (`/health`) |
| mongo | `mongo:9.0.8` | `127.0.0.1:27017` |
| vault | `hashicorp/vault:2.2.2` | http://127.0.0.1:8200 (UI en `/ui`) |
| blob | `mcr.microsoft.com/azure-storage/azurite:3.38.0` | http://127.0.0.1:10000 |

Dentro de la red de Compose los nombres son `mongo`, `vault` y `blob`. Los puertos de la infraestructura quedan atados a localhost.

Vault arranca en modo desarrollo: un nodo, sin TLS, secretos en memoria. Al recrear el contenedor hay que volver a cargarlos. MongoDB y el blob persisten en los volúmenes `mongo-data` y `blob-data`.

## Variables

Los valores por defecto bastan para `make up`. Para cambiarlos:

```bash
cp .env.example .env
```

| Variable | Valor local | Uso |
| --- | --- | --- |
| `MONGO_INITDB_ROOT_USERNAME` | `slm` | Usuario root de Mongo |
| `MONGO_INITDB_ROOT_PASSWORD` | `slm` | Contraseña root |
| `MONGO_INITDB_DATABASE` | `slm` | Base inicial |
| `VAULT_DEV_ROOT_TOKEN` | `dev-only-token` | Token root del modo dev |
| `AZURE_STORAGE_CONNECTION_STRING` | cuenta pública de Azurite | Blob que recibe el backend |

El backend recibe `MONGO_URI`, `VAULT_ADDR`, `VAULT_TOKEN` y `AZURE_STORAGE_CONNECTION_STRING`. Todavía no abre esas conexiones.

La cuenta de Azurite es la de desarrollo que publica Microsoft (`devstoreaccount1`). No es una credencial de Azure.

Desde el host, Mongo se abre con:

```text
mongodb://slm:slm@127.0.0.1:27017/slm?authSource=admin
```

El blob, desde el host, escucha en `http://127.0.0.1:10000/devstoreaccount1`. Desde el backend el endpoint es `http://blob:10000/devstoreaccount1`.

## Desarrollo

Infraestructura en Docker y las apps en el host:

```bash
docker compose up mongo vault blob
```

Backend:

```bash
cd backend
uv sync --group dev
uv run uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Frontend:

```bash
cd frontend
pnpm install
pnpm dev
```

Dependencias solo con el gestor de cada lado: `uv` en `backend/` y `pnpm` en `frontend/`.

## Comprobaciones

```bash
make ci
make ci front
make ci back
```

El frontend pasa lint, tipos, tests y build. El backend pasa Ruff y pytest con cobertura mínima del 70 %.

## Documentación

Índice, diagramas y el procedimiento para los manuales de cada feature: [`docs/README.md`](docs/README.md).
