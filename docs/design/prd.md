---
doc_type: prd
status: draft
depends_on: []
last_updated: 2026-08-02
---

# Oracle — PRD

## Problem Statement & Goals
Oracle is a personal, self-hosted ChatGPT-equivalent built as a learning/portfolio project. The goal isn't to solve an acute pain point — it's to demonstrate breadth across the modern agentic LLM stack: tool use (web search, tabular data Q&A), document ingestion and RAG, and multi-model routing across local and cloud backends. Scope decisions favor covering many distinct agentic patterns, even at a basic level, over polishing a single vertical deeply.

## Target Persona
| Persona | Needs | Role / Permissions |
|---|---|---|
| Owner/operator (single user) | A private, self-hosted assistant they fully control — chat, ask questions about their own documents/spreadsheets, get current information via web search, and choose which model (local or cloud) answers each conversation | Sole user; no role split — single account, full access, no admin/end-user distinction |

## Feature Scope

### Must-haves (MVP)
- **Text chat** — core conversational loop with an LLM, streamed responses
- **Persistent conversation history** — conversations are saved, listed, searchable, and resumable across sessions
- **Custom instructions / system prompt** — user can set persistent preferences or a persona applied across all conversations
- **Document ingestion — PDF** — upload a PDF, extract text (with OCR fallback for scanned pages), and answer questions about its contents
- **Document ingestion — Word / plain text / Markdown** — upload and extract content from these formats for the same Q&A flow
- **Document ingestion — images (vision/OCR)** — upload an image or screenshot and have the model read or describe it
- **Conversational Q&A over tabular data** — upload a spreadsheet (Excel or CSV) and ask natural-language questions (e.g. "what's the total revenue by region?") and get computed answers. Note: whether this is implemented via generated SQL, an MCP server, in-memory dataframe queries, or another mechanism is a Technical Design Document (`/tech-docs tdd`) decision, not a product-scope one — this PRD only commits to the capability.
- **Web search tool** — the agent can decide to search the web mid-conversation and cite sources for current or out-of-training-data information
- **Model switching (local ↔ cloud)** — user can choose, per conversation, whether the assistant runs on a local model or a cloud API model. Note: the specific local inference approach(es) (e.g. Ollama for single-request serving vs. vLLM for concurrent multi-session serving) and which cloud providers are supported are TDD-territory decisions, not product scope — this PRD only commits to the switching capability existing.

### Nice-to-haves
- Code execution / sandbox (model writes and runs code, e.g. Python, to compute things or produce files)
- Memory across conversations (assistant recalls facts/preferences from past conversations, beyond just history)
- Image generation (text-to-image)
- Voice input/output (speech-to-text input, text-to-speech playback)
- Conversation organization (folders/projects grouping related conversations)
- Charting/visualization generated from uploaded tabular data

### Out-of-scope
- Multi-tenant/team accounts and an admin console (single user only — no user management, billing, or org-level admin)
- Mobile native apps (web UI only; no iOS/Android app)
- Fine-tuning custom models (inference only, against existing local or cloud models)
- Third-party plugin/app marketplace (no ecosystem for external developers)

## User Stories & Acceptance Criteria
| User Story | Feature | Summary |
|---|---|---|
| [Chat with persistent history](prd/chat-with-persistent-history.md) | Persistent conversation history | Conversations are saved and resumable across sessions |
| [Set custom instructions](prd/set-custom-instructions.md) | Custom instructions / system prompt | User-defined preferences apply across all conversations |
| [Ask questions about a PDF](prd/ask-questions-about-a-pdf.md) | Document ingestion — PDF | Upload a PDF and get answers grounded in its content |
| [Ask questions about a Word/text/Markdown file](prd/ask-questions-about-office-docs.md) | Document ingestion — Word/text/MD | Upload a text-based doc and get answers grounded in its content |
| [Ask about an uploaded image](prd/ask-about-an-uploaded-image.md) | Document ingestion — images | Upload an image and get it read/described |
| [Query a spreadsheet in natural language](prd/query-a-spreadsheet.md) | Conversational Q&A over tabular data | Upload Excel/CSV and ask computed questions about it |
| [Get current information via web search](prd/web-search.md) | Web search tool | Agent searches the web and cites sources when needed |
| [Switch between local and cloud models](prd/switch-model-backend.md) | Model switching | Pick local or cloud model per conversation |

### [See individual story files for Given/When/Then](prd/)

## Success Metrics (KPIs)
Framework: **HEART** (Happiness, Engagement, Adoption, Retention, Task success) — chosen over AARRR because this is a single-user tool, not a growth-stage product with acquisition/referral/revenue concerns.

| Metric | Target | How measured |
|---|---|---|
| Task success | ≥ 80% of document/spreadsheet Q&A queries answered correctly on the first try, without follow-up correction | Manual spot-check log of query outcomes during dogfooding |
| Adoption | All 8 must-have capabilities (chat, history, custom instructions, PDF/doc/image ingestion, tabular Q&A, web search, model switching) used at least once in an end-to-end demo | Demo walkthrough checklist |
| Engagement | Used in place of ChatGPT for real personal tasks at least 3x/week | Self-reported usage log |
| Retention | Still in active use 4 weeks after MVP completion (not abandoned post-build) | Usage log / last-session date |
| Happiness | Subjective satisfaction ≥ 4/5 rating vs. ChatGPT for the same task types | Self-rating after each real-task session |

## Related
