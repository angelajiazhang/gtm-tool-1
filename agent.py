"""
Research agent for the Applied Compute GTM tool.

For each company it:
  1. Searches DuckDuckGo for recent news and AI initiatives
  2. Sends context to Claude to analyze fit and draft an outbound email
  3. Returns structured JSON consumed by app.py and database.py
"""

import json
import time
import anthropic
from duckduckgo_search import DDGS

SYSTEM_PROMPT = """You are a GTM research agent for Applied Compute, a company that builds domain-specific AI intelligence for enterprises.

About Applied Compute:
- Builds AI that handles repetitive, judgment-intensive enterprise workflows through post-training on proprietary data
- The AI learns the company's specific language, contracts, processes, and domain expertise — it is not a generic LLM
- Key use cases: contract review and drafting, compliance monitoring, internal knowledge copilots, document intelligence, regulatory analysis, support automation, legal ops, clinical documentation, underwriting assistance
- Strongest fit: industries with high document volume, regulatory burden, or knowledge-worker workflows where accuracy and judgment matter
- Post-training on proprietary data is the core differentiator — the model becomes fluent in the client's specific domain
- Best personas to reach: Chief Data Officer, Chief AI Officer, VP of Engineering, General Counsel, Chief Product Officer, CTO, Head of Legal Operations, Head of AI/ML Platform

The outbound emails are written by Angela, a senior sales rep at Applied Compute. Her style:
- Warm, direct, and research-driven — she references something specific about the company
- Never sounds like a mass email
- Respects executive time — gets to the point fast
- Does not oversell or use hype language
- Email body: 100–150 words, first person, no subject line in the body
- Opens with a specific observation about the company (from news or their known context), then bridges to Applied Compute's value, then a clear, low-friction ask (15-minute call)"""


def search_company(company_name: str) -> str:
    """Pull recent signals via DuckDuckGo. Returns a plain-text summary."""
    snippets = []

    try:
        with DDGS() as ddgs:
            # Recent news
            news = list(ddgs.news(
                f"{company_name} AI artificial intelligence strategy initiative 2025 2026",
                max_results=5,
            ))
            for item in news:
                title = item.get("title", "")
                body = item.get("body", "")[:220]
                snippets.append(f"[NEWS] {title} — {body}")

            time.sleep(1.2)  # avoid rate limiting

            # Tech/AI hiring signals
            tech = list(ddgs.text(
                f"{company_name} chief AI officer data officer machine learning platform team",
                max_results=3,
            ))
            for item in tech:
                title = item.get("title", "")
                body = item.get("body", "")[:180]
                snippets.append(f"[WEB] {title} — {body}")

    except Exception as exc:
        snippets.append(f"[SEARCH UNAVAILABLE] {exc}")

    if not snippets:
        return "No recent signals found. Base analysis on industry knowledge and typical workflows."

    return "\n".join(snippets[:8])


def research_company(company_name: str, industry: str, api_key: str) -> dict:
    """
    Research a company and generate a personalized outbound draft.

    Returns a dict with keys:
        use_case, target_team, target_persona, why_now, priority_score,
        email_subject, email_body, next_touch, next_touch_rationale, news_context
    """
    news_context = search_company(company_name)

    user_message = f"""Company: {company_name}
Industry: {industry}

Recent signals:
{news_context}

Analyze this company and return a JSON object with EXACTLY these fields (no extra text, just valid JSON):

{{
  "use_case": "The single most relevant Applied Compute use case for this company — one sentence",
  "target_team": "The internal team or department to target (e.g., Legal Operations, AI Platform, Risk & Compliance)",
  "target_persona": "The specific title to reach out to first (e.g., General Counsel, Chief Data Officer, VP Engineering)",
  "why_now": "Why this company is worth pursuing right now based on the signals — 1–2 sentences",
  "priority_score": 4,
  "email_subject": "A specific, non-generic subject line under 60 characters",
  "email_body": "Full email body 100–150 words — from Angela at Applied Compute, first person, opens with a specific observation about the company, bridges to Applied Compute value, ends with a request for a 15-minute call",
  "next_touch": "one of: deck | case_study | technical_note | follow_up",
  "next_touch_rationale": "Why this next touch makes the most sense for this company — one sentence"
}}

priority_score must be an integer 1–5 where 5 = highest urgency based on news signals and strategic fit."""

    client = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )

    raw = response.content[0].text.strip()

    # Strip markdown code fences if Claude wraps in them
    if raw.startswith("```"):
        parts = raw.split("```")
        raw = parts[1] if len(parts) > 1 else raw
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    result = json.loads(raw)
    result["news_context"] = news_context
    return result
