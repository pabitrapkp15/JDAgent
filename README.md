# JD Agent

The JD Agent drafts role- and team-tailored job descriptions from a corpus of historical accepted JDs and per-team style memory, generates role-specific screening questions, and gates publishing behind an explicit human approval step.

## Overview

The agent retrieves similar past JDs and a team's writing rules, drafts a new JD in that team's voice, generates screening questions grounded in the draft, and then stops for a human to approve or reject before any (mock) publishing happens. For the full architecture, tool contracts, orchestration flow, and guardrails, see [AGENT.md](AGENT.md).

Tech stack: **Python**, **ChromaDB** (local persistent vector store for historical-JD retrieval), and **Azure OpenAI** (accessed through the official `openai` SDK) for drafting and screening-question generation.

## Project Structure

```
jd-agent/
├── AGENT.md                     # Full architecture, tool contracts, and guardrails
├── AGENT_TRACE.md               # One complete real execution, step by step
├── README.md                    # This file
├── requirements.txt             # Python dependencies
├── .env.example                 # Template for the required Azure OpenAI env vars
├── src/                         # Orchestrator, LLM client, and shared config
│   ├── agent.py                 #   CLI entry point + run_agent() orchestration
│   ├── llm_client.py            #   Single Azure OpenAI boundary (call_claude)
│   └── config.py                #   Shared Chroma client + collection constants
├── tools/                       # The agent's tools (retrieval, drafting, posting)
│   ├── retrieve_historical_jds.py
│   ├── retrieve_team_style.py
│   ├── draft_jd.py
│   ├── generate_screening_questions.py
│   └── post_to_careers_site.py
├── ingestion/                   # Corpus ingestion into ChromaDB
│   ├── ingest_jds.py            #   Rebuilds the historical_jds collection
│   └── data/
│       ├── raw_jds/             #   Source historical JD markdown files
│       └── team_style_memory.json  # Per-team tone, banned phrases, rules
├── evals/                       # Plain-Python eval scenarios + runner
│   ├── eval_helpers.py
│   ├── scenario_1_backend_engineer.py
│   ├── scenario_2_sales_manager.py
│   ├── scenario_3_ambiguous_role.py
│   └── run_evals.py
└── presentation/                # Static presentation assets
    └── index.html
```

## Prerequisites

- **Python 3.14** (this project's virtual environment uses Python 3.14.7).
- **An Azure OpenAI resource** with a deployed chat model (e.g. a `gpt-4.1` deployment) and access to its endpoint and API key.

## Setup

All commands use **Windows PowerShell**, which is this project's development environment.

1. **Navigate to the project:**

   ```powershell
   cd jd-agent
   ```

2. **Create and activate the virtual environment:**

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Install dependencies:**

   ```powershell
   pip install -r requirements.txt
   ```

4. **Configure environment variables.** Copy the template and edit `.env`:

   ```powershell
   Copy-Item .env.example .env
   ```

   Then fill in the three required values in `.env`:

   ```
   AZURE_OPENAI_API_KEY=your-key-here
   AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/openai/v1
   AZURE_OPENAI_DEPLOYMENT=your-deployment-name
   ```

   - **AZURE_OPENAI_API_KEY** — the secret key for your Azure OpenAI resource. In the Azure portal, open your Azure OpenAI resource → **Keys and Endpoint** → copy **KEY 1** (or KEY 2).
   - **AZURE_OPENAI_ENDPOINT** — your resource's endpoint, using the newer v1 form `https://<resource-name>.openai.azure.com/openai/v1`. The base `https://<resource-name>.openai.azure.com/` is shown on the same **Keys and Endpoint** page; append `/openai/v1`.
   - **AZURE_OPENAI_DEPLOYMENT** — the **deployment name** you gave your chat model (not the base model family). Find it in the Azure portal under your resource → **Model deployments** (or in Azure AI Foundry → **Deployments**).

## Running the Ingestion Pipeline

Build the vector store from the historical JD corpus before running the agent:

```powershell
python ingestion\ingest_jds.py
```

This clears and rebuilds the local `historical_jds` Chroma collection (stored under `.chroma/`) from the markdown files in `ingestion/data/raw_jds/`, tagging each document with its mapped team. Re-running is safe — it resets the collection each time rather than duplicating entries.

Successful output looks like:

```
Added 4 historical JD document(s):
- backend_engineer_1.md -> Platform
- customer_success_1.md -> Customer Success
- data_analyst_1.md -> Data
- sales_manager_1.md -> Sales
```

## Running the Agent

Run the agent with a role and a team. The team should be one of the four known teams in `ingestion/data/team_style_memory.json`: **Platform**, **Sales**, **Data**, or **Customer Success**.

```powershell
python src\agent.py --role "Senior Backend Engineer" --team "Platform"
```

The console prints the drafted JD, then the numbered screening questions, and then **pauses for a real human decision**:

```
Approve this JD for posting? [y/n]:
```

Type `y` to approve — the agent calls the (mock) posting step and prints a confirmation plus the final result dict. Type anything else to reject — the agent prints `Rejected by human reviewer. No post made.` and does not post. This is a genuine blocking prompt.

## Running the Evals

```powershell
python evals\run_evals.py
```

Each scenario makes a **real Azure OpenAI API call** (only the human `input()` is mocked — the LLM call itself is not), so every run costs real API usage.

The runner executes all three scenarios and prints a summary. A successful run ends with:

```
===== Eval Summary =====
PASS  Scenario 1: Backend Engineer (Platform)
PASS  Scenario 2: Sales Manager (Sales)
PASS  Scenario 3: Ambiguous Role (unknown team)

3/3 passed
```

The runner exits with code `0` only when all three pass.

## Adding New Historical JDs

1. Add a new `.md` file to `ingestion/data/raw_jds/`.
2. Add a filename-to-team entry in the `FILENAME_TO_TEAM` dict in `ingestion/ingest_jds.py` (files without a mapping are ingested with team `"unknown"` and a warning).
3. If the JD belongs to a new team, add or update that team's entry in `ingestion/data/team_style_memory.json` (with `tone`, `banned_phrases`, `required_sections`, `max_word_count`, and `special_rules`).
4. Re-run the ingestion script:

   ```powershell
   python ingestion\ingest_jds.py
   ```

## Known Limitations

A few highlights (see the full list in [AGENT.md](AGENT.md#7-known-limitations)):

- The historical JD corpus is small, synthetic seed data — not a large body of real accepted JDs.
- Style/anti-fabrication guardrails are prompt-level instructions, not programmatically validated.
- `src/llm_client.py` makes a single call with no retry, rate-limit, or timeout handling.
- Publishing is a stub — `post_to_careers_site` prints a mock confirmation and does not integrate with a real careers site.

## Further Reading

- [AGENT.md](AGENT.md) — full architecture, tool contracts, and guardrails.
- [AGENT_TRACE.md](AGENT_TRACE.md) — one complete real execution, step by step.
