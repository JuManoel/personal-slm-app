---
name: technical-documentation
description: >-
  Crea y mantiene manuales técnicos vivos en docs/features para features,
  cambios de arquitectura, contratos de API, esquema de datos, integraciones,
  seguridad o breaking changes. Usar al cerrar un cambio significativo, al
  revisar docs/, o cuando AGENTS.md lo pida. No aplica a typos,
  estilo, renames ni fixes triviales que no cambian un contrato.
---

# Documentación técnica

Mantener manuales cortos, en español, alineados con el código. Un cambio se juzga por impacto (contrato, datos, seguridad, arquitectura), no por cantidad de líneas.

## Cuándo documentar

Sí:

- Feature o módulo nuevo.
- Refactor que cambia responsabilidades o el flujo entre capas.
- Cambio de arquitectura.
- Esquema de datos o migraciones.
- Contratos de API y breaking changes.
- Autenticación, autorización u otro cambio de seguridad.
- Integración con un servicio externo.
- Lógica de negocio que no se entiende leyendo un solo archivo.
- Cambio de infraestructura o de despliegue.

No crear un documento nuevo para typos, estilo, renames, formato, lint ni fixes que no cambian el comportamiento ni un contrato. Si alguno de esos invalida un manual existente, actualizar ese manual.

## Dónde

- `docs/features/{feature}.md`: un solo manual vivo por feature. Cubre `backend/app/{feature}/` y `frontend/src/app/{feature}/`.
- `docs/drawio/` y `docs/mermaid/`: diagramas que ya existen. Enlazarlos; no duplicarlos en otro árbol.
- `docs/decisions/NNNN-titulo.md`: solo si la decisión es difícil de revertir y no se lee en el código. Secciones: contexto, decisión, consecuencias.
- `docs/README.md`: índice. Actualizarlo cuando aparezca o desaparezca un manual.

No usar `docs/modules/`. No crear `docs/api/`, `docs/database/` ni `docs/infrastructure/`. El contrato y los datos de una feature viven en su manual. No crear carpetas ni archivos vacíos.

Preferir actualizar el manual de la feature antes que abrir otro archivo.

## Flujo

1. Revisar el cambio y el código que lo implementa.
2. Decidir si hace falta documentación.
3. Buscar un manual relacionado en `docs/features/` y en `docs/README.md`.
4. Actualizar ese manual. Crear uno nuevo solo si no hay dónde encajar el cambio.
5. Contrastar cada afirmación con el código. Marcar como planeado lo que aún no está implementado.
6. Actualizar enlaces afectados y el índice.
7. Mencionar los docs tocados en el resumen final.

Si no se puede documentar, decir por qué y qué queda pendiente. Un cambio significativo no está cerrado con el manual ausente o desactualizado.

## Plantilla

Incluir solo las secciones que apliquen. El manual debe leerse en pocos minutos. No narrar el código línea a línea.

```markdown
# {Feature}

## Propósito
Qué problema resuelve.

## Límites
Qué incluye y qué queda en otra feature.

## Flujo de datos
Cómo se mueve la información. Un diagrama Mermaid solo si aclara.

## Archivos clave
Rutas reales y qué responsabilidad tiene cada una.

## Contratos
Endpoints, parámetros, respuestas y errores, si existen.

## Configuración
Variables de entorno y ajustes que cambian el comportamiento.

## Decisiones
Solo las que no son obvias en el código: motivo y trade-off.

## Cómo probar
Comandos reales del repo (`make ci front`, `make ci back` o `make ci`).

## Limitaciones
Deuda o comportamiento que el código no cubre.
```

## Criterios

- Markdown y nombres de archivo en kebab-case.
- Enlaces internos relativos.
- Identificadores, rutas y comandos como en el código.
- No inventar implementación, endpoints ni resultados de tests no ejecutados.
- No volcar credenciales ni secretos.
- Corregir o borrar documentación obsoleta.
- No generar texto para aumentar volumen.
