# ⚡ LLM Cost Router

<!-- TODO (verify before publishing): Groq shut down llama-3.1-8b-instant and llama-3.3-70b-versatile
on 2026-08-16 for free/developer tiers. If app.py still calls those model IDs, the live demo returns
model_not_found errors. Migrate the two tiers (Groq's named replacements: openai/gpt-oss-20b cheap,
openai/gpt-oss-120b expensive), update the pricing constants from groq.com/pricing, then update the
model names, prices and the "~11x" claim in "Why this exists" and "Live Demo" below. -->

<p align="left">
  <a href="https://github.com/ayush-s-tomar/llm-cost-router/actions/workflows/ci.yml"><img src="https://github.com/ayush-s-tomar/llm-cost-router/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/ayush-s-tomar/llm-cost-router" alt="License"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.10%2B-blue" alt="Python 3.10+"></a>
  <a href="https://streamlit.io/"><img src="https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit"></a>
  <a href="https://groq.com/"><img src="https://img.shields.io/badge/Powered%20by-Groq-orange" alt="Groq"></a>
  <a href="https://llm-cost-router.streamlit.app/"><img src="https://static.streamlit.io/badges/streamlit_badge_black_white.svg" alt="Streamlit App"></a>
  <a href="https://github.com/ayush-s-tomar/llm-cost-router/stargazers"><img src="https://img.shields.io/github/stars/ayush-s-tomar/llm-cost-router?style=social" alt="Stars"></a>
  <a href="https://github.com/ayush-s-tomar/llm-cost-router/commits/main"><img src="https://img.shields.io/github/last-commit/ayush-s-tomar/llm-cost-router" alt="Last commit"></a>
</p>

> **TL;DR:** A Streamlit app that routes each query to a cheap or expensive Groq model based on complexity — using a free heuristic, not another LLM call to decide — then shows a live dashboard of what you actually spent vs. what you'd have spent if every request went to the big model.

**🔗 Live demo:** [llm-cost-router.streamlit.app](https://llm-cost-router.streamlit.app/)

## Contents

- [Live Demo](#live-demo)
- [Why this exists](#why-this-exists)
- [How routing works](#how-routing-works)
- [Quickstart](#quickstart-terminal)
- [Deploying to Streamlit Community Cloud](#deploying-to-streamlit-community-cloud)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Notes](#notes)
- [Known Limitations](#known-limitations)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)
- [Author](#author)

---

## Live Demo

![LLM Cost Router demo](assets/demo.gif)

### Screenshots

![LLM Cost Router dashboard showing live savings](assets/demo.png)

### Video Walkthrough

https://github.com/user-attachments/assets/ed43ddfa-fc49-4b12-b89d-9452307dddb0

A simple query (`"What is FastAPI?"`) routes to **Llama 3.1 8B Instant** and costs `$0.000047`. A complex query (`"Compare LangGraph and CrewAI in depth..."`) correctly routes to **Llama 3.3 70B Versatile** instead — the router isn't just always picking the cheap model, it's making a real complexity-based call.

---

## Why this exists

Most agent projects call one model for everything, regardless of whether the query is "what is X" or "design a distributed system architecture." That's money left on the table.

This router classifies each query with a near-free heuristic (no LLM call needed just to decide which LLM to call), sends simple queries to **Llama 3.1 8B Instant** (`$0.05` / `$0.08` per 1M input/output tokens) and complex ones to **Llama 3.3 70B Versatile** (`$0.59` / `$0.79` per 1M tokens) — an **~11x price gap** — and tracks the savings.

## How routing works

The classifier in `app.py` checks for:

- Query length (very long queries default to the big model)
- Complexity keywords (`"compare"`, `"analyze"`, `"design"`, `"trade-off"`, `"step by step"`, etc.)
- Simple-query patterns (`"what is"`, `"who is"`, `"define"`, `"list"`)

No ML model, no extra API call — routing decisions have to be free or they defeat the purpose.

---

## Quickstart (terminal)

```powershell
# 1. Clone the repo
git clone https://github.com/ayush-s-tomar/llm-cost-router.git
cd llm-cost-router

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up your Groq API key (Streamlit secrets, not .env)
New-Item -ItemType Directory -Force -Path .streamlit | Out-Null
[System.IO.File]::WriteAllText(
    "$PWD\.streamlit\secrets.toml",
    'GROQ_API_KEY = "your-key-here"' + "`n",
    (New-Object System.Text.UTF8Encoding $false)
)
# Get a free key at https://console.groq.com

# 5. Run the app
python -m streamlit run app.py
```

Open **http://localhost:8501** — type a query in the box:

- Try `What is FastAPI?` → routes to the cheap model
- Try `Compare LangGraph and CrewAI in depth, covering architecture trade-offs` → routes to the expensive model

Watch the **"Saved"** and **"% Saved"** numbers update as you send more queries.

---

## Deploying to Streamlit Community Cloud

Push to GitHub, connect the repo at [share.streamlit.io](https://share.streamlit.io), and add `GROQ_API_KEY` under **Settings → Secrets** in the same TOML format as `.streamlit/secrets.toml`. Never commit that file — it's already in `.gitignore`.

---

## Architecture

```
llm-cost-router/
├── app.py                       Streamlit app: UI, routing logic, Groq calls, live dashboard
├── requirements.txt             dependencies
├── .streamlit/secrets.toml      local-only Groq key (gitignored)
└── assets/                      screenshots, GIF, and video used in this README
```

---

## Tech Stack

| Layer | Tech |
|---|---|
| UI / App | Streamlit |
| LLM Provider | Groq API |
| Language | Python 3.10+ |
| Linting / CI | Ruff, GitHub Actions |
| Deployment | Streamlit Community Cloud |

---

## Notes

- Pricing constants are from groq.com/pricing as of July 2026 — update them if Groq changes rates.
- `httpx` is pinned below 0.28 — newer versions break the Groq SDK's client init (`unexpected keyword argument 'proxies'`).
- Token counts use the real `usage` field from Groq's API response when available, falling back to a rough character-count estimate.

---

## Known Limitations

- **Keyword-based routing has edge cases.** A query like "list the trade-offs between X and Y" contains both a simple-pattern trigger (`"list"`) and a complexity keyword (`"trade-off"`) — the classifier resolves these deterministically, but it isn't perfect, and some queries will route to the "wrong" tier relative to their actual complexity.
- **No semantic understanding.** The classifier is pattern-matching on keywords and length, not meaning — a short but genuinely hard query (e.g. a dense one-liner about a niche technical trade-off) can still get routed to the cheap model.
- **Routing accuracy hasn't been measured.** The demo shows two hand-picked queries routing correctly; there's no labeled query set yet quantifying how often the classifier picks the right tier, or whether cheap-tier answers lose quality on queries that should have gone to the big model.
- **Savings dashboard resets per session.** Cost tracking isn't persisted across sessions or users — it's a live, in-memory tally for the current browser session only.

---

## Roadmap

- [ ] **Configurable model tiers** — let a user swap in their own "cheap" and "expensive" model IDs (or read them from config) instead of hardcoding two specific models, so the tool survives the next Groq model retirement without a code change
- [ ] **Measure routing accuracy** — build a small labeled query set (simple vs. complex) and report how often the classifier picks the right tier, the way [ResumeIQ](https://github.com/ayush-s-tomar/ResumeIQ) evaluates its ATS scorer
- [ ] **Semantic routing instead of keyword matching** — swap the heuristic classifier for a tiny, cheap embedding-similarity check against a few reference queries per tier, to handle cases the current keyword list misses
- [ ] **Persist savings across sessions** — store cumulative savings in a lightweight local DB (SQLite) instead of resetting per browser session, so the dashboard reflects real cumulative usage over time

---

## Contributing

Issues and PRs are welcome. Before opening a PR, please run:

```powershell
pip install -r requirements.txt
ruff check .
```

CI runs the same checks automatically on every push and PR — see [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

## License

Released under the [MIT License](LICENSE).

## Author

**Ayush Singh Tomar** — [GitHub](https://github.com/ayush-s-tomar) · [LinkedIn](https://www.linkedin.com/in/ayushsinghtomar) · [Portfolio](https://ayush-s-tomar.vercel.app)
