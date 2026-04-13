"""
Research agent for the Applied Compute GTM tool.

For each company it:
  1. Searches DuckDuckGo for recent news and AI initiatives
  2. Sends context to Claude to analyze fit and draft an outbound email
  3. Returns structured JSON with sources consumed by app.py and database.py

Optional: set APOLLO_API_KEY in .env for higher-quality contact discovery.
"""

import json
import os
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


def search_company(company_name: str) -> tuple:
    """
    Search for recent signals about a company.

    Returns:
        (context_string, sources_list)
        sources_list: list of {title, url, snippet, source_type}
    """
    sources = []
    snippets = []

    try:
        with DDGS() as ddgs:
            # Recent AI/strategy news
            news = list(ddgs.news(
                f"{company_name} AI artificial intelligence strategy initiative 2025 2026",
                max_results=5,
            ))
            for item in news:
                title = item.get("title", "")
                body = item.get("body", "")
                url = item.get("url", item.get("link", ""))
                sources.append({
                    "title": title,
                    "url": url,
                    "snippet": body[:400],
                    "source_type": "news",
                })
                snippets.append(f"[NEWS] {title} — {body[:220]}")

            time.sleep(1.2)

            # Leadership and AI team signals
            tech = list(ddgs.text(
                f"{company_name} chief AI officer data officer machine learning platform team",
                max_results=3,
            ))
            for item in tech:
                title = item.get("title", "")
                body = item.get("body", "")
                url = item.get("href", "")
                sources.append({
                    "title": title,
                    "url": url,
                    "snippet": body[:400],
                    "source_type": "web",
                })
                snippets.append(f"[WEB] {title} — {body[:180]}")

    except Exception as exc:
        snippets.append(f"[SEARCH UNAVAILABLE] {exc}")

    context = (
        "\n".join(snippets[:8])
        if snippets
        else "No recent signals found. Base analysis on industry knowledge and typical workflows."
    )
    return context, sources[:8]


def find_contact(
    company_name: str,
    target_persona: str,
    api_key: str,
    apollo_key: str = "",
) -> dict:
    """
    Find the specific person to contact at this company.

    Uses Apollo.io if APOLLO_API_KEY is set, otherwise falls back to
    web search + Claude to identify the most likely person by name and LinkedIn.
    """
    # ── Apollo path ───────────────────────────────────────────────────────────
    if apollo_key:
        try:
            import requests as req

            resp = req.post(
                "https://api.apollo.io/v1/mixed_people/search",
                headers={
                    "X-Api-Key": apollo_key,
                    "Content-Type": "application/json",
                },
                json={
                    "q_organization_name": company_name,
                    "person_titles": [target_persona],
                    "page": 1,
                    "per_page": 3,
                },
                timeout=10,
            )
            if resp.status_code == 200:
                people = resp.json().get("people", [])
                if people:
                    p = people[0]
                    return {
                        "name": p.get("name", ""),
                        "title": p.get("title", ""),
                        "email": p.get("email", ""),
                        "linkedin_url": p.get("linkedin_url", ""),
                        "confidence": "high",
                        "source": "Apollo",
                        "notes": f"Found via Apollo. {len(people)} result(s) returned.",
                    }
        except Exception:
            pass  # Fall through to web search

    # ── Web search fallback ───────────────────────────────────────────────────
    search_results = []
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(
                f'"{company_name}" "{target_persona}" LinkedIn',
                max_results=5,
            ))
            for r in results:
                search_results.append(
                    f"Title: {r.get('title','')}\n"
                    f"URL: {r.get('href','')}\n"
                    f"Snippet: {r.get('body','')[:250]}"
                )
    except Exception as exc:
        return {
            "name": None, "title": None, "linkedin_url": None,
            "email": None, "confidence": "low",
            "source": "Web search", "notes": f"Search failed: {exc}",
        }

    search_text = "\n\n".join(search_results[:5])

    client = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=400,
        messages=[{
            "role": "user",
            "content": (
                f'From these search results, identify the most likely person currently '
                f'holding the role of "{target_persona}" at {company_name}.\n\n'
                f'{search_text}\n\n'
                f'Return only valid JSON:\n'
                f'{{\n'
                f'  "name": "Full Name or null",\n'
                f'  "title": "Their exact current title or null",\n'
                f'  "linkedin_url": "Full LinkedIn URL or null",\n'
                f'  "email": null,\n'
                f'  "confidence": "high, medium, or low",\n'
                f'  "source": "Web search",\n'
                f'  "notes": "One sentence explaining why you selected this person"\n'
                f'}}'
            ),
        }],
    )

    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    try:
        return json.loads(raw.strip())
    except Exception:
        return {
            "name": None, "title": None, "linkedin_url": None,
            "email": None, "confidence": "low",
            "source": "Web search", "notes": "Could not parse result.",
        }


def research_company(company_name: str, industry: str, api_key: str) -> dict:
    """
    Research a company and generate a personalized outbound draft.

    Returns a dict with keys:
        use_case, target_team, target_persona, why_now, priority_score,
        email_subject, email_body, next_touch, next_touch_rationale,
        news_context, sources
    """
    news_context, sources = search_company(company_name)

    user_message = (
        f"Company: {company_name}\n"
        f"Industry: {industry}\n\n"
        f"Recent signals:\n{news_context}\n\n"
        f"Analyze this company and return a JSON object with EXACTLY these fields "
        f"(no extra text, just valid JSON):\n\n"
        f'{{\n'
        f'  "use_case": "The single most relevant Applied Compute use case — one sentence",\n'
        f'  "target_team": "The internal team or department to target",\n'
        f'  "target_persona": "The specific title to reach out to first",\n'
        f'  "why_now": "Why this company is worth pursuing right now — 1–2 sentences",\n'
        f'  "priority_score": 4,\n'
        f'  "email_subject": "Specific non-generic subject line under 60 characters",\n'
        f'  "email_body": "Full email body 100–150 words — from Angela at Applied Compute, '
        f'first person, opens with a specific observation, bridges to value, ends with a '
        f'request for a 15-minute call",\n'
        f'  "next_touch": "one of: deck | case_study | technical_note | follow_up",\n'
        f'  "next_touch_rationale": "Why this next touch — one sentence"\n'
        f'}}\n\n'
        f'priority_score must be an integer 1–5 where 5 = highest urgency.'
    )

    client = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )

    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        parts = raw.split("```")
        raw = parts[1] if len(parts) > 1 else raw
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    result = json.loads(raw)
    result["news_context"] = news_context
    result["sources"] = sources
    return result
