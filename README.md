# Overseas Expense Review

LangChain + LangGraph implementation migrated from the Dify DSL workflow:

- `出国经费审核_OA使用版.yml`

Current status:

- Workflow topology has been mapped.
- Knowledge retrieval is implemented as a replaceable placeholder.
- Business node logic will be migrated incrementally from the Dify code nodes and prompts.

## Local environment

Create and use the project virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run checks with the virtual environment:

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall src tests
```

Runtime configuration is read from `.env`. Start from `.env.example` and set `OPENAI_API_KEY`, `OPENAI_BASE_URL`, and OCR URLs as needed.
