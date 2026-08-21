# JD Agent — Execution Trace

## Execution Trace: Senior Backend Engineer / Platform

**Invocation:**

```
python src/agent.py --role "Senior Backend Engineer" --team "Platform"
```

This document records one complete, real execution of the JD Agent (human answer: `y`). The tool calls below follow the exact orchestration order in `src/agent.py`: `retrieve_historical_jds` → `retrieve_team_style` → `draft_jd` → `generate_screening_questions` → human approval gate → `post_to_careers_site`. The draft JD, screening questions, mock confirmation, and returned dict are the actual captured output of this run. Only the human `input()` was mocked (to `"y"`); the LLM call itself was a real Azure OpenAI call.

---

### Step 1: retrieve_historical_jds(role="Senior Backend Engineer", team="Platform")

**Type:** Pure retrieval — no LLM call.

This step queries the local Chroma collection `historical_jds` (built by `ingestion/ingest_jds.py`). Because at least one ingested document carries `metadata.team == "Platform"`, the similarity query is filtered to Platform-tagged documents; if no Platform documents existed it would fall back to an unfiltered similarity search. It requests up to the top `k=3` matches.

Against the current ingested seed corpus, the Platform team maps to a single historical JD file — `ingestion/data/raw_jds/backend_engineer_1.md` (mapped to `"Platform"` via `FILENAME_TO_TEAM`). So this call returns that one Platform JD as a `{"content": ..., "metadata": {"team": "Platform", "filename": "backend_engineer_1.md"}}` entry, with its content passed through `normalize_markdown_text()`. The exact retrieved text is not echoed in the run's console output; the mechanism above is defined in `tools/retrieve_historical_jds.py`.

The returned list is passed forward as the `historical_jds` context for drafting.

---

### Step 2: retrieve_team_style(team="Platform")

**Type:** Pure logic — reads local JSON, no LLM call.

The actual Platform entry retrieved from `ingestion/data/team_style_memory.json`:

```json
{
  "tone": "Calm, precise, and practical; explain the system context without hype.",
  "banned_phrases": ["rockstar", "ninja", "world-class engineering"],
  "required_sections": ["About the Role", "Responsibilities", "Requirements", "Nice to Have"],
  "max_word_count": 375,
  "special_rules": ["Include an explicit on-call expectation."]
}
```

These constraints (tone, banned phrases, required sections, max word count, and the on-call special rule) are injected into the drafting system prompt in Step 3.

---

### Step 3: draft_jd(role, team, historical_jds, style_memory)

**Type:** Real LLM call via `call_claude` (Azure OpenAI).

Actual drafted JD from the captured output:

```markdown
# Senior Backend Engineer, Platform

## About the Role
The Platform team seeks a Senior Backend Engineer to build core services that provide reliable infrastructure for multiple product groups. You will focus on APIs and operational tooling that form the backbone for our internal and customer-facing systems. This position emphasizes practical system design and thoughtful iterations to improve the developer experience for a technical audience.

You will work closely with product engineers and infrastructure specialists to define service boundaries, enhance reliability, and ensure clear ownership. The role involves balancing short-term needs with long-term maintainability for foundational backend systems.

## Responsibilities
- Design, implement, and operate backend services using Python and cloud-native tools.
- Author and maintain API contracts, data models, and integrations that prioritize backward compatibility.
- Strengthen service reliability through instrumentation, alerting, and documentation.
- Participate in an on-call rotation, updating runbooks and processes to streamline support.
- Review code and system designs with attention to context and practical tradeoffs.
- Coordinate with product and infrastructure teams to align platform work with business priorities.

## Requirements
- 5+ years developing and supporting production backend systems.
- Proficiency with Python, relational data stores, API design, and distributed systems.
- Experience deploying services in cloud environments and diagnosing operational issues.
- Good judgment with respect to testing, security practices, and incremental system improvements.
- Effective written communication and collaborative technical leadership.

## Nice to Have
- Familiarity with Kubernetes, message queues, or workflow management systems.
- Experience working with developer platforms or multi-tenant SaaS environments.
- Background mentoring engineers across teams.

The position includes scheduled on-call responsibilities as part of a rotation, with the expectation to contribute to sustainable support and incident response.
```

---

### Step 4: generate_screening_questions(role, draft_jd)

**Type:** Real LLM call via `call_claude` (Azure OpenAI).

Actual 5 screening questions from the captured output:

1. Describe a backend service you have designed and operated in Python within a cloud-native environment; how did you ensure reliability and maintainability over time?
2. How have you handled API contract changes to maintain backward compatibility while iterating on core platform services?
3. Give an example of how you have instrumented backend services for observability and created useful runbooks or documentation to support on-call operations.
4. Can you walk us through a situation where you collaborated across product and infrastructure teams to define service boundaries and align projects with overarching business goals?
5. What practical tradeoffs have you encountered when reviewing backend system designs, particularly related to distributed systems or multi-tenant SaaS platforms?

---

### Step 5: Human-in-the-loop approval gate

After drafting and generating questions, the agent printed the draft JD (under `Draft JD:`) and the numbered screening questions (under `Screening Questions:`), then blocked on:

```
Approve this JD for posting? [y/n]:
```

**The human's answer was `y`.** This is the single approval gate in the flow: `post_to_careers_site(..., approved=True)` is only reachable on the `y` branch. Any other answer would print `Rejected by human reviewer. No post made.` and never call the posting tool.

---

### Step 6: post_to_careers_site(jd, questions, approved=True)

**Type:** Stub — no real network call.

Because approval was `y`, the agent called `post_to_careers_site` with `approved=True`. Actual mock confirmation printed:

```
Mock confirmation: approved JD posted to the careers site.
```

Actual final returned dict (from the captured output):

```python
{
  'status': 'posted',
  'jd': '# Senior Backend Engineer, Platform\n\n## About the Role\n...\n\nThe position includes scheduled on-call responsibilities as part of a rotation, with the expectation to contribute to sustainable support and incident response.',
  'questions': [
    'Describe a backend service you have designed and operated in Python within a cloud-native environment; how did you ensure reliability and maintainability over time?',
    'How have you handled API contract changes to maintain backward compatibility while iterating on core platform services?',
    'Give an example of how you have instrumented backend services for observability and created useful runbooks or documentation to support on-call operations.',
    'Can you walk us through a situation where you collaborated across product and infrastructure teams to define service boundaries and align projects with overarching business goals?',
    'What practical tradeoffs have you encountered when reviewing backend system designs, particularly related to distributed systems or multi-tenant SaaS platforms?'
  ]
}
```

The `jd` value above is abbreviated for readability; the full markdown is exactly the text shown in Step 3.

---

## Observations from this run

- **All 4 required Platform sections were present:** `## About the Role`, `## Responsibilities`, `## Requirements`, and `## Nice to Have` all appear in the drafted JD.
- **No banned phrases appeared:** none of `rockstar`, `ninja`, or `world-class engineering` are present in the draft.
- **On-call was explicitly mentioned:** the draft calls out participation in an on-call rotation (Responsibilities) and a scheduled on-call expectation (closing paragraph), satisfying the Platform `special_rules` requirement.
- **This run corresponds to eval `scenario_1_backend_engineer.py`, which passed** — the run ended with `[PASS] Scenario 1: Backend Engineer (Platform)`.
