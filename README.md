# ⚡ LLM Cost Router

<p align="left">
  <a href="https://github.com/ayush-s-tomar/llm-cost-router/actions/workflows/ci.yml"><img src="https://github.com/ayush-s-tomar/llm-cost-router/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://llm-cost-router.streamlit.app/"><img src="https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white" alt="Live Demo"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.10%2B-blue" alt="Python 3.10+"></a>
  <a href="https://groq.com/"><img src="https://img.shields.io/badge/Powered%20by-Groq-orange" alt="Groq"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/ayush-s-tomar/llm-cost-router" alt="License"></a>
</p>

**Route each query to a cheap or expensive model, and see exactly what you saved.** A Streamlit app that picks a Groq model by query complexity using a free heuristic (no extra LLM call to decide), then shows a live dashboard of actual spend vs. what you'd have paid sending everything to the big model.

### 🔗 [Try the live demo → llm-cost-router.streamlit.app](https://llm-cost-router.streamlit.app/)

```mermaid
flowchart LR
    Q[Your query] --> H{Heuristic<br/>classifier<br/>free, no LLM}
    H -->|simple| C[Cheap model]
    H -->|complex| E[Expensive model]
    C --> D[Live savings<br/>dashboard]
    E --> D
```

---

## Contents

[Demo](#demo) · [Why this exists](#why-this-exists) · [How routing works](#how-routing-works) · [Quickstart](#quickstart) · [Deploy](#deploying-to-streamlit-community-cloud) · [Architecture](#architecture) · [Tech Stack](#tech-stack) · [Notes](#notes) · [Limitations](#known-limitations) · [Roadmap](#roadmap) · [Contributing](#contributing)

---

## Demo

![LLM Cost Router demo](assets/demo.gif)

_The demo media was recorded with the earlier Llama models. The app now uses GPT-OSS._

A simple query (`"What is FastAPI?"`) routes to **GPT-OSS 20B**. A complex one (`"Compare LangGraph and CrewAI in depth..."`) routes to **GPT-OSS 120B** instead. The router isn't just defaulting to the cheap model; it makes a real complexity-based call.

<details>
<summary><b>📷 Dashboard screenshot and 🎥 video walkthrough</b></summary>
<br/>

![LLM Cost Router dashboard showing live savings](assets/demo.png)

<br/>

https://github.com/user-attachments/assets/ed43ddfa-fc49-4b12-b89d-9452307dddb0

</details>

---

## Why this exists

Most agent projects call one model for everything, whether the query is "what is X" or "design a distributed system architecture." That leaves money on the table.

This router classifies each query with a near-free heuristic and sends it to one of two tiers:

| Tier | Model | Input / Output per 1M tokens |
|---|---|---|
| Simple | GPT-OSS 20B | `$0.075` / `$0.30` |
| Complex | GPT-OSS 120B | `$0.15` / `$0.60` |

That's a **2x price gap**, and the dashboard tracks the savings from using it.

---

## How routing works

The classifier in `app.py` checks three signals:

- **Length:** very long queries default to the big model
- **Complexity keywords:** `"compare"`, `"analyze"`, `"design"`, `"trade-off"`, `"step by step"`, and similar
- **Simple patterns:** `"what is"`, `"who is"`, `"define"`, `"list"`

No ML model and no extra API call. Routing decisions have to be free, or they defeat the purpose.

---

## Routing accuracy

`python eval_routing.py` runs the router on 20 hand-labeled queries (10 simple, 10 complex).

| Expected tier | Routed correctly |
|---|---|
| Simple | 8 / 10 |
| Complex | 5 / 10 |
| **Total** | **13 / 20 (65%)** |

- Half of the complex queries went to the cheap model because they contain no listed keyword (debugging, proofs, concurrency).
- Two simple queries went to the expensive model because keywords match inside other text ("design" in "designer") or ignore intent ("What is software architecture?").

The set is small, was written for this project and includes deliberately hard cases. It measures tier choice only, not answer quality.

---

## Quickstart

**1. Clone and install**

```bash
git clone https://github.com/ayush-s-tomar/llm-cost-router.git
cd llm-cost-router

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**2. Add your Groq key** (free at [console.groq.com](https://console.groq.com)). The app reads Streamlit secrets, not `.env`.

*macOS / Linux*
```bash
mkdir -p .streamlit
echo 'GROQ_API_KEY = "your-key-here"' > .streamlit/secrets.toml
```

*Windows (PowerShell)*
```powershell
New-Item -ItemType Directory -Force -Path .streamlit | Out-Null
[System.IO.File]::WriteAllText(
    "$PWD\.streamlit\secrets.toml",
    'GROQ_API_KEY = "your-key-here"' + "`n",
    (New-Object System.Text.UTF8Encoding $false)
)
```

**3. Run**

```bash
python -m streamlit run app.py
```

Open **http://localhost:8501** and try:

| Query | Expected route |
|---|---|
| `What is FastAPI?` | Cheap model |
| `Compare LangGraph and CrewAI in depth, covering architecture trade-offs` | Expensive model |

Watch the **Saved** and **% Saved** numbers update as you send more queries.

---

## Deploying to Streamlit Community Cloud

1. Push to GitHub and connect the repo at [share.streamlit.io](https://share.streamlit.io).
2. Add `GROQ_API_KEY` under **Settings → Secrets**, in the same TOML format as `.streamlit/secrets.toml`.

Never commit `secrets.toml`; it's already in `.gitignore`.

---

## Architecture

```
llm-cost-router/
├── eval_routing.py           # routing accuracy check
├── app.py                    # Streamlit UI, routing logic, Groq calls, live dashboard
├── requirements.txt          # Dependencies
├── .streamlit/secrets.toml   # Local-only Groq key (gitignored)
└── assets/                   # Screenshots, GIF, and video used in this README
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

- **Pricing** constants come from groq.com/pricing as of December 2026. Update them if Groq changes rates.
- **`httpx` is pinned below 0.28.** Newer versions break the Groq SDK's client init (`unexpected keyword argument 'proxies'`).
- **Token counts** use the real `usage` field from Groq's response when available, falling back to a rough character-count estimate.

---

## Known Limitations

- **Keyword routing has edge cases.** "List the trade-offs between X and Y" contains both a simple trigger (`"list"`) and a complexity keyword (`"trade-off"`). The classifier resolves these deterministically, but some queries will land in the wrong tier.
- **No semantic understanding.** It matches keywords and length, not meaning, so a short but genuinely hard query can still go to the cheap model.
- **Routing accuracy is low on hard queries.** It scores 65% on a small labeled set (see Routing accuracy), and answer quality per tier is not measured.
- **Savings reset per session.** Cost tracking is an in-memory tally for the current browser session, not persisted across sessions or users.

---

## Roadmap

- [ ] **Configurable model tiers:** let users supply their own "cheap" and "expensive" model IDs (or read them from config), so the tool survives the next Groq model retirement without a code change
- [x] **Measure routing accuracy** on a small labeled set (`eval_routing.py`)
- [ ] **Semantic routing:** replace the keyword heuristic with a tiny embedding-similarity check against a few reference queries per tier
- [ ] **Persist savings:** store cumulative savings in SQLite so the dashboard reflects real usage over time

---

## Contributing

Issues and PRs are welcome. Before opening a PR, run:

```bash
pip install -r requirements.txt
ruff check .
```

CI runs the same checks on every push and PR (see [`ci.yml`](.github/workflows/ci.yml)).

## License

Released under the [MIT License](LICENSE).

## Author

**Ayush Singh Tomar**: [GitHub](https://github.com/ayush-s-tomar) · [LinkedIn](https://www.linkedin.com/in/ayushsinghtomar) · [Portfolio](https://ayush-s-tomar.vercel.app)
