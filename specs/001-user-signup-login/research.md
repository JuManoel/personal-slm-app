# Research: Alta y acceso de cuentas

Decisiones para cerrar el plan. No queda ningún `NEEDS CLARIFICATION` en `plan.md`.

## Contraseña

**Decision**: Argon2id mediante `argon2-cffi`. Parámetros OWASP para uso interactivo: 19 MiB de memoria, 2 iteraciones, paralelismo 1. El servicio nunca ve ni guarda la contraseña en claro. El hash incluye su propio sal y sus parámetros.

**Rationale**: Es el protocolo recomendado hoy para contraseñas. El hash no se puede revertir a la contraseña escrita. Cabe en una petición de alta o de acceso.

**Alternatives considered**: bcrypt sigue siendo aceptable y más simple de operar, pero Argon2id resiste mejor un ataque con GPU. PBKDF2 queda atrás. SHA-256 solo, aunque sea con sal, no sirve para contraseñas.

Si el nombre no existe, el acceso igual verifica contra un hash de relleno. Así la respuesta no adelanta, por tiempo, que la cuenta falta. El texto de error es el mismo en ambos casos.

## Nombre único

**Decision**: Se guarda `username` con las mayúsculas de la primera alta, ya recortado. `username_key` es ese nombre en `casefold()` tras NFKC. Un índice único de Mongo sobre `username_key` rechaza la segunda alta, también si las dos llegan a la vez. El código de duplicado se traduce a «nombre ocupado». No se hace un `find` previo como garantía.

**Rationale**: «Ana» y «ana» son la misma cuenta. «José» y «Jose» no lo son, porque `casefold` no quita tildes. El índice es la restricción que el spec pide y que una comprobación en memoria no cumple.

**Alternatives considered**: Índice único sobre el nombre tal cual, que dejaría crear `Ana` y `ana`. Un lock de aplicación, que no sobrevive a dos procesos.

El nombre, tras recortar, tiene de 3 a 32 caracteres y solo letras Unicode, números y guion bajo.

## Día de nacimiento

**Decision**: Se transporta y se guarda como texto `YYYY-MM-DD`. No es un instante. En el cliente, `<input type="date">` ya entrega ese texto. Se interpreta con `Temporal.PlainDate`. Si `Temporal` no existe, se carga `temporal-polyfill` con `import()` y se asigna a `globalThis.Temporal`. No se construye un `Date` a partir del string. En el servidor, `datetime.date.fromisoformat` rechaza el 31 de febrero. Se rechaza una fecha posterior a mañana en UTC, porque «hoy» en UTC+14 puede ser el día siguiente en UTC. Hoy en el calendario de la persona sigue siendo válido.

**Rationale**: Un `Date` a medianoche UTC se ve como el día anterior al oeste de UTC. El spec pide el día en que nació, no una hora.

**Alternatives considered**: BSON datetime, que vuelve a mezclar zona y calendario. Un date picker propio, que reimplementa lo que el control nativo ya hace. `Temporal` sin polyfill, que deja fuera a Safari.

## Sesión

**Decision**: Cookie `slm_session`, `HttpOnly`, `SameSite=Lax`, `Path=/`, sin `Max-Age` ni `Expires`. El valor es un identificador opaco. El servidor guarda la sesión en Mongo y la borra al cerrarla. Al entrar se crea una sesión nueva. `Secure` solo cuando el origen es HTTPS. En Compose local el origen es HTTP, así que la cookie no lleva `Secure`.

El navegador no llama a `:8000`. Nginx, y el proxy de Vite, sirven `/api` en el mismo origen que la SPA. No hace falta CORS.

**Rationale**: El spec pide sesión hasta cerrarla o hasta terminar la visita, y no pide «recordarme». Una cookie de sesión del navegador cumple las dos cosas. Orígenes distintos (`localhost:8080` y `localhost:8000`) impedirían una cookie `Lax` usable.

**Alternatives considered**: JWT en `localStorage`, que sobrevive al cierre del navegador y queda al alcance de script. JWT en cookie con caducidad larga, que es un «recordarme» no pedido.

## Espacio de secretos y carpeta

**Decision**: El identificador del espacio es HMAC-SHA256 del `username_key`, con un pepper de servidor (`SCOPE_PEPPER`). El path de Vault es `accounts/{hmac}`. Al reservar se escribe el secreto `scope` con el valor `{"ready": true}`. Ese valor no contiene el nombre. No se crea un hueco de proveedor.

En Blob, contenedor `accounts` y blob vacío `{username}/.keep`, con el nombre tal como quedó guardado.

Las dos reservas son idempotentes. Si una lanza, el servicio registra el fallo y devuelve la cuenta creada. La persona entra igual.

El arranque usa el token de bootstrap de Vault una sola vez, para asegurar una policy del prefijo `accounts/` y un token de runtime. Las peticiones usan ese token. No usan el token root. La policy no alcanza otros mounts.

**Rationale**: Vault y Blob no tienen carpetas de disco. Un prefijo basta y se puede dejar un marcador vacío. HMAC evita que el path sea un SHA-256 adivinable de un nombre corto. El spec dice que el identificador no muestra el nombre y que el fallo no tumba el alta.

**Alternatives considered**: SHA-256 del nombre, reversible por diccionario en nombres de 3 a 32 caracteres. No reservar nada hasta que exista un proveedor, que contradice el alta. Hacer fallar el alta, que contradice la prioridad baja.

