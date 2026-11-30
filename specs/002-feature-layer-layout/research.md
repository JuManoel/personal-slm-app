# Research: Organización por responsabilidades y catálogo de direcciones

## 1. Mover cada capa a su carpeta, sin partir el servicio

**Decision**: Cada caja del slice que `users` ya usa pasa a ser un directorio. El único servicio existente se mueve entero a un módulo dentro de esa carpeta. No se crean capas vacías ni se parte un archivo en varios servicios.

**Rationale**: La feature de cuentas tiene un solo servicio. En backend se llama cuenta (`AccountService`). En frontend se llama acceso (`accessService`). La constitución pide un módulo por servicio, no un módulo por clase auxiliar. El `provider` del backend junta los adaptadores de esa misma cuenta (Mongo, Argon2, sesión, Vault, Blob). Siguen siendo un servicio y viajan juntos a `provider/account.py`.

**Alternatives considered**: Dejar los archivos sueltos en la raíz hasta que exista un segundo servicio. Se rechaza: la constitución y la spec exigen el corte con el primer servicio. Partir el provider en un archivo por adaptador. Se rechaza: no son servicios distintos y el cambio dejaría de ser un traslado.

## 2. Nombres de módulo

**Decision**: Backend, `account.py` en cada capa. Frontend, `access.ts` en las capas que hoy son un archivo suelto (`interface`, `provider`, `dtos`, `models`, `mappers`). `pages/`, `components/`, `hooks/` y `services/` ya son carpetas y conservan sus nombres de archivo.

**Rationale**: El nombre sigue al servicio que ya existe. Renombrar `AccountService` a `AccessService`, o al revés, no cambia la organización y mezclaría este cambio con un rename.

**Alternatives considered**: Unificar el nombre en los dos lados. Se rechaza por el mismo motivo.

## 3. `credentials.ts` y `messages.ts`

**Decision**: Pasan a `frontend/src/app/users/components/`. No son cajas del slice. Solo los importa el formulario de acceso.

**Rationale**: La raíz de la feature no puede seguir acumulando archivos que no son capas. Esas dos piezas son reglas y textos del formulario, no el servicio ni el puerto.

**Alternatives considered**: Meterlas en `services/`. Se rechaza: el formulario las usa directo y la flecha del slice va de componentes hacia hooks y de ahí al servicio. Un catálogo de textos nuevo, fuera de la feature. Se rechaza: no lo pide la spec y hoy no hay un segundo consumidor.

## 4. Catálogo de direcciones

**Decision**: Un solo módulo, `frontend/src/http/endpoints.ts`. Un objeto. La primera clave es la feature. Debajo se anida por recurso y acción. La hoja es una función sin argumentos mientras la dirección no tenga parámetros. Las tres direcciones actuales quedan así:

- `users.accounts.create()` → `/api/accounts`
- `users.sessions.create()` → `/api/sessions`
- `users.sessions.current()` → `/api/sessions/current`

Solo el provider importa el catálogo y `httpClient`. El catálogo no llama a la red.

**Rationale**: Hoy ninguna de esas direcciones lleva datos de ruta ni de consulta. Inventar argumentos vacíos contradice la constitución: el argumento que no existe no se declara. La anidación ya permite bajar de la feature al recurso y a la acción.

**Alternatives considered**: Tres constantes sueltas en `frontend/src/http/`. Se rechaza: no se puede navegar hacia dentro. Un archivo de endpoints por feature dentro de `frontend/src/app/users/`. Se rechaza: la constitución lo saca de la feature.

## 5. La paleta sustituye la congelación de color de la spec

**Decision**: Este plan cambia los colores de la pantalla de acceso. No cambia textos, orden, campos ni resultados de alta, entrada, sesión y salida.

La spec (FR-013 y SC-004) pedía conservar el aspecto. Quien la pidió dejó los estilos para el paso técnico siguiente y, en este comando, fijó la paleta y el ejemplo [modern-16](https://colorslabs.com/website-templates/modern-16/). Esa entrada de planificación levanta solo la congelación de color.

**Rationale**: La página del ejemplo no entrega CSS ni una guía de roles. El contenido visible es el título de una plantilla de fotografía y la etiqueta «5 colors SaaS». El uso de los cinco colores se decide por ese tipo de plantilla (un campo de color a página completa y un panel claro encima) y por contraste, no copiando una hoja de estilos que no está publicada.

**Alternatives considered**: Mantener FR-013 al pie de la letra y dejar la paleta fuera. Se rechaza: el usuario la definió en este paso, que es el que había reservado. Redibujar la pantalla como un portfolio de fotografía. Se rechaza: la spec conserva textos, orden y una sola tarjeta de acceso.

## 6. Qué pinta cada color

**Decision**:

| Rol | Hex | Dónde |
| --- | --- | --- |
| background | `#2453FF` | Campo de la página, detrás de la tarjeta |
| surface | `#F7F9FF` | Tarjeta, popover y relleno de campos. También el texto que se lea sobre el azul |
| accent | `#111827` | Títulos y botón primario |
| support | `#AAB8FF` | Bordes, anillo de foco y acción secundaria |
| text | `#5A6DFF` | Etiquetas, descripciones y cuerpo sobre la superficie clara |

El rótulo del botón primario va en surface sobre accent. El texto `#5A6DFF` no se pinta sobre el background `#2453FF`: azul sobre azul no se lee. El color de error que ya existe se queda. La paleta no trae un color de fallo y esconder el fallo cambiaría el resultado que la persona ve.

No hay tema oscuro alterno. El bloque que hoy responde a `prefers-color-scheme: dark`, y la clase `.dark`, dejan de devolver la paleta anterior. Los cinco roles mandan en los dos esquemas.

**Rationale**: La plantilla de referencia trabaja con un fondo fuerte y un panel claro. Los tokens de shadcn que ya usa la pantalla (`background`, `card`, `primary`, `border`, `foreground`) alcanzan para mapear esos roles sin componentes nuevos.

**Alternatives considered**: Usar `#5A6DFF` como color de todo el texto, también fuera de la tarjeta. Se rechaza por contraste. Inventar una paleta oscura. Se rechaza: no se pidió un segundo juego. Sustituir el rojo de error por uno de los cinco. Se rechaza: ninguno señala un fallo.

## 7. Guía y diagramas

**Decision**: Se actualiza `AGENTS.md` para que describa carpeta por responsabilidad, módulo por servicio y el catálogo en `frontend/src/http/endpoints.ts`. La página Arquitecture y `docs/mermaid/frontend-slice.md` no se redibujan. La flecha de `endpoints` hacia `provider` sigue siendo cierta. El directorio lo fija la constitución y lo repite la guía.

**Rationale**: La spec pide alinear la guía de trabajo, no reescribir diagramas que siguen mostrando la dependencia.

**Alternatives considered**: Mover la caja `endpoints` fuera del slice en el drawio. Se rechaza: la constitución conserva esa caja como dependencia y solo cambia el directorio.

## 8. Pruebas

**Decision**: Se actualizan los imports de las pruebas que ya existen. No se añaden pruebas de schemas, DTOs, models ni de las cadenas de URL. La compuerta sigue siendo `make ci`. El aspecto se comprueba en la pantalla, no con un test de hex.

**Rationale**: La constitución admite un test que protege una regla de negocio o una traducción no trivial. Afirmar que una función devuelve `"/api/accounts"` no es esa prueba. Los recorridos de acceso ya están cubiertos.

**Alternatives considered**: Un test del catálogo por cada URL. Se rechaza por el principio III.
