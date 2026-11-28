# Frontend

```mermaid
flowchart TB
    DI[DI]
    subgraph slice [slice]
        subgraph alta [ ]
            pages[pages] --> components[components] --> hooks[hooks] --> services[services] --> interface((interface))
            dtos[dtos] --> services
            models[models] --> interface
            mappers[mappers]
            nota["estados globales, zutant"]
            hooks ~~~ nota
        end
        subgraph baja [ ]
            endpoints[endpoints] --> provider[provider]
            httpClient[httpClient] --> provider
        end
        provider --> interface
    end
    DI --> hooks
    provider --> DI
```
