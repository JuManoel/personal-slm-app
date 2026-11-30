# Feature Specification: Organización por responsabilidades y catálogo de direcciones

**Feature Branch**: `002-feature-layer-layout`

**Created**: 2026-11-30

**Status**: Draft

**Input**: User description: "con esos cambios en constitutions, vamos ahora ajustar la arquitectura de los projectos. y tambien vamos ir cambair los estilos css que en el segueinte paso mas tecinicamente defino a que"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Encontrar cada servicio en su sitio (Priority: P1)

Quien mantiene el producto abre la feature de cuentas. Cada responsabilidad de esa feature está en su propia carpeta, del lado que la persona usa y del lado que la atiende. Dentro de cada carpeta, el servicio de acceso es su propia pieza. No hay una sola carpeta con todas las piezas sueltas, ni una pieza que acumule todos los servicios.

**Why this priority**: Con una sola feature el cajón único todavía se lee. En cuanto aparezcan más servicios, esa lectura deja de ser viable. Separar ahora evita repetir el cajón en la siguiente feature.

**Independent Test**: Se recorre la feature de cuentas, de ambos lados, y se comprueba que cada responsabilidad en uso tiene su carpeta y que el servicio de acceso es una pieza distinta dentro de ella.

**Acceptance Scenarios**:

1. **Given** la feature de cuentas, **When** quien mantiene el producto abre el lado que la persona usa y el lado que la atiende, **Then** cada responsabilidad en uso está en su propia carpeta y no como pieza suelta en la raíz de la feature.
2. **Given** una de esas carpetas, **When** se busca el servicio de acceso, **Then** es su propia pieza y no comparte pieza con otro servicio.
3. **Given** una responsabilidad que esta feature no usa, **When** se recorre la feature, **Then** esa responsabilidad no aparece como carpeta vacía.
4. **Given** el recorrido anterior, **When** se crea una cuenta, se entra, se consulta la sesión abierta y se sale, **Then** el resultado de cada acción es el mismo que antes de reorganizar.

---

### User Story 2 - Buscar una dirección en el catálogo (Priority: P2)

Quien mantiene el producto quiere saber qué dirección usa el acceso. Entra a un catálogo compartido, elige la feature y puede bajar más —por recurso o por acción— hasta la dirección. Esas direcciones no viven dentro de la feature de cuentas.

**Why this priority**: Las direcciones crecen con las features. Dejarlas dentro de una sola feature obliga a abrir esa feature para conocer una URL y mezcla el catálogo con la lógica de acceso.

**Independent Test**: Desde el catálogo compartido se llega a cada dirección que ya usa el acceso, bajando por la feature, y se comprueba que la feature de cuentas ya no las define.

**Acceptance Scenarios**:

1. **Given** el catálogo compartido, **When** quien mantiene el producto entra por la feature de cuentas, **Then** puede seguir bajando hasta cada dirección que el acceso ya usa.
2. **Given** una dirección sin parámetros, **When** se pide, **Then** se obtiene la misma dirección de antes y no se le exige ningún dato de más.
3. **Given** una dirección con datos de ruta, de consulta, o de ambos, **When** se pide, **Then** los de ruta van primero, los de consulta después, y solo se entregan los que esa dirección usa.
4. **Given** el catálogo, **When** se pide una dirección, **Then** se obtiene la dirección y no se realiza la llamada.
5. **Given** la feature de cuentas, **When** se busca dónde están definidas sus direcciones, **Then** están solo en el catálogo compartido, fuera de esa feature.
6. **Given** una pantalla de acceso o una ayuda de esa pantalla, **When** necesita hablar con el producto, **Then** no consulta el catálogo ni hace la llamada. Eso queda en la parte de la feature que realiza la llamada.

---

### User Story 3 - Leer la misma organización en la guía (Priority: P3)

Quien va a crear la siguiente feature lee la guía de trabajo. Encuentra la misma organización: carpeta por responsabilidad, pieza por servicio, y direcciones en el catálogo compartido. La guía no vuelve a pedir una sola carpeta con todo suelto.

**Why this priority**: Si la guía sigue describiendo el cajón único, la siguiente feature nace otra vez plana. La guía se puede comprobar sin tocar el comportamiento de las cuentas.

**Independent Test**: Se lee la guía de trabajo y se contrasta con la organización de la feature de cuentas. Las dos describen las mismas carpetas y el mismo lugar para las direcciones.

**Acceptance Scenarios**:

1. **Given** la guía de trabajo, **When** quien mantiene el producto busca cómo se organiza una feature, **Then** lee carpeta por responsabilidad y pieza por servicio, en ambos lados del producto.
2. **Given** la guía de trabajo, **When** busca dónde viven las direcciones, **Then** lee que están en el catálogo compartido y que solo las usa quien realiza la llamada.
3. **Given** la guía y la feature de cuentas ya reorganizada, **When** se comparan, **Then** no se contradicen.

---

### Edge Cases

