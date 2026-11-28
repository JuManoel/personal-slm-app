# Backend

```mermaid
flowchart TB
    DI(DI)
    subgraph slice [slice]
        routes[routes] --> services[services] --> interface((interface))
        provider(provider) --> interface
        schemas[schemas] --> routes
        dtos[dtos] --> services
        models[models] --> interface
        mappers[mappers]
    end
    DI --> routes
    interface --> DI
```
