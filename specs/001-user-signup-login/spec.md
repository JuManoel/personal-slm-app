# Feature Specification: Alta y acceso de cuentas

**Feature Branch**: `001-user-signup-login`

**Created**: 2026-11-29

**Status**: Draft

**Input**: User description: "Para esa app vamos empezar con la parte de gestion de usuarios. se requiere que un usuario tenga como atributos, username (unique), password (size 8, 1 upper, 1 low, 1 special character), dia que nascio. en esta app no vamos tener esa cuestion de roles. por eso nos podemos relajar en esa parte. y la parte de creacion sera en el mismo login, algo como: aun no tienes cuenta? creala. la contraseña debe estar hasheada con un protocolo seguro. y debemos crear un index unique para el user name."

## Clarifications

### Session 2026-11-30

- Q: ¿La contraseña debe incluir al menos un número? → A: Sí, al menos un número
- Q: ¿Puede la contraseña contener espacios? → A: No; ningún espacio ni otro carácter en blanco
- Q: Tras crear la cuenta, ¿se reserva un espacio de secretos y una carpeta de archivos? → A: Sí, con prioridad baja. Si no se puede, el alta sigue adelante.
- Q: ¿Cómo se identifican ese espacio y esa carpeta? → A: Secretos: forma irrecuperable del nombre y, dentro, un hueco por proveedor futuro. Archivos: carpeta con el nombre de usuario.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Crear la cuenta desde el acceso (Priority: P1)

Una persona llega a la pantalla de acceso. No tiene cuenta. En esa misma pantalla ve la invitación «¿Aún no tienes cuenta? Créala.» y abre el alta sin ir a otra parte de la aplicación. Indica un nombre de usuario, una contraseña y el día en que nació. Si los datos cumplen las reglas, la cuenta queda creada y la persona entra como ella misma.

**Why this priority**: Sin una cuenta no hay persona reconocida. El resto de la aplicación depende de saber quién entra. El alta vive en el acceso para no pedir un recorrido aparte.

**Independent Test**: Con la aplicación vacía de esa persona, se completa el alta con datos válidos y se comprueba que queda una sola cuenta a su nombre y que entra en ella.

**Acceptance Scenarios**:

1. **Given** que no hay una sesión abierta, **When** la persona abre el acceso, **Then** ve el formulario de entrada y la invitación «¿Aún no tienes cuenta? Créala.».
2. **Given** la invitación, **When** la persona elige crear la cuenta, **Then** el alta pide nombre de usuario, contraseña y día de nacimiento en esa misma pantalla de acceso, y puede volver a la entrada sin crear nada.
3. **Given** el alta, **When** envía un nombre libre, una contraseña que cumple las reglas y un día de nacimiento pasado o de hoy, **Then** la cuenta queda guardada, la persona entra como esa cuenta y solo ve la suya.
4. **Given** el alta, **When** la contraseña tiene menos de 8 caracteres, le falta una mayúscula, una minúscula, un número o un carácter que no es letra ni número, o contiene un espacio u otro blanco, **Then** la cuenta no se crea y se indica qué regla falló.
5. **Given** el alta, **When** la contraseña tiene al menos 8 caracteres, una mayúscula, una minúscula, un número, un carácter que no es letra ni número, y ningún espacio ni blanco, **Then** la contraseña se acepta.
6. **Given** el alta, **When** falta el día de nacimiento, no es una fecha real o es posterior a hoy, **Then** la cuenta no se crea.
7. **Given** el alta, **When** el nombre está vacío, son solo espacios, o tiene menos de 3 o más de 32 caracteres al recortar los extremos, **Then** la cuenta no se crea.
8. **Given** que ya existe la cuenta «Ana», **When** otra persona intenta crear «ana» o « Ana », **Then** el alta se rechaza, se explica que el nombre está ocupado y sigue existiendo una sola cuenta.
9. **Given** dos altas a la vez con el mismo nombre y datos válidos por lo demás, **When** ambas terminan, **Then** queda exactamente una cuenta con ese nombre y la otra persona recibe el aviso de nombre ocupado.
10. **Given** un alta válida, **When** se revisa lo que quedó guardado de esa cuenta, **Then** la contraseña escrita no aparece y no se puede reconstruir a partir de lo guardado.

---

### User Story 2 - Volver a entrar (Priority: P2)

Una persona que ya tiene cuenta vuelve a la pantalla de acceso, escribe su nombre y su contraseña, y entra otra vez como ella misma. Si los datos no coinciden, no entra.

**Why this priority**: El alta sirve de poco si la persona no puede regresar. Entrar es el segundo paso, y se puede probar con una cuenta ya creada.

**Independent Test**: Con una cuenta ya existente, se entra con el nombre y la contraseña correctos. Con datos incorrectos, el acceso no se abre y el aviso no revela cuál de los dos falló.

**Acceptance Scenarios**:

1. **Given** una cuenta existente, **When** la persona escribe su nombre y su contraseña, **Then** entra como esa cuenta y solo ve la suya.
2. **Given** la cuenta «Ana», **When** escribe «ana» y la contraseña correcta, **Then** entra en la misma cuenta.
3. **Given** una cuenta existente, **When** la contraseña es incorrecta, **Then** no entra y el aviso es el mismo que si el nombre no existiera.
4. **Given** un nombre que no tiene cuenta, **When** intenta entrar, **Then** no entra y el aviso es el mismo que con una contraseña incorrecta.
5. **Given** el acceso, **When** la persona entra bien, **Then** el día de nacimiento no se pide ni se usa como credencial.

---

### User Story 3 - Cerrar la sesión y no ver a los demás (Priority: P3)

La persona que ya entró puede cerrar la sesión. A partir de ese momento hace falta volver a identificarse. Mientras está dentro, no puede ver ni elegir otras cuentas. No hay tipos de cuenta ni permisos distintos.

**Why this priority**: Cerrar la sesión evita dejar la cuenta abierta en un dispositivo compartido. No ver otras cuentas evita un directorio de personas. Ambas se pueden probar sin roles ni administración.

**Independent Test**: Con una sesión abierta, se cierra y se comprueba que vuelve el acceso. Desde esa sesión no aparece ninguna otra cuenta ni un selector de permisos.

**Acceptance Scenarios**:

1. **Given** una sesión abierta, **When** la persona cierra la sesión, **Then** vuelve a la pantalla de acceso y ya no puede ver su cuenta hasta entrar de nuevo.
2. **Given** una sesión abierta, **When** la persona busca otras cuentas o un cambio de permisos, **Then** no hay listado de cuentas ni roles.
3. **Given** dos cuentas distintas, **When** una persona entra en la suya, **Then** no puede ver el nombre, la contraseña ni el día de nacimiento de la otra.
4. **Given** una sesión abierta, **When** la persona busca editar la cuenta, cambiar o recuperar la contraseña, borrar la cuenta o buscar a otra persona, **Then** esas acciones no están disponibles.

---

### User Story 4 - Reservar el espacio privado (Priority: P4)

Después de un alta válida, y solo si se puede, la cuenta queda con un espacio propio para secretos futuros y una carpeta propia para archivos. La persona no llena nada más ni ve un paso extra. Si no se puede reservar, la cuenta se crea igual y la persona entra.

**Why this priority**: Entrar ya tiene valor sin este paso. El espacio y la carpeta dejan separado, desde el primer día, lo que más adelante será de esa persona. Por eso va detrás del alta, del acceso y del cierre de sesión.

**Independent Test**: Con el almacén de secretos y el de archivos disponibles, un alta válida deja un espacio de secretos y una carpeta. Si no se pueden reservar, la misma alta crea la cuenta y la persona entra.

**Acceptance Scenarios**:

1. **Given** un alta válida y ambos almacenes disponibles, **When** la cuenta queda creada, **Then** existe un solo espacio de secretos de esa cuenta, identificado con una forma del nombre que no se puede volver a leer, y una sola carpeta de archivos con el nombre de usuario guardado.
2. **Given** ese espacio recién reservado, **When** se revisa, **Then** todavía no hay un hueco de proveedor dentro, porque esta entrega no tiene proveedores.
3. **Given** las cuentas «José» y «Jose», **When** las dos se crean con los almacenes disponibles, **Then** cada una tiene su espacio de secretos y su carpeta, y ninguna ve los de la otra.
4. **Given** la cuenta «Ana», **When** alguien intenta otra alta como «ana», **Then** no aparece un segundo espacio ni una segunda carpeta, porque la segunda alta no crea otra cuenta.
5. **Given** un alta válida y un almacén que no puede reservar el espacio, **When** la persona termina el alta, **Then** la cuenta existe, la persona entra y el alta no se muestra como fallida por ese motivo.

---

### Edge Cases

