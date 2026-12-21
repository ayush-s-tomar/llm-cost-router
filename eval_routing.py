"""Measure how often select_model picks the labeled tier."""

import ast
from pathlib import Path

CASES = [
    ("What is FastAPI?", "simple"),
    ("Who is the creator of Python?", "simple"),
    ("Define idempotency.", "simple"),
    ("List three Python web frameworks.", "simple"),
    ("Translate 'good morning' into Hindi.", "simple"),
    ("What year was Git released?", "simple"),
    ("What is the capital of France?", "simple"),
    ("Give me a synonym for 'quick'.", "simple"),
    ("Who is a famous UI designer?", "simple"),
    ("What is software architecture?", "simple"),
    ("Compare REST and GraphQL for a mobile app.", "complex"),
    ("Design a rate limiter for a public API.", "complex"),
    ("Analyze the trade-offs of microservices.", "complex"),
    ("Walk through how OAuth2 authorization code flow works.", "complex"),
    ("Optimize this SQL query that scans 10 million rows.", "complex"),
    ("Why does my async Python service deadlock under load?", "complex"),
    ("Prove that the square root of 2 is irrational.", "complex"),
    ("Debug a memory leak in a long-running Node process.", "complex"),
    ("How would you migrate a live database with no downtime?", "complex"),
    ("Write a thread-safe LRU cache in Python.", "complex"),
]

WANTED = {"SIMPLE_MODEL", "COMPLEX_MODEL", "COMPLEXITY_KEYWORDS",
          "SIMPLE_PATTERNS", "LONG_QUERY_THRESHOLD", "select_model"}


def load_router():
    """Load only the routing code, so Streamlit and Groq are not started."""
    tree = ast.parse(Path(__file__).with_name("app.py").read_text(encoding="utf-8"))
    nodes = [
        n for n in tree.body
        if (isinstance(n, ast.FunctionDef) and n.name in WANTED)
        or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) in WANTED)
    ]
    namespace = {}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), "app.py", "exec"), namespace)  # noqa: S102 - runs our own app.py
    return namespace["select_model"]


def main():
    select_model = load_router()
    correct = 0
    for query, expected in CASES:
        got = select_model(query)[1]
        correct += got == expected
        if got != expected:
            print(f"MISS expected={expected} got={got}: {query}")
    print(f"Accuracy: {correct}/{len(CASES)} ({correct / len(CASES):.0%})")


if __name__ == "__main__":
    main()