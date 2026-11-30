# Contract: Aspecto de la pantalla de acceso

Textos, orden, campos y resultados no cambian. El contrato de interacción sigue en `specs/001-user-signup-login/contracts/access-ui.md`. Esta revisión solo corrige el color. El uso sale de la vista previa de [modern-16](https://colorslabs.com/website-templates/modern-16/), imagen `https://colorslabs.com/assets/16-wqqg5qix.png`, no del nombre de cada token.

Los hex se aplican en `frontend/src/index.css`. El proyecto usa Tailwind 4 ahí. No se añade `tailwind.config.js`. El export de ColorsLabs solo renombra estos cinco colores.

## Roles

| Rol | Hex | Dónde |
| --- | --- | --- |
| background | `#2453FF` | Relleno de «Entrar» y «Crear cuenta». Marco de la tarjeta. Anillo de foco. El rótulo del botón primario es `#F7F9FF` |
| surface | `#F7F9FF` | Lienzo de la página y relleno de la tarjeta (`--background`, `--bg`, `--card`, `--popover`) |
| accent | `#111827` | Título, etiquetas, descripciones y texto dentro de los campos (`--foreground`, `--card-foreground`, `--text-h`) |
| support | `#AAB8FF` | Borde del campo (`--input`, `--border`). No pinta el lienzo |
| text | `#5A6DFF` | Solo «¿Aún no tienes cuenta? Créala.» y «Ya tengo cuenta» |

## Clases que acompañan el token

- En `frontend/src/app/users/components/AccessForms.tsx`, el botón de mostrar u ocultar contraseña pierde `bg-card text-card-foreground`. Con el lienzo claro, el variante outline basta.
- Esos dos botones de cambio de modo llevan el color `text` `#5A6DFF`. No llevan relleno de marca.

## Prohibido

- Usar `#2453FF` como fondo de toda la página.
- Usar `#111827` como relleno del botón primario.
- Pintar etiquetas, descripciones o el cuerpo con `#5A6DFF`.
- Volver a `#DAE0E7`, `#89A1D1`, `#3C60D7`, `#3648BF` o `#1D3853`.
- Dejar que `prefers-color-scheme: dark` o `.dark` restauren una paleta anterior.
- Cambiar el color de error.
- Añadir navegación, precios, franja, punteado, ondas u otra pantalla. Sigue siendo una tarjeta centrada, con los mismos textos y el mismo orden.