- El nombre «Ana» y «ana» son la misma cuenta. «José» y «Jose» son nombres distintos.
- Los espacios al inicio o al final del nombre no crean otra cuenta. Un espacio o cualquier blanco dentro de la contraseña no se quita: la contraseña se rechaza.
- Una contraseña de exactamente 8 caracteres que cumple las cuatro clases (mayúscula, minúscula, número y carácter especial) y no tiene blancos es válida. Una de 7 no lo es, aunque cumpla las cuatro clases.
- Un carácter especial es cualquiera que no sea letra, número ni blanco. La letra «Ñ» cuenta como letra. Un espacio, un tabulador o un salto de línea no cuenta como carácter especial.
- La fecha 31 de febrero, o cualquier fecha que no exista, se rechaza. La fecha de hoy se acepta. Una fecha futura no.
- Si dos personas eligen el mismo nombre al mismo tiempo, solo una cuenta se guarda.
- Quien pueda leer las cuentas guardadas no puede reconstruir la contraseña ni encontrarla escrita tal cual.
- Un aviso de entrada fallida no dice si el nombre existe.
- El alta no se completa si falta uno de los tres datos: nombre, contraseña o día de nacimiento.
- Reservar el espacio de secretos o la carpeta no pide datos nuevos. Si uno de los dos almacenes no puede reservarlo, la cuenta permanece y la persona entra. La parte que sí se pudo reservar puede quedar creada.
- «Ana» y «ana» comparten el mismo espacio y la misma carpeta, porque son la misma cuenta. El identificador del espacio de secretos no muestra el nombre. La carpeta de archivos sí usa el nombre tal como quedó guardado en la cuenta.
- En el alta no se crea un hueco por proveedor. Ese hueco queda para cuando exista un proveedor, dentro del espacio de esa persona.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema MUST mostrar, en la pantalla de acceso, la invitación «¿Aún no tienes cuenta? Créala.» y MUST permitir abrir y cancelar el alta sin salir de esa pantalla.
- **FR-002**: El sistema MUST crear una cuenta solo con nombre de usuario, contraseña y día de nacimiento. MUST NOT pedir correo, rol ni otros datos en esta entrega.
- **FR-003**: El sistema MUST tratar el nombre como obligatorio, único sin distinguir mayúsculas y sin contar los espacios de los extremos. Tras recortar, MUST tener entre 3 y 32 caracteres y MUST contener solo letras, números y guion bajo.
- **FR-004**: El sistema MUST impedir que existan dos cuentas con el mismo nombre, también cuando las dos altas ocurren a la vez. La segunda MUST rechazarse con el aviso de que el nombre está ocupado, y MUST NOT quedar guardada.
- **FR-005**: El sistema MUST rechazar una contraseña que tenga menos de 8 caracteres, que le falte una mayúscula, una minúscula, un número o un carácter que no sea letra ni número, o que contenga un espacio u otro carácter en blanco. MUST indicar cuál de esas reglas falló. MUST NOT aceptar una contraseña de más de 128 caracteres. MUST NOT quitar espacios para volver válida una contraseña.
- **FR-006**: El sistema MUST guardar la contraseña solo de forma que no se pueda volver a leer. MUST NOT guardar ni mostrar la contraseña escrita por la persona. El acceso MUST comprobar la contraseña contra esa forma protegida y MUST NOT devolver la contraseña original.
- **FR-007**: El sistema MUST permitir entrar con el nombre y la contraseña de una cuenta ya creada, sin distinguir mayúsculas en el nombre. Tras un alta válida, la persona MUST quedar dentro de esa cuenta sin repetir la contraseña.
- **FR-008**: El sistema MUST usar el mismo aviso cuando el nombre no existe y cuando la contraseña es incorrecta. Ese aviso MUST NOT indicar cuál de los dos falló.
- **FR-009**: El sistema MUST tratar todas las cuentas con la misma capacidad. MUST NOT definir, asignar ni consultar roles o permisos distintos.
- **FR-010**: Una persona con sesión abierta MUST poder ver solo su propia cuenta. MUST NOT ver el nombre, la contraseña ni el día de nacimiento de otra cuenta, ni un listado de cuentas.
- **FR-011**: El sistema MUST exigir un día de nacimiento que sea una fecha real y que no sea posterior a hoy. MUST NOT usar ese día como credencial de acceso ni como filtro de edad.
- **FR-012**: El sistema MUST permitir cerrar la sesión. Tras cerrarla, MUST exigir un nuevo acceso para volver a ver la cuenta.
- **FR-013**: El sistema MUST NOT ofrecer, en esta entrega, editar la cuenta, cambiar o recuperar la contraseña, borrar la cuenta ni buscar personas.
- **FR-014**: Tras un alta válida, si el almacén de secretos está disponible, el sistema MUST reservar un solo espacio de secretos para esa cuenta. El identificador MUST ser una forma irrecuperable del nombre canónico (el mismo nombre con el que se entra, sin distinguir mayúsculas). MUST NOT mostrar el nombre en ese identificador. MUST NOT crear en esta entrega un hueco de proveedor. Otra cuenta MUST NOT ver ni usar ese espacio.
- **FR-015**: Tras un alta válida, si el almacén de archivos está disponible, el sistema MUST reservar una sola carpeta para esa cuenta, con el nombre de usuario tal como quedó guardado. Otra cuenta MUST NOT ver ni usar esa carpeta.
- **FR-016**: Si el espacio de secretos o la carpeta no se pueden reservar, el sistema MUST crear la cuenta igual y MUST dejar entrar a la persona. MUST NOT presentar el alta como fallida por ese motivo.

