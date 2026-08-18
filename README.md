# AnvAIa 2.0 Workshop — JD Agent

Hands-on agentic workshop use case. Your team will build an autonomous agent, present it, and document the agent-building conversation along the way.

## Use case requirements

Full specification — problem statement, what to build, suggested tools & tech, expected deliverables, AI prompt strategy, and conversation log requirements — lives in **[use_case_details.md](use_case_details.md)**. Read it first. Do not edit it.

## Approved AI tools

Only the following are permitted for this workshop:

- **GitHub Copilot** (Copilot Chat in VS Code)
- **Cursor**

## Repo structure (fixed)

```
.
├── src/                              # Agent implementation code
├── tools/                            # Each tool call the agent can make, encapsulated
├── evals/                            # At least 3 golden scenarios (happy path, edge case, adversarial)
├── presentation/
│   └── index.html                    # Final presentation, single-file HTML
├── conversation-log/
│   ├── raw/                          # Native chat exports from Copilot / Cursor
│   └── CONVERSATION_LOG.md           # Curated log (template provided)
├── AGENT.md                          # Agent contract: goals, tools, guardrails, human-in-loop points
├── AGENT_TRACE.md                    # One full execution trace: plan → tool calls → observations → output
├── use_case_details.md               # Use case spec — do not edit
└── README.md
```

## Deliverables

### 1. Agent code — `src/` and `tools/`
Implementation of the agent per the **What to Build (Automation)** and **Tools & Tech (Suggested)** sections of `use_case_details.md`. Each tool the agent can call (API, DB, file system, etc.) should be a clearly separated module under `tools/`.

### 2. `AGENT.md` — the agent contract
Define, before writing code:
- **Goal** — what the agent is trying to achieve
- **Tools** — the exact list of tools/APIs it can call
- **Guardrails** — what it must NOT do without explicit human approval (irreversible actions: merges, deploys, deletions, spend, external notifications)
- **Success criteria** — how you know the agent did its job correctly

### 3. Evals — `evals/`
At least 3 golden scenarios: one happy path, one edge case, one adversarial/failure case. Each eval should assert the agent's final output AND that it respected its guardrails.

### 4. Presentation — `presentation/index.html`
Single-file HTML deck. Cover:
- Problem statement
- Agent architecture (planner/executor/verifier or multi-agent roles)
- Demo / execution trace walkthrough
- Guardrails and human-in-loop checkpoints
- Outcomes & learnings

### 5. Conversation Log — `conversation-log/`
Required by the **Conversation Log Requirements** in `use_case_details.md`.

**a. Capture raw chats** (built-ins only — no extensions):
- **Copilot Chat (VS Code):** `Ctrl+Shift+P` → `Chat: Export...` → save under `conversation-log/raw/` as `copilot-<topic>-<YYYYMMDD>.md`
- **Cursor:** chat panel `⋯` → `Export Chat` → save under `conversation-log/raw/` as `cursor-<topic>-<YYYYMMDD>.md`
- Export at the end of every work session. Re-exporting replays the full session — one export per day is fine.

**b. Fill in `conversation-log/CONVERSATION_LOG.md`** (template pre-committed). It captures:
1. Agent design prompt — how you defined goal, tools, and guardrails
2. Biggest debugging moment — what broke in the plan/execute/verify loop, prompt that fixed it, iterations
3. Final polish prompt — e.g. tuning a human-in-loop checkpoint or memory

Each entry needs: timestamp, tool used (Copilot/Cursor), verbatim prompt, AI response excerpt, outcome (**Accepted / Modified / Rejected**), and total prompt count.

### 6. `AGENT_TRACE.md`
Attach one full agent execution trace: the plan it formed, each tool call it made with inputs/outputs, and the final result. This is separate from the conversation log — it's evidence the agent actually ran, not just that you chatted about it.

## Submission checklist

Before the workshop ends, your team's `main` branch must contain:

- [ ] `src/` and `tools/` — working agent code
- [ ] `AGENT.md` — goals, tools, guardrails, success criteria defined
- [ ] `evals/` — at least 3 golden scenarios, passing
- [ ] `presentation/index.html` — final HTML deck
- [ ] `conversation-log/raw/` — at least one native chat export
- [ ] `conversation-log/CONVERSATION_LOG.md` — all three sections complete, no `<TODO>` markers left
- [ ] `AGENT_TRACE.md` — one full execution trace attached
- [ ] No edits to `use_case_details.md` or `README.md`
- [ ] **No secrets committed** — no API keys, tokens, passwords, connection strings, certificates, or other sensitive data anywhere in the repo (including `conversation-log/raw/` exports and `AGENT_TRACE.md` — scrub them before commit)
