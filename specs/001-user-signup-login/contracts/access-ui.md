# Contrato de pantalla: acceso y alta

Una sola página. Sin router. El texto visible del alta es «¿Aún no tienes cuenta? Créala.»

## Acceso

Formulario con nombre, contraseña y el botón «Entrar».

| Control | Atributos |
| --- | --- |
| Nombre | `name="username"`, `autocomplete="username"`, `autocapitalize="none"`, `autocorrect="off"`, `spellcheck="false"`, `required`, `minlength="3"`, `maxlength="32"` |
| Contraseña | `type="password"`, `autocomplete="current-password"`, `required`, `minlength="8"`, `maxlength="128"`. Se puede pegar |
| Mostrar contraseña | `button type="button"` con `aria-pressed`. No envía el formulario |
| Envío | `button type="submit"` con el texto «Entrar» |

El botón de envío no empieza deshabilitado. Queda deshabilitado solo mientras la petición aceptada está en curso.

## Alta

El botón de la invitación no es un enlace de navegación. Cambia a este formulario y se puede volver al acceso sin guardar.

| Control | Atributos |
| --- | --- |
| Nombre | Igual que en el acceso. La ayuda visible dice «De 3 a 32 caracteres» y no depende del placeholder |
| Contraseña | `autocomplete="new-password"`. La ayuda visible lista las cuatro clases y la prohibición de espacios |
| Día | `input type="date"`, `name="birth_date"`, `autocomplete="bday"`, `required` |
| Envío | Texto «Crear cuenta» |

No hay segundo campo de contraseña. Los dos formularios no se anidan. El que no está en uso no está en el tabulador.

## Errores

El estilo de error usa `:user-invalid`, no `:invalid`, para no marcar un campo vacío al cargar. `aria-invalid` nace en `false`. Pasa a `true` cuando el campo coincide con `:user-invalid`, o cuando el servidor rechaza el envío. El mensaje va en `aria-describedby` y en texto, no solo en color. Un envío inválido mueve el foco al primer campo con error.

El acceso fallido muestra una sola frase: «El nombre o la contraseña no son correctos.» No distingue los dos casos.

El nombre ocupado se explica en el campo nombre. Cada código de contraseña se traduce a una frase de esa regla.

## Sesión abierta

Se ve el `username` guardado y el botón «Cerrar sesión». No hay listado de cuentas, roles, edición ni recuperación. No se muestra la contraseña ni el día de nacimiento de otra persona. El día propio no hace falta en esta pantalla. Sigue guardado.

## Aspecto

Fondo `#DAE0E7`, texto `#1D3853`, botón `#3C60D7` con texto blanco, borde y foco `#3648BF`. `#89A1D1` solo rellena la tarjeta, con el texto `#1D3853` encima. No se usa como borde ni como texto sobre el fondo, porque ahí el contraste se queda por debajo de 3:1. Plano. Sin degradado, sin brillo y sin el violeta del scaffold. El control de fecha nativo hereda `accent-color` y `color-scheme`. Los componentes son Card, Field, Input y Button de shadcn. El layout del formulario es FieldGroup con Field, no una pila de `div` con `space-y`.
