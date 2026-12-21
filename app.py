"""
app.py
------
LLM Cost Router — Streamlit version.
Routes each query to a cheap or expensive Groq model based on complexity,
tracks actual spend vs a "what if we always used the big model" baseline.

Run with:
    streamlit run app.py
"""

import os
import re
import time

import streamlit as st
from groq import Groq

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
st.set_page_config(page_title="LLM Cost Router", page_icon="💸", layout="wide")

GROQ_API_KEY = os.getenv("GROQ_API_KEY") or st.secrets.get("GROQ_API_KEY", None)

SIMPLE_MODEL = "openai/gpt-oss-20b"
COMPLEX_MODEL = "openai/gpt-oss-120b"

PRICING = {
    SIMPLE_MODEL: {"input": 0.075, "output": 0.30},
    COMPLEX_MODEL: {"input": 0.15, "output": 0.60},
}

COMPLEXITY_KEYWORDS = [
    "compare", "analyze", "design", "trade-off", "tradeoff",
    "step by step", "architecture", "evaluate", "pros and cons",
    "explain in depth", "walk through", "optimize",
]
SIMPLE_PATTERNS = ["what is", "who is", "define", "list"]
LONG_QUERY_THRESHOLD = 300


@st.cache_resource
def get_client():
    if not GROQ_API_KEY:
        return None
    return Groq(api_key=GROQ_API_KEY)


def select_model(query: str):
    q = query.lower().strip()
    if len(q) > LONG_QUERY_THRESHOLD:
        return COMPLEX_MODEL, "complex"

    if (
        q.count("?") >= 2
        or re.search(r"\band\s+also\b", q)
        or re.search(r"\b(?:explain\s+why|how\s+would\s+you|walk\s+me\s+through)\b", q)
    ):
        return COMPLEX_MODEL, "complex"

    query_tokens = re.findall(r"\b[\w'-]+\b", q)
    clause_connectors = re.findall(r"\b(?:and|but|because|while|although|whereas|then)\b", q)
    if len(query_tokens) >= 35 and len(clause_connectors) >= 2:
        return COMPLEX_MODEL, "complex"

    # A direct factual prompt such as "What is software architecture?" stays simple.
    if any(q.startswith(p) for p in SIMPLE_PATTERNS):
        return SIMPLE_MODEL, "simple"

    extra = ("debug", "debugging", "prove", "proof", "deadlock", "memory leak", "migrate", "thread-safe")
    keyword_pattern = "|".join(re.escape(kw.strip()) for kw in (*COMPLEXITY_KEYWORDS, *extra))
    if re.search(rf"\b(?:{keyword_pattern})(?:s|d|ing)?\b", q):
        return COMPLEX_MODEL, "complex"
    return SIMPLE_MODEL, "simple"


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def calc_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    rates = PRICING[model]
    return (input_tokens / 1_000_000) * rates["input"] + (output_tokens / 1_000_000) * rates["output"]


def baseline_cost(input_tokens: int, output_tokens: int) -> float:
    return calc_cost(COMPLEX_MODEL, input_tokens, output_tokens)


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
if "log" not in st.session_state:
    st.session_state.log = []


def record_request(query, model, complexity, input_tokens, output_tokens, answer):
    actual = calc_cost(model, input_tokens, output_tokens)
    base = baseline_cost(input_tokens, output_tokens)
    entry = {
        "query": query,
        "model": model,
        "complexity": complexity,
        "answer": answer,
        "actual_cost": actual,
        "baseline_cost": base,
        "saved": base - actual,
        "ts": time.time(),
    }
    st.session_state.log.insert(0, entry)
    return entry


def get_stats():
    log = st.session_state.log
    total_actual = sum(e["actual_cost"] for e in log)
    total_baseline = sum(e["baseline_cost"] for e in log)
    total_saved = total_baseline - total_actual
    pct_saved = (total_saved / total_baseline * 100) if total_baseline > 0 else 0.0
    return {
        "total_requests": len(log),
        "total_cost_actual": total_actual,
        "total_cost_if_always_big_model": total_baseline,
        "total_saved": total_saved,
        "percent_saved": round(pct_saved, 1),
        "recent_requests": log[:10],
    }


# ---------------------------------------------------------------------------
# Styling — color-coded badges
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .badge-simple {
        display: inline-block;
        background: rgba(107,207,143,0.15);
        color: #6bcf8f;
        font-size: 13px;
        font-weight: 600;
        padding: 4px 12px;
        border-radius: 999px;
        border: 1px solid rgba(107,207,143,0.4);
    }
    .badge-complex {
        display: inline-block;
        background: rgba(240,168,104,0.15);
        color: #f0a868;
        font-size: 13px;
        font-weight: 600;
        padding: 4px 12px;
        border-radius: 999px;
        border: 1px solid rgba(240,168,104,0.4);
    }
    .hero-stat {
        text-align: center;
        padding: 1.5rem 0 0.5rem 0;
    }
    .hero-number {
        font-size: 56px;
        font-weight: 700;
        color: #f0a868;
        line-height: 1;
    }
    .hero-label {
        font-size: 14px;
        color: #9a9aa2;
        letter-spacing: 0.04em;
        margin-top: 4px;
    }
    .table-scroll {
        max-height: 260px;
        overflow-y: auto;
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Hero stat — above the fold
# ---------------------------------------------------------------------------
def render_hero(slot, data):
    slot.markdown(
        f'<div class="hero-stat"><div class="hero-number">{data["percent_saved"]}% CHEAPER</div>'
        '<div class="hero-label">ESTIMATED SAVINGS &middot; SMARTER MODEL ROUTING</div></div>',
        unsafe_allow_html=True,
    )


stats = get_stats()
hero = st.empty()
render_hero(hero, stats)

st.title("LLM Cost Router")
st.caption(
    "Routes each query to GPT-OSS 20B or GPT-OSS 120B based on "
    "complexity, and tracks what you would have paid if every request went to the big model."
)

client = get_client()
if client is None:
    st.error("GROQ_API_KEY not set. Add it under Settings → Secrets on Streamlit Cloud, "
              "or in a local .env / environment variable.")

with st.form("query_form", clear_on_submit=True):
    query = st.text_input(
        "Ask something",
        placeholder="e.g. 'What is FastAPI?' or 'Compare LangGraph and CrewAI in depth'",
    )
    submitted = st.form_submit_button("Route", disabled=(client is None))

if submitted and query.strip():
    model, complexity = select_model(query)
    with st.spinner(f"Routing to {model}..."):
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": query}],
        )
        answer = response.choices[0].message.content

        usage = getattr(response, "usage", None)
        input_tokens = getattr(usage, "prompt_tokens", None) or estimate_tokens(query)
        output_tokens = getattr(usage, "completion_tokens", None) or estimate_tokens(answer)

        entry = record_request(query, model, complexity, input_tokens, output_tokens, answer)

    badge_class = "badge-simple" if complexity == "simple" else "badge-complex"
    st.markdown(
        f'<span class="{badge_class}">Routed to {model} · {complexity}</span>',
        unsafe_allow_html=True,
    )
    st.write("")
    st.write(answer)
    stats = get_stats()  # refresh after new entry
    render_hero(hero, stats)

# ---------------------------------------------------------------------------
# Headline stats — 3 columns
# ---------------------------------------------------------------------------
st.write("")
col1, col2, col3 = st.columns(3)
col1.metric("Total Requests", stats["total_requests"])
col2.metric("Saved", f"${stats['total_saved']:.6f}")
col3.metric("% Saved", f"{stats['percent_saved']}%")

with st.expander("Show cost breakdown"):
    c1, c2 = st.columns(2)
    c1.metric("Actual Spend", f"${stats['total_cost_actual']:.6f}")
    c2.metric("If Always Big Model", f"${stats['total_cost_if_always_big_model']:.6f}")

# ---------------------------------------------------------------------------
# Recent requests — capped height, scrollable
# ---------------------------------------------------------------------------
st.subheader("Recent Requests")
if not stats["recent_requests"]:
    st.caption("No requests yet — try the box above.")
else:
    st.dataframe(
        [
            {
                "Query": e["query"],
                "Routed To": e["model"],
                "Cost": f"${e['actual_cost']:.6f}",
                "Saved": f"${e['saved']:.6f}",
            }
            for e in stats["recent_requests"]
        ],
        hide_index=True,
    )

if st.button("Reset stats"):
    st.session_state.log = []
    st.rerun()