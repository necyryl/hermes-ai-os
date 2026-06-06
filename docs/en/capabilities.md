# Capabilities

What Hermes can do, grouped by fit. Each task lists the **primary agent** and whether
it has **objective verification** (a machine check that proves the result), because
verifiability is what makes a task safe to automate.

Rule of thumb: **if a task can be described in a Telegram message and the result is
code, text, or data — it fits. If the result is a pixel, money, or a physical action —
it does not** (without adding dedicated tools).

---

## 🟢 Strong fit — what it is built for

### 1. Web & frontend
| Task | Agent | Verifiable |
|---|---|---|
| Landing pages (responsive, sections, CTA) | Codex | ✅ build / lint |
| UI components, forms, small SPAs | Codex / Qwen | ✅ |
| HTML/CSS/JS fixes and tweaks | Qwen | ✅ |

### 2. Backend & APIs
| Task | Agent | Verifiable |
|---|---|---|
| REST endpoints, CRUD, auth | Qwen | ✅ tests |
| Database schemas & queries | Qwen | ✅ |
| Third-party API integrations | Qwen / Codex | ✅ |

### 3. Automation & bots
| Task | Agent | Verifiable |
|---|---|---|
| Telegram bots, webhooks | Qwen / Codex | ✅ |
| Cron jobs, schedulers | Qwen | ✅ |
| Glue scripts (rename 1000 files, convert formats, backups) | Qwen + DeepSeek | ✅ |

### 4. Data work
| Task | Agent | Verifiable |
|---|---|---|
| Scraping & parsing (sites, feeds, docs) | DeepSeek + Qwen | partial |
| Cleaning CSV/JSON, dedup, normalize | DeepSeek | partial |
| Aggregation, reports, format conversion | Qwen | ✅ |

### 5. Code quality
| Task | Agent | Verifiable |
|---|---|---|
| Code review, bug hunting | Codex + Claude | partial |
| Refactoring (behavior-preserving) | Codex | ✅ before/after tests |
| Debugging from a stack trace | Codex / Qwen | ✅ reproduce |
| Test generation | Qwen / Codex | ✅ |
| Docs from code (README, API docs) | DeepSeek + Claude | ❌ human-judged |

### 6. Content & copywriting
| Task | Agent | Verifiable |
|---|---|---|
| Landing copy, product descriptions | DeepSeek | ❌ |
| Ads, email, social posts (at volume) | DeepSeek | ❌ |
| SEO texts, meta, rewrites | DeepSeek | ❌ |

### 7. Translation & localization
| Task | Agent | Verifiable |
|---|---|---|
| UK ↔ EN ↔ other languages | DeepSeek | ❌ |
| Localizing UI strings / content | DeepSeek | partial |

### 8. Research & analysis
| Task | Agent | Verifiable |
|---|---|---|
| Gather sources → concise summary | DeepSeek gathers, Claude summarizes | ❌ |
| Competitive / market scan | DeepSeek + Claude | ❌ |
| Trade-off analysis with a recommendation | Claude (Analyst) | ❌ |

### 9. Business & strategy
| Task | Agent | Verifiable |
|---|---|---|
| Idea evaluation, product decisions | Claude (Opus) | ❌ human-approved |
| Planning, decomposition, roadmaps | Claude | ❌ |
| Intake triage (classify requests, draft replies) | DeepSeek + Claude | partial |

---

## 🟡 Possible with light extension

The codebase is modular (`src/agents/`, intents, `architecture/skills_lifecycle.md`),
so these need configuration or a small new module, not a rewrite:

- **Content factory** — mass templated posts/articles (new intent + skill).
- **Knowledge base over your files** — Claude has file access; point it at a docs folder → "ask my documentation".
- **Multi-client pipeline** — memory already has a client profile; extend to several clients with tone/history.
- **Add a model** — e.g. a vision model for screenshots/images (new agent file).
- **Scheduled tasks** — daily digests, monitoring, auto-reports (cron + bot).
- **External tools / MCP** — wire a browser, database, or third-party API as tools.

---

## 🟠 Trading-adjacent — tooling only, never execution

Hermes will build everything **up to the trigger**; you place the order yourself.

- Data pipelines: pull OHLCV / news, clean, store — DeepSeek + Qwen
- Backtesting scripts, indicators — Codex (✅ verifiable!)
- Alert bots: "price crossed level / RSI < 30 → ping me in Telegram"
- Trade journal: analyze past trades, stats, patterns
- News research & summaries — Claude

It will **not** execute trades or move money. See the "not suitable" reasoning below.

---

## 🔴 Not suitable

- **Real-time parallel heavy local work** — VRAM bottleneck; local tasks run serially.
- **Autonomous money / trade execution** — irreversible and unverifiable before the fact;
  blocked by guardrails by design.
- **Image / video / audio generation** — not in the stack.
- **GUI apps / complex browser automation** — requires dedicated tools first.
- **Large-scale document analysis at premium cost** — hits limits/cost.
- **Mission-critical autonomy** — this is an assistant, not an autopilot for
  irreversible decisions.

---

## Why verification matters

The whole system is built on a loop: **do → verify → retry → escalate**. Tasks with an
objective check (✅) are the safest to automate end-to-end. Tasks judged by humans (❌)
still work, but a person should review them before they ship — which is exactly why the
human-approval guardrail exists for critical and business intents.
