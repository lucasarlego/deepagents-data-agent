# 🤖 NL2SQL Deep Agent

Agente conversacional que traduz perguntas em linguagem natural para queries SQL, consultando o banco de dados **Chinook** (SQLite) usando **LangChain Deep Agents** e **Google Gemini**.

---

## Stack

| Camada | Tecnologia |
|---|---|
| LLM | Google Gemini 2.5 Flash via `langchain-google-genai` |
| Framework | LangChain Community + `deepagents` |
| Banco de Dados | SQLite — Chinook |
| Observabilidade | LangSmith |
| Runtime | Python 3.12 + `uv` |

---

## Arquitetura

```
nl2sql-agent/
├── app/
│   ├── db/
│   │   └── chinook.db              # Banco SQLite (loja de mídia digital)
│   ├── skills/
│   │   ├── query-writing/
│   │   │   └── SKILL.md            # Skill: escrita e execução de queries SQL
│   │   └── schema-exploration/
│   │       └── SKILLS.md           # Skill: exploração de schema e relacionamentos
│   └── src/
│       ├── agents/
│       │   ├── __init__.py         # Exporta create_sql_deep_agent
│       │   ├── AGENTS.md           # System prompt / memória do agente
│       │   └── data_agent.py       # Fábrica do Deep Agent
│       ├── config/
│       │   ├── __init__.py         # Exporta config
│       │   └── config.py           # Configuração do modelo e variáveis de ambiente
│       ├── prompts/
│       │   └── __init__.py
│       ├── tools/
│       │   └── __init__.py
│       └── __init__.py
├── main.py                         # Entrypoint CLI
├── Makefile
├── pyproject.toml
└── .env                            # Variáveis de ambiente (não versionado)
```

---

## Fluxo de Execução

```
CLI (main.py)
    └── create_sql_deep_agent()          ← data_agent.py
            ├── Config.get_model()       ← config.py → ChatGoogleGenerativeAI
            ├── SQLDatabase.from_uri()   ← chinook.db (via SQLAlchemy)
            ├── SQLDatabaseToolkit       ← gera ferramentas SQL (list, schema, query)
            └── create_deep_agent()
                    ├── memory: AGENTS.md       (comportamento do agente)
                    ├── skills: app/skills/     (query-writing, schema-exploration)
                    ├── tools: sql_tools        (ferramentas SQL do toolkit)
                    └── backend: FilesystemBackend
```

---

## Configuração

### 1. Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
AGENT_NAME=Data Agent
MODEL=gemini-2.5-flash-preview-04-17
GOOGLE_API_KEY=sua_chave_aqui

# LangSmith — Observabilidade e tracing (opcional)
LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_API_KEY=sua_chave_langsmith
LANGSMITH_PROJECT=seu_projeto_langsmith
```

### 2. Instalar Dependências

```bash
uv add langchain-community langchain-google-genai sqlalchemy deepagents python-dotenv rich
```

---

## Como Usar

```bash
uv run main.py "What are the top 5 best-selling artists?"
uv run main.py "Which employee generated the most revenue?"
uv run main.py "How many customers are from Canada?"
```

### Saída Esperada

```
╭──────────────────────────────────────────────╮
│ Question: What are the top 5 best-selling... │
╰──────────────────────────────────────────────╯

Creating SQL Deep Agent...
Processing query...

╭──────────────────────────────────────────────╮
│ Answer:                                      │
│                                              │
│ The top 5 best-selling artists are:          │
│ 1. Iron Maiden — 140 tracks sold             │
│ ...                                          │
╰──────────────────────────────────────────────╯
```

---

## Banco de Dados — Chinook

Banco de dados de loja de mídia digital com 11 tabelas:

```
Artist ──→ Album ──→ Track ──→ InvoiceLine ──→ Invoice ──→ Customer ──→ Employee
                       │
                    Genre
                    MediaType
                    PlaylistTrack ──→ Playlist
```

---

## Skills do Agente

### `query-writing`
Responsável por escrever e executar queries SQL — de simples `SELECT`s a JOINs complexos com agregações e subqueries. Inclui estratégia de recuperação de erros e planejamento via `write_todos`.

### `schema-exploration`
Responsável por listar tabelas, descrever colunas e tipos, identificar chaves estrangeiras e mapear relacionamentos entre entidades.

---

## Observabilidade — LangSmith

O projeto integra com o **LangSmith** para rastreamento e monitoramento das execuções do agente. Com o tracing habilitado, é possível inspecionar cada passo da cadeia — queries geradas, tools chamadas, tokens consumidos e latência.

Para ativar, basta configurar as variáveis no `.env` (nenhuma alteração de código necessária — o LangChain detecta automaticamente):

```env
LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_API_KEY=sua_chave_langsmith
LANGSMITH_PROJECT=seu_projeto_langsmith
```

Acesse os traces em [smith.langchain.com](https://smith.langchain.com).

---

## Regras de Segurança

O agente possui acesso **somente leitura**. Os seguintes comandos são **bloqueados**:

`INSERT` · `UPDATE` · `DELETE` · `DROP` · `ALTER` · `TRUNCATE` · `CREATE`

---

## Módulos Principais

### `config.py`

Gerencia configuração do modelo via variáveis de ambiente:

```python
class Config():
    AGENT_NAME: str = os.environ.get("AGENT_NAME")
    MODEL: str = os.environ.get("MODEL")
    TEMPERATURE: float = 0.0

    def get_model(self) -> ChatGoogleGenerativeAI:
        """Initialize and return the configured Google Gemini chat model."""
        return ChatGoogleGenerativeAI(
            model=self.MODEL,
            temperature=self.TEMPERATURE
        )
```

### `data_agent.py`

Fábrica que monta e retorna o Deep Agent:

```python
def create_sql_deep_agent():
    # Resolve caminho absoluto do banco
    base_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(base_dir, "../../.."))
    db_path = os.path.join(project_root, "app", "db", "chinook.db")

    # Conecta ao banco via SQLAlchemy (3 barras = caminho absoluto)
    db = SQLDatabase.from_uri(f"sqlite:///{db_path}", sample_rows_in_table_info=3)

    model = config.get_model()
    toolkit = SQLDatabaseToolkit(db=db, llm=model)

    return create_deep_agent(
        model=model,
        memory=["app/src/agents/AGENTS.md"],
        skills=["app/skills/"],
        tools=toolkit.get_tools(),
        backend=FilesystemBackend(root_dir=base_dir)
    )
```