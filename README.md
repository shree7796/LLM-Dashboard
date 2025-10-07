# AI Dashboard

An AI-powered Django app that lets users ask natural-language questions, converts them to SQL via an LLM, executes against a relational DB, and returns results to a dashboard UI (with optional auto-viz suggestions).

## Features

- **NL → SQL with LLMs:** Pluggable providers (Groq, OpenAI, HuggingFace, Ollama) via `core/llm_loader.py`.
- **Schema-aware prompting / RAG:** FAISS index of schema docs in `schema_index/` used to ground the model.
- **SQL execution:** Safe(ish) raw SQL execution against the Django DB (`core/process.py`).
- **Result delivery to FE:** Renders results and (optionally) a visualization spec in `core/templates/dashboard.html`.
- **Django stack:** Django project with a single `core` app and SQLite by default.

## Project Structure


hackathon_ai_dashboard/
├─ manage.py
├─ hackathon_ai_dashboard/           # Django settings/urls/wsgi
├─ core/
│  ├─ models.py                      # User, Ticket, Bet (gaming/lottery domain)
│  ├─ views.py                       # dashboard view
│  ├─ process.py                     # NL→SQL pipeline & SQL execution
│  ├─ llm_loader.py                  # provider switch (groq/openai/hf/ollama)
│  ├─ query_generator.py             # LLM prompt/chain (parts commented as scaffolding)
│  ├─ utils/
│  │  ├─ prompts.py                  # viz planner prompt
│  │  └─ profiling.py                # simple data profiling helpers
│  └─ templates/
│     └─ dashboard.html              # admin-style dashboard UI
├─ schema_index/
│  ├─ index.faiss, index.pkl         # FAISS vector store for schema grounding
└─ requirements.txt


## How it Works (High Level)

1. **User asks a question** on `/dashboard/`.
2. **LLM generates SQL** (using `core.query_generator` / `call_llm`, grounded by `schema_index`).
3. **Model/Table mapping:** Django model names in SQL are mapped to real table names (`replace_model_names_with_db_tables` in `core/process.py`).
4. **SQL executes** via Django connection; results are converted to list-of-dicts.
5. **Results rendered** and (optionally) summarized or visualized based on `utils/prompts.py`.

## Quickstart

### Prerequisites
- Python 3.11+
- (Optional) Virtual environment tool (`venv`, `uv`, or `conda`)

### Setup

```bash
# from repo root
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

pip install -r hackathon_ai_dashboard/requirements.txt
cd hackathon_ai_dashboard

# apply migrations (SQLite by default, db.sqlite3 is included)
python manage.py migrate

# (optional) create superuser to access /admin
python manage.py createsuperuser
```

### Environment Variables

Create a `.env` or export in your shell (use only the providers you need):

```bash
# Groq (preferred in repo scaffolding)
export GROQ_API_KEY=...

# OpenAI (if you switch to openai)
export OPENAI_API_KEY=...

# Hugging Face Inference endpoint or Hub (if used)
export HUGGINGFACEHUB_API_TOKEN=...

# Ollama runs locally; ensure the model is pulled (e.g., `ollama pull llama3`)
```

### Running

```bash
# from hackathon_ai_dashboard/
python manage.py runserver
```

Open: **http://127.0.0.1:8000/dashboard/**

Type a question like:
> total ticket sales by month this year  
> top 10 users by potential win  
> count of bets by status

### Switching LLM Provider / Model

Edit `core/llm_loader.py`:

- `model_type`: `"groq" | "openai" | "huggingface" | "ollama"`
- `model_name`: e.g. `"llama3-70b-8192"`, `"gpt-4o-mini"`, HF repo id, or local Ollama model.

Example (Groq):
```python
from langchain_groq import ChatGroq
ChatGroq(temperature=0.3, model_name="llama3-70b-8192")
```

### RAG / Schema Index

A FAISS index for schema grounding is already baked in under `schema_index/`.  
If you change models/columns, rebuild the index by updating `core/schema_index.py` and running a small script that saves a new FAISS index (the module shows how schema text is defined).

## API / Routes

- `GET /dashboard/` – dashboard UI
- `POST /dashboard/` – submit `question` (form), runs NL→SQL pipeline and renders results

Admin:
- `GET /admin/` – standard Django admin (after `createsuperuser`)

## Data Model (excerpt)

The app models a small gaming/lottery domain:

- `User`: account details, role, KYC flags, activity timestamps
- `Ticket`: tickets purchased by users
- `Bet`: bets linked to users & tickets, amounts, statuses, timestamps

(See `core/models.py` for full fields.)

## Development Notes

- The project includes scaffolding for LangChain chains (`query_generator.py`) with some commented sections—you can flesh these out or connect directly in `process.py`.
- `db.sqlite3` is checked in for convenience. For a fresh DB, delete it and run `migrate`.
- If you add columns/tables, update `core/schema_index.py` to keep the RAG index accurate.

## Security Considerations

- **Raw SQL** execution is powerful—ensure prompts constrain outputs to **read-only** queries (no `INSERT/UPDATE/DELETE/DDL`). Consider server-side validation/whitelisting.
- Use least-privileged DB credentials in production.
- Do not hardcode API keys; load from environment variables or a secrets manager.

## Testing

- Unit tests scaffolding in `core/tests.py` (extend as needed).
- You can add integration tests to validate NL→SQL on a fixed set of questions.

## Deployment

- Use `gunicorn`/`uvicorn` behind Nginx or a PaaS.
- Configure `ALLOWED_HOSTS`, static files, and environment variables.
- Swap SQLite for Postgres in `settings.py` for multi-user deployments.

## Troubleshooting

- **LLM auth errors:** verify `GROQ_API_KEY`/`OPENAI_API_KEY`/`HUGGINGFACEHUB_API_TOKEN`.
- **Ollama not found:** install Ollama and pull the model locally.
- **Bad SQL / table names:** confirm `replace_model_names_with_db_tables` is mapping class names → table names, and your migrations are applied.

## License

Add your preferred license (MIT/Apache-2.0/etc).
