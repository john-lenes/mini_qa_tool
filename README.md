# Mini QA Tool

Gerador de casos de teste Given/When/Then a partir de cenários descritos em linguagem natural.

## Stack

| Camada    | Tecnologia                             |
|-----------|----------------------------------------|
| Backend   | Python 3.11 · FastAPI · SQLAlchemy · SQLite |
| Frontend  | React 18 · TypeScript · Vite · TailwindCSS |

---

## Estrutura do projeto

```
mini_qa_tool/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   └── app/
│       ├── database.py
│       ├── models/
│       │   └── scenario.py       # Scenario + TestCase ORM models
│       ├── schemas/
│       │   └── scenario.py       # Pydantic v2 schemas
│       ├── services/
│       │   └── test_generator.py # Template-based test case engine
│       ├── exporters/
│       │   ├── markdown_exporter.py
│       │   └── csv_exporter.py
│       └── routers/
│           ├── scenarios.py      # CRUD endpoints
│           └── export.py         # Download endpoints
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.ts
    └── src/
        ├── App.tsx
        ├── main.tsx
        ├── api/client.ts
        ├── types/index.ts
        └── components/
            ├── ScenarioForm.tsx
            ├── ScenarioList.tsx
            ├── TestCasePreview.tsx
            ├── TestCaseCard.tsx
            └── TypeBadge.tsx
```

---

## Pré-requisitos

- Python 3.10 ou superior
- Node.js 18 ou superior
- npm 9 ou superior

---

## Instalação e execução

### 1. Backend (porta 8004)

```bash
cd backend

# Crie e ative um ambiente virtual
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate

# Instale as dependências
pip install -r requirements.txt

# Inicie o servidor
uvicorn main:app --reload --port 8004
```

O banco de dados SQLite (`qa_tool.db`) é criado automaticamente na primeira execução.

Documentação interativa disponível em: http://localhost:8004/docs

### 2. Frontend (porta 3004)

Em outro terminal:

```bash
cd frontend

# Instale as dependências
npm install

# Inicie o servidor de desenvolvimento
npm run dev
```

Acesse: http://localhost:3004

---

## Endpoints da API

| Método | Rota                       | Descrição                              |
|--------|----------------------------|----------------------------------------|
| POST   | /scenarios/                | Cria cenário e gera casos de teste     |
| GET    | /scenarios/                | Lista todos os cenários (resumido)     |
| GET    | /scenarios/{id}            | Retorna cenário com casos de teste     |
| DELETE | /scenarios/{id}            | Remove cenário e seus casos            |
| GET    | /export/{id}/markdown      | Download dos casos em `.md`            |
| GET    | /export/{id}/csv           | Download dos casos em `.csv`           |

---

## Geração de casos de teste

O motor de geração usa **detecção de palavras-chave** no título/descrição para identificar o tipo de ação (login, cadastro, busca, pagamento, etc.) e seleciona um banco de templates correspondente.

Para cada cenário são gerados até **4 casos** cobrindo:
- **Happy Path** — fluxo esperado com dados válidos
- **Edge Case** — valores limite ou situações fora do comum
- **Negative** — entradas inválidas, ausência de permissão, falhas

O campo "Tipo de cobertura" filtra quais categorias serão geradas.

---

## Build para produção

```bash
# Frontend
cd frontend && npm run build   # saída em frontend/dist/

# Backend (produção sem --reload)
cd backend && uvicorn main:app --host 0.0.0.0 --port 8004
```

---

## Docker

### Subir o stack completo

```bash
docker compose up -d --build
```

| Serviço    | URL                                      |
|------------|------------------------------------------|
| Frontend   | http://localhost:3004                    |
| Backend    | http://localhost:8004                    |
| API docs   | http://localhost:8004/docs               |

### Comandos úteis

```bash
# Ver status
docker compose ps

# Ver logs em tempo real
docker compose logs -f

# Parar sem remover volumes (dados preservados)
docker compose stop

# Parar e remover containers (dados preservados no volume db_data)
docker compose down

# Parar e remover tudo incluindo o volume do banco
docker compose down -v
```

### Arquitetura Docker

```
localhost:3004 (nginx)
      │
      ├── /* → serve React (static, /usr/share/nginx/html)
      └── /api/* → proxy → backend:8004 (FastAPI)
                                 │
                           volume db_data
                           /app/data/qa_tool.db
```

O frontend é compilado em um **multi-stage build** (Node → nginx), mantendo a imagem final pequena (~25 MB). O banco de dados SQLite é armazenado em um **named volume** e persiste entre reinicializações.
