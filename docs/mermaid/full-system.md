# Sistema completo

```mermaid
flowchart TB
    Actor[Actor]
    subgraph docker [docker]
        direction TB
        Frontend["Frontend (React)"]
        Nginx(["Nginx (Reverse Proxy)"])
        Backend["Backend (Python)"]
        Blob[/"Blob Storage<br/>MS Blob Storage"/]
        Vault["Secret Vault<br/>vault"]
        DB[("DB<br/>Mongo DB")]
        LLM(("LLM Provider<br/>Ollama, HF, Gemini,..."))
        Frontend -->|"/api-proxy/"| Nginx
        Nginx --> Backend
        Backend --> Blob
        Backend --> Vault
        Backend --> DB
        Backend --> LLM
    end
    Actor --> Frontend
```
