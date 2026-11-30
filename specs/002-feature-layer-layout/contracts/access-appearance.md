# Contract: Aspecto de la pantalla de acceso

Textos, orden, campos y resultados no cambian. El contrato de interacción sigue en `specs/001-user-signup-login/contracts/access-ui.md`. Cambian los colores, en `frontend/src/index.css`, sobre los tokens que la pantalla ya consume.

## Roles

| Rol pedido | Hex | Token |
| --- | --- | --- |
| background | `#2453FF` | Fondo de la página (`--background`, `--bg`) |
| surface | `#F7F9FF` | Tarjeta, popover y relleno (`--card`, `--popover`). Texto que se lea sobre el azul |
| accent | `#111827` | Título y botón primario (`--primary`, `--text-h`). El rótulo del botón primario es surface |
| support | `#AAB8FF` | Borde, anillo y acción secundaria (`--border`, `--input`, `--ring`, `--secondary`) |
| text | `#5A6DFF` | Cuerpo, etiquetas y descripción sobre la superficie (`--card-foreground`, `--text`) |

## Prohibido

- Pintar `#5A6DFF` encima de `#2453FF`.
- Volver a `#DAE0E7`, `#89A1D1`, `#3C60D7`, `#3648BF` o `#1D3853` en esta pantalla.
- Dejar que `prefers-color-scheme: dark` o `.dark` restauren esa paleta anterior.
- Cambiar el color de error ya usado para un fallo de campo o de acceso.
- Añadir degradados, un layout de portfolio o componentes nuevos para lograr el color.

La pantalla sigue siendo una tarjeta centrada, con los mismos textos y el mismo orden.