La excepción de una credencial compartida está en el plan, sección Complexity Tracking.

## Mongo sin root

**Decision**: El healthcheck y el bootstrap siguen con el usuario root de `MONGO_INITDB_*`. Un script de inicio crea `slm_app` con `readWrite` solo sobre la base `slm`. `MONGO_URI` del backend usa `slm_app`. El provider asegura el índice único al arrancar, para que también exista fuera de un volumen nuevo.

**Rationale**: La constitución prohíbe que la identidad de runtime sea root. El root solo crea el usuario de la aplicación.

**Alternatives considered**: Seguir con la URI actual de root. Cumple el Compose de hoy y rompe el principio en cuanto la aplicación lee cuentas.

## Pantalla y color

**Decision**: Una sola página, sin router. Dos formularios que no están anidados. Solo uno está montado. El enlace «¿Aún no tienes cuenta? Créala.» es un `button type="button"`.

Tokens en `frontend/src/index.css`, que es el CSS de shadcn:

| Token | Color | Uso |
| --- | --- | --- |
| background | `#DAE0E7` | Fondo de página |
| secondary | `#89A1D1` | Relleno de tarjeta. El texto encima es `#1D3853` (contraste 4.64:1). No es texto ni borde sobre el fondo |
| primary | `#3C60D7` | Botón principal. El texto del botón es blanco (contraste 5.46:1) |
| border, input, ring | `#3648BF` | Borde y foco sobre `#DAE0E7` (contraste 5.57:1). `#89A1D1` sobre ese fondo se queda en 1.95:1 y no marca el control |
| foreground | `#1D3853` | Texto sobre el fondo (contraste 9.06:1). En esquema oscuro, este color pasa a ser el fondo y `#DAE0E7` el texto |

El estado de error lleva texto, no solo color. El foco usa `:focus-visible` y no se quita el outline. `color-scheme` y `accent-color: #3C60D7` tiñen el control de fecha nativo. No hay degradado, brillo ni sombra violeta del scaffold de Vite.

El esquema oscuro, si el sistema lo pide, usa las mismas cinco tintas. Fondo `#1D3853`, texto `#DAE0E7`. No se conserva el acento púrpura actual.

**Rationale**: La persona pidió una plataforma sobria en esos azules. shadcn ya consume esas variables. Recolorear el scaffold evita un tema paralelo.

**Alternatives considered**: Un date picker de calendario propio. Un tema oscuro neón aparte. Dejar el CSS de Vite junto a la pantalla de acceso.

## Formas de validar en el cliente

**Decision**: Las reglas de verdad están en el servicio. El cliente muestra los códigos que devuelve el API y, además, `required`, `minlength` y `maxlength`. El error visual usa `:user-invalid`, no `:invalid`. `aria-invalid` empieza en `false` y pasa a `true` solo cuando el campo coincide con `:user-invalid` o cuando el servidor rechaza el envío. El fallo del servidor mueve el foco al primer campo inválido. El botón de envío no nace deshabilitado. Se deshabilita solo mientras la petición válida está en curso.

Autocompletado estable: nombre con `autocomplete="username"`, `autocapitalize="none"`, `autocorrect="off"` y `spellcheck="false"`. Contraseña del alta con `autocomplete="new-password"`. Contraseña del acceso con `autocomplete="current-password"`. Se puede pegar. Un botón `type="button"` con `aria-pressed` muestra u oculta la contraseña. No hay segundo campo de contraseña. El día usa `autocomplete="bday"`.

**Rationale**: El navegador no es la barrera de integridad. Sí es la que evita marcar vacío un campo que la persona aún no tocó, y la que permite al gestor de contraseñas distinguir alta y acceso.

**Alternatives considered**: Validar solo al teclear. Deshabilitar el botón hasta que el formulario sea válido. Pedir la contraseña dos veces.

## API asíncrona

**Decision**: Toda la API se declara `async def`. Eso incluye `routes`, `services`, `interface` y `provider` de cuentas, y también `/` y `/health`. Los mappers y las funciones puras, como las reglas de la contraseña, siguen siendo síncronas.

Mongo usa `AsyncMongoClient` de PyMongo 4.18 (`from pymongo import AsyncMongoClient`). Blob usa `azure.storage.blob.aio.BlobServiceClient`. Las llamadas se esperan con `await`. No se usa el cliente síncrono de ninguno de los dos.

`hvac` y Argon2id solo publican API síncrona. El método del `provider` sigue siendo `async def` y la llamada sale del event loop con `asyncio.to_thread`. El servicio no importa esos clientes.

Los tests del servicio son corrutinas. Hace falta `pytest-asyncio` en el grupo dev.

**Rationale**: La constitución 1.1.0 exige el camino asíncrono de la ruta al cliente. PyMongo ya trae cliente asyncio, así que Motor sería un segundo driver. Un `def` de ruta, o un `await` de código bloqueante dentro de `async def`, deja el event loop parado.

**Alternatives considered**: Dejar las rutas en `def` y fiarse del threadpool de FastAPI. Queda fuera de la constitución. Motor, que duplica el driver que PyMongo ya ofrece. Llamar a `hvac` o a Argon2 directamente dentro de `async def`, que bloquea el loop.
