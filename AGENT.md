# JD Agent

An AI agent that drafts role- and team-tailored job descriptions from historical accepted JDs and per-team style memory, generates role-specific screening questions, and gates publishing behind explicit human approval.

## 1. Goal

The JD Agent helps hiring managers and recruiters produce a first-draft job description that reflects both the requirements of a specific role and the established writing voice of the team hiring for it. It grounds each draft in a small corpus of previously accepted JDs (retrieved by semantic similarity) and in a structured "team style memory" (tone, banned phrases, required sections, word count, and special rules), then generates screening questions tied to that draft. A human reviews the draft and questions and decides whether they are posted. The intended users are hiring managers and recruiters who want a consistent, on-voice starting point rather than writing each JD from scratch.

## 2. Inputs

The agent is invoked from the command line via `src/agent.py` with two required arguments:

- `--role` — the role to draft a JD for (free text, e.g. `"Senior Backend Engineer"`).
- `--team` — the team the role belongs to (free text).

Example:

```
python src/agent.py --role "Senior Backend Engineer" --team "Platform"
```

Team names are expected to match one of the four teams defined in `ingestion/data/team_style_memory.json`:

- **Platform**
- **Sales**
- **Data**
- **Customer Success**

These same four team names are the ones the ingestion step assigns to historical JDs (see `FILENAME_TO_TEAM` in `ingestion/ingest_jds.py`). If a `--team` value does not exactly match one of these keys, style retrieval falls back to a safe default (see Guardrails), and historical-JD retrieval falls back to unfiltered similarity search.

## 3. Tools

All tools live in `tools/`. The LLM is reached only through `src/llm_client.py` (`call_claude`), which wraps an OpenAI-SDK client pointed at an Azure OpenAI v1 endpoint. `call_claude` requires `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, and `AZURE_OPENAI_DEPLOYMENT` in the environment (loaded from `.env`) and raises a `RuntimeError` naming the missing variable if any is absent.

### 3.1 retrieve_historical_jds — `tools/retrieve_historical_jds.py`

- **Purpose:** Retrieve the most relevant historical accepted JDs for a given role and team from the local Chroma vector store.
- **Signature:** `retrieve_historical_jds(role: str, team: str, k: int = 3) -> list[dict]`
- **Output shape:** A list of `{"content": str, "metadata": dict}` entries, where `metadata` carries `{"team": ..., "filename": ...}`. Content is passed through `normalize_markdown_text()` before being returned.
- **LLM or pure retrieval:** Pure retrieval — it does not call the LLM. It opens the shared Chroma client (`get_chroma_client`) and the `historical_jds` collection.
- **Failure / edge behavior:** Returns `[]` if `k < 1`. It first checks whether any documents carry the requested `team` in metadata; if so, it filters the similarity query by that team, otherwise it falls back to an unfiltered similarity search across the whole collection. If the collection is empty it returns `[]`. It uses `get_or_create_collection`, so a missing collection is created rather than raising.

This module also defines `normalize_markdown_text(text: str) -> str`, a helper that joins hard-wrapped lines within a paragraph into single spaces while preserving blank lines, markdown headers (`#`), and bullets (`-`/`*`). It is reused by `draft_jd`.

### 3.2 retrieve_team_style — `tools/retrieve_team_style.py`

- **Purpose:** Load the structured writing rules for a team from `ingestion/data/team_style_memory.json`.
- **Signature:** `retrieve_team_style(team: str) -> dict`
- **Output shape:** A dict with keys `tone`, `banned_phrases`, `required_sections`, `max_word_count`, and `special_rules`.
- **LLM or pure retrieval:** Pure logic — reads and parses a local JSON file, no LLM call.
- **Failure / edge behavior:** On an exact match against the four known team names, it returns that team's entry. If the team is not found, it prints a warning (`[team style warning] No style memory found for team: ...`) and returns a copy of the built-in `DEFAULT_STYLE` dict rather than crashing. It does not invent team-specific rules.

### 3.3 draft_jd — `tools/draft_jd.py`