### Key Entities *(include if feature involves data)*

- **Cuenta**: La identidad de una persona en la aplicación. Tiene un nombre de usuario único, una contraseña guardada de forma irrecuperable y el día de nacimiento. No tiene rol. Cada persona tiene una sola cuenta en esta entrega, y las actividades futuras de esa persona pertenecerán a esa cuenta.
- **Espacio de secretos**: Lugar privado de la cuenta para secretos futuros. Se identifica con una forma irrecuperable del nombre. En el alta no contiene proveedores. Más adelante, cada proveedor ocupa un hueco dentro de ese espacio.
- **Carpeta de archivos**: Lugar privado de la cuenta para archivos futuros. Hay una por cuenta y lleva el nombre de usuario guardado. En el alta puede estar vacía.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Una persona con datos válidos completa el alta y queda dentro de su cuenta en menos de 2 minutos.
- **SC-002**: El 100 % de los intentos de alta con un nombre ya usado se rechazan y no dejan una segunda cuenta, incluidas las dos altas simultáneas con el mismo nombre.
- **SC-003**: El 100 % de las contraseñas que incumplen una regla se rechazan, con indicación de la regla, y no crean cuenta. Eso incluye las que no tienen un número y las que contienen un espacio u otro blanco.
- **SC-004**: En una revisión de las cuentas guardadas, ninguna contraseña almacenada es igual a la que la persona escribió, y a partir de lo guardado no se puede obtener la contraseña original.
- **SC-005**: Al menos el 95 % de las personas que traen datos válidos completan el alta en el primer intento.
- **SC-006**: El 100 % de los accesos con nombre desconocido o contraseña incorrecta muestran el mismo aviso y no abren una cuenta.
- **SC-007**: Una persona dentro de su cuenta no puede ver datos de otra cuenta en ninguno de los recorridos de esta entrega. Tras cerrar la sesión, hace falta identificarse de nuevo para ver la propia.
- **SC-008**: Con los dos almacenes disponibles, el 100 % de las altas válidas dejan un espacio de secretos y una carpeta de archivos para esa cuenta, sin un hueco de proveedor.
- **SC-009**: Si un almacén no puede reservar su parte, el 100 % de las altas con datos válidos terminan igual, la persona entra y el alta no se muestra como fallida.

## Assumptions

- «Size 8» de la contraseña se interpreta como longitud mínima de 8, no como longitud exacta. El máximo es 128 caracteres para acotar lo que una persona puede pegar.
- La contraseña exige al menos un número, además de una mayúscula, una minúscula y un carácter especial. Un carácter especial es cualquiera que no sea letra, número ni blanco. Las letras incluyen letras con tilde o eñe. Un espacio, un tabulador o un salto de línea invalida la contraseña y no se elimina para aceptarla.
- El nombre de usuario se compara sin distinguir mayúsculas y sin los espacios de los extremos. Las tildes distinguen nombres: «José» y «Jose» pueden ser dos cuentas. El nombre admite letras, números y guion bajo, de 3 a 32 caracteres.
- El día de nacimiento es un dato de la cuenta, no una condición para permitir o prohibir el alta por edad. Hoy es una fecha válida. No se pide hora.
- Hay un solo campo de contraseña en el alta. No se pide repetirla.
- Después de un alta válida, la persona queda dentro. La sesión dura hasta que cierra la sesión o termina la visita. No hay opción de «recordarme».
- El texto visible de la invitación es «¿Aún no tienes cuenta? Créala.».
- Esta entrega no incluye correo, recuperación de contraseña, edición, borrado, roles, administración ni guardar modelos, conversaciones, claves de proveedor o métricas. Sí reserva, con prioridad baja, el espacio de secretos y la carpeta de archivos vacíos.
- El identificador del espacio de secretos sale del nombre canónico, así que «Ana» y «ana» no generan dos espacios. La carpeta usa el nombre tal como se guardó en la primera alta. No se pide un proveedor para reservar el espacio.
- No hay directorio de cuentas. Cada persona solo reconoce la suya.
- La unicidad del nombre la garantiza el propio registro de cuentas, de modo que dos altas simultáneas no pueden guardar las dos.
