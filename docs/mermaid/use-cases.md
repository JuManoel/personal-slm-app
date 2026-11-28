# Casos de uso

```mermaid
flowchart LR
    usuario((usuario))
    usuario --> proveedores(["gestionar provedores LLM<br/>crud"])
    usuario --> apiKeys(["gestionar api keys<br/>crud"])
    usuario --> modelos(["gestionar modelos<br/>crud"])
    usuario --> chat([utilizar llms en un chat])
    usuario --> conversaciones([visualizar conversaciones antiguas])
    usuario --> descargar([descargar contenido creado])
    usuario --> metricas([visualizar metricas de los modelos])
```