- **Purpose:** Draft the job description in markdown, informed by (not copied from) the retrieved historical JDs and constrained by the team style memory.
- **Signature:** `draft_jd(role: str, team: str, historical_jds: list[dict], style_memory: dict) -> str`
- **Output shape:** A markdown string (the drafted JD), passed through `normalize_markdown_text()` before returning.
- **LLM or pure retrieval:** Calls the LLM via `call_claude(system_prompt, user_prompt)`.
- **Failure / edge behavior:** Any failure inside `call_claude` (including missing Azure credentials) is logged with a `[llm_client error]` prefix and re-raised. The system prompt injects the team's `tone`, `banned_phrases`, `required_sections`, `max_word_count`, and `special_rules`, and instructs the model not to copy historical wording and not to fabricate company/team facts, benefits, salary numbers, perks, technologies, customers, locations, or policies that are not present in the style memory or historical JDs.

### 3.4 generate_screening_questions — `tools/generate_screening_questions.py`

- **Purpose:** Generate role-specific screening questions grounded in the drafted JD's requirements and responsibilities.
- **Signature:** `generate_screening_questions(role: str, draft_jd: str, num_questions: int = 5) -> list[str]`
- **Output shape:** A clean list of question strings, with leading bullets/numbering stripped, truncated to `num_questions`.
- **LLM or pure retrieval:** Calls the LLM via `call_claude(...)`.
- **Failure / edge behavior:** Returns `[]` if `num_questions < 1`. The prompt instructs the model to produce exactly `num_questions` questions, grounded in the supplied JD and not generic. The response is parsed line by line, stripping `-`, `*`, `+`, and numbered prefixes, and the list is capped at `num_questions`.

### 3.5 post_to_careers_site — `tools/post_to_careers_site.py`

- **Purpose:** Publishing step for an approved JD. It is a stub — there is no real network/careers-site integration.
- **Signature:** `post_to_careers_site(jd: str, questions: list[str], approved: bool) -> dict`
- **Output shape:** On success, `{"status": "posted", "jd": jd, "questions": questions}`.
- **LLM or pure retrieval:** Neither — pure logic, no LLM call and no external call.
- **Failure / edge behavior:** If `approved` is `False`, it raises `RuntimeError("Cannot post without human approval")` and does nothing else. If `approved` is `True`, it prints a mock confirmation and returns the result dict.

## 4. Orchestration Flow

`src/agent.py` exposes `run_agent(role, team)` and a CLI entry point. On Windows it also reconfigures `sys.stdout` to UTF-8 for correct console display. The sequential flow is:

1. **Retrieve historical JDs** — call `retrieve_historical_jds(role, team)` to get up to the top-k (default 3) relevant historical JDs.
2. **Retrieve team style** — call `retrieve_team_style(team)` to load the team's style memory (or the default).
3. **Draft the JD** — call `draft_jd(role, team, historical_jds, style_memory)` to produce the markdown draft (one LLM call).
4. **Generate screening questions** — call `generate_screening_questions(role, drafted_jd)` to produce the question list (one LLM call).
5. **Display** — print the draft JD, then print the screening questions as a numbered list.
6. **Prompt for human approval** — block on `input("Approve this JD for posting? [y/n]: ")`.
7. **Branch on the decision:**
   - If the trimmed, lowercased answer is `y`: call `post_to_careers_site(drafted_jd, questions, approved=True)`, print the returned result, and return it.
   - Otherwise: print `"Rejected by human reviewer. No post made."` and return `{"status": "rejected", "jd": drafted_jd, "questions": questions}` without calling `post_to_careers_site`.

The CLI (`if __name__ == "__main__":`) uses `argparse` with required `--role` and `--team` arguments and calls `run_agent(...)`.

## 5. Human-in-the-Loop Point

There is exactly **one** human approval gate, and it sits **after** drafting and screening-question generation and **before** any posting (step 6 above).

