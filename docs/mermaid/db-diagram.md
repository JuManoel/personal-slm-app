# Diagrama de base de datos

```mermaid
erDiagram
    User ||--o{ Chat : ""
    User ||--o{ SecretKey : "Modelos de Pago"
    SecretKey ||--|| Provider : ""
    Provider ||--o{ Models : ""
    Models ||--o{ Message : ""
    Chat ||--o{ Message : ""
    Models }o--o{ Task : "Generar Texto, imagene, audio..."
    Message ||--|| Content : ""
```
