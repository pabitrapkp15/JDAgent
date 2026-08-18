# JD Agent

## Problem Statement

Hiring managers spend 1–2 hours writing job descriptions from scratch for each open role — often producing inconsistent, low-quality descriptions that fail to attract the right candidates. One-shot JDs drift from team voice and repeat past mistakes. Teams need an assistant that drafts JDs from historical accepted JDs + team style memory and generates role-tailored screening questions.

## What to Build (Automation)

Agent takes role + team, drafts JD from historical accepted JDs + team style memory, posts to careers site after human review, auto-generates screening questions tailored to the role.

## Tools & Tech (Suggested)

Framework: LangGraph | LLM: Claude 4 Sonnet (fallback: OpenAI GPT-4o / o1 if Claude API key not available) | Integrations: ATS API (Greenhouse/Workday), historical-JD vector store | Memory: SQLite/Redis for short-term, vector store (Chroma/PGVector) for long-term | Coding tools: GitHub Copilot + Cursor (only approved AI coding tools)

## Expected Deliverables

Working agent code in src/ | AGENT.md (goals, tools, guardrails, human-in-loop points) | tools/ folder with each tool call encapsulated | evals/ with at least 3 golden scenarios | AGENT_TRACE.md showing one full execution | presentation/index.html demo | README.md | historical JD ingestion pipeline

## AI Prompt Strategy (Top 3 Prompts)

1. 'Design an agent for JD Agent. Its goal is <X>. It can call these tools: get_role, retrieve_style_memory, draft_jd, generate_screening_qs, publish. It must ask a human before <irreversible action>. Draft the agent.py skeleton with a planner → executor → verifier loop.'
2. 'The executor call to <tool> failed with <error>. Add retry-with-backoff + fallback logic. Show me the updated node.'
3. 'Write 3 eval scenarios (happy path, edge case, adversarial) with expected traces. Include one where the agent must verify {verify_hint} before finalizing.'

## Conversation Log Requirements

REQUIRED LOG:
1. Agent design prompt: how you defined the agent's goal, tools, and guardrails
2. Biggest debugging moment: what broke in the plan/execute/verify loop, prompt that fixed it, iterations
3. Final polish prompt (e.g. tuning the human-in-loop checkpoint or memory)

FORMAT: Markdown, timestamps, tool used (Copilot/Cursor), outcome (Accepted/Modified/Rejected), total prompt count.
ADDITIONAL: Attach one full agent execution trace (plan → tool calls → observations → final output) as AGENT_TRACE.md.