- **What the human sees:** the full drafted JD printed to the console, followed by the numbered list of screening questions, followed by the prompt `Approve this JD for posting? [y/n]:`.
- **Approve (`y`):** the agent calls `post_to_careers_site(..., approved=True)`, which prints a mock confirmation and returns a `"posted"` result.
- **Reject (anything other than `y`):** the agent prints `"Rejected by human reviewer. No post made."` and returns a `"rejected"` result; `post_to_careers_site` is never called.

`post_to_careers_site()` physically cannot perform a "post" unless `approved=True` is passed, and in the orchestration `approved=True` is only ever passed on the `y` branch. If `post_to_careers_site` is called with `approved=False`, it raises `RuntimeError("Cannot post without human approval")` before doing anything — the approval is enforced in code, not merely suggested.

## 6. Guardrails

Each item below is enforced in the current code:

- **No posting without explicit human approval.** `post_to_careers_site` raises `RuntimeError("Cannot post without human approval")` whenever `approved` is not `True`, and `run_agent` only passes `approved=True` on the `y` branch of the `input()` prompt.
- **Anti-fabrication instruction in drafting.** `draft_jd`'s system prompt explicitly tells the model not to invent company or team facts and not to fabricate benefits, salary numbers, perks, technologies, customers, locations, or policies unless they are present in the style memory or the retrieved historical JDs. It also instructs the model to use historical JDs only as context and not to copy their wording. (This is a prompt-level instruction, not a programmatic post-check.)
- **Team-voice constraints injected into the prompt.** `draft_jd` injects the team's `tone`, `banned_phrases`, `required_sections`, `max_word_count`, and `special_rules` from the style memory directly into the system prompt to steer the draft toward the team's voice.
- **Safe fallback for unknown teams.** `retrieve_team_style` returns a copy of `DEFAULT_STYLE` and logs a `[team style warning]` for an unrecognized team instead of crashing, and does not silently invent team-specific rules.
- **Grounded, non-generic screening questions.** `generate_screening_questions` prompts the model to ground every question in the drafted JD's requirements/responsibilities and to avoid generic questions, and it caps the output at the requested count.
- **Single LLM boundary with fail-fast credentials.** All model access goes through `call_claude` in `src/llm_client.py`, which raises a `RuntimeError` naming the specific missing Azure environment variable, logs any API error with a `[llm_client error]` prefix, and re-raises.
- **Retrieval prefers team, falls back safely.** `retrieve_historical_jds` filters by team metadata when matches exist and otherwise falls back to unfiltered similarity search, returning `[]` on an empty collection rather than erroring.
- **Markdown normalization.** Retrieved historical content and the final draft are passed through `normalize_markdown_text` to repair hard-wrapped lines while preserving headers, bullets, and paragraph breaks.

## 7. Known Limitations

- **Small, synthetic seed corpus.** The historical JD corpus is a handful of seed markdown files in `ingestion/data/raw_jds/` mapped to teams via a hardcoded `FILENAME_TO_TEAM` dict — these are seed/example JDs, not a large body of real accepted JDs.
- **Fixed screening-question count.** The number of screening questions is a fixed parameter (`num_questions`, default 5), not dynamically determined by role seniority or complexity.
- **Anti-fabrication is prompt-only.** The "do not fabricate" and "match team style" guardrails are instructions in the prompt; there is no programmatic validation that the output actually omits fabricated facts, avoids banned phrases, includes required sections, or respects the word-count limit.
- **No retry / rate-limit / timeout handling.** `src/llm_client.py` makes a single, non-streaming call with no retries, backoff, caching, or rate-limit handling; any error is logged and re-raised.
- **Full re-index on every ingestion run.** `ingestion/ingest_jds.py` deletes and rebuilds the entire `historical_jds` collection on each run rather than ingesting incrementally.
- **Publishing is a stub.** `post_to_careers_site` does not integrate with any real careers site; on approval it only prints a mock confirmation and returns a result dict.
- **Exact-match team keys.** Team style lookup is an exact string match on the four known team names; any variation (casing, spacing, synonyms) falls through to the default style.