- Una feature con un solo servicio igual separa la carpeta y la pieza. No se aplaza el corte hasta que exista un segundo servicio.
- Una responsabilidad que la feature no necesita no se crea vacía.
- Una dirección puede no tener datos de ruta, no tener datos de consulta, o tener los dos. El dato que no existe no se pide.
- El catálogo admite bajar más de un nivel bajo la feature. No se aplana todo en un solo nombre.
- Pedir una dirección no dispara la llamada ni cambia la sesión.
- Reorganizar no cambia lo que la persona ve en la pantalla de acceso: mismos textos, mismo orden y mismo aspecto.
- Una traducción entre partes no gana reglas de negocio por el hecho de moverla de sitio.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Cada responsabilidad en uso de una feature MUST estar en su propia carpeta, tanto del lado que la persona usa como del lado que la atiende.
- **FR-002**: Dentro de esa carpeta, cada servicio MUST ser su propia pieza. MUST NOT acumularse los servicios de una responsabilidad en una sola pieza.
- **FR-003**: MUST NOT dejarse las responsabilidades como piezas sueltas en la raíz de la feature.
- **FR-004**: Una responsabilidad que la feature no usa MUST NOT aparecer como carpeta vacía.
- **FR-005**: La feature de cuentas existente MUST reorganizarse con FR-001 a FR-004. MUST NOT quedar como excepción plana.
- **FR-006**: Las direcciones que el producto llama MUST vivir en un solo catálogo compartido, fuera de cualquier feature.
- **FR-007**: Ese catálogo MUST abrirse por feature y MUST poder anidar por recurso o acción hasta la dirección. La anidación no tiene un tope fijo.
- **FR-008**: Pedir una dirección MUST aceptar primero los datos de ruta y después los de consulta. El dato que la dirección no usa MUST NOT pedirse.
- **FR-009**: Esos datos MUST ser concretos. MUST NOT aceptarse un valor sin tipo.
- **FR-010**: Pedir una dirección MUST devolver la dirección y MUST NOT realizar la llamada.
- **FR-011**: Solo la parte de la feature que realiza la llamada MUST usar el catálogo y el medio compartido de llamada. Las pantallas y sus ayudas MUST NOT usarlos.
- **FR-012**: Crear una cuenta, entrar, consultar la sesión abierta y salir MUST conservar los mismos resultados que la especificación de alta y acceso, con las mismas entradas.
- **FR-013**: La pantalla de acceso MUST conservar su aspecto actual. Este cambio MUST NOT alterar colores, espaciado, tipografía ni disposición.
- **FR-014**: La guía de trabajo MUST describir la carpeta por responsabilidad, la pieza por servicio y el catálogo compartido de direcciones, de forma que no contradiga la feature de cuentas ya reorganizada.

### Key Entities

- **Feature**: Un bloque del producto, como las cuentas. Tiene un lado para quien lo usa y un lado para quien lo atiende. No guarda las direcciones.
- **Responsabilidad**: Una caja del recorrido de la feature (pantallas, servicios, puerta, quien llama, y las piezas que solo esa caja usa). Cuando la feature la usa, es una carpeta. Cuando no la usa, no existe.
- **Servicio**: Una capacidad concreta dentro de una responsabilidad, como el acceso. Es una pieza propia de esa carpeta.
- **Entrada del catálogo**: Una dirección alcanzable por feature y, hacia dentro, por recurso o acción. Conoce qué datos de ruta y de consulta pide. No ejecuta la llamada.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: En la feature de cuentas, el 100 % de las responsabilidades en uso están en su propia carpeta y el 100 % de sus servicios son piezas distintas. Cero piezas de responsabilidad quedan sueltas en la raíz.
- **SC-002**: El 100 % de las direcciones que el acceso ya usa se alcanzan desde el catálogo compartido bajando por la feature. Cero quedan definidas dentro de la feature de cuentas.
- **SC-003**: Los cuatro recorridos de acceso —crear la cuenta, entrar, ver la sesión abierta y salir— terminan igual que antes de este cambio en el 100 % de los casos ya cubiertos por la especificación de alta y acceso.
- **SC-004**: Quien compara la pantalla de acceso antes y después no encuentra ninguna diferencia de textos, orden o aspecto.
- **SC-005**: Quien lee solo la guía de trabajo acierta, sin abrir el interior de la feature, dónde está cada responsabilidad y dónde están las direcciones.

## Assumptions

- El alcance de reorganización es la feature de cuentas, que es la única que existe, en ambos lados del producto. No se inventan features nuevas ni carpetas para responsabilidades que esa feature no usa.
- La regla queda escrita para la siguiente feature: carpeta por responsabilidad, pieza por servicio, direcciones fuera de la feature. Esta especificación no diseña esa feature futura.
- Los resultados de alta, entrada, sesión y salida siguen los de `specs/001-user-signup-login/spec.md`. Este cambio no abre ni cierra comportamientos de cuenta.
- El aspecto visual no se rediseña aquí. Quien pidió el cambio dijo que el destino de los estilos se define en el paso técnico siguiente. Colores, espaciado, tipografía y disposición quedan fuera de este alcance.
- La constitución en su versión 1.2.0 fija los nombres concretos de carpetas y del catálogo. El plan los cumple. Esta especificación describe el resultado que una persona puede comprobar, no el camino de construcción.
- La guía de trabajo es el documento que la siguiente feature va a leer para saber dónde colocar cada cosa. Alinearla forma parte de este cambio. No se reescriben otras guías que no describen esa organización.
- No se crea una rama de git en este paso. El nombre de rama indicado arriba es el de la especificación.
