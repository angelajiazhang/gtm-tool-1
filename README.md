# Applied Compute GTM Tool

A sales intelligence tool built for enterprise outbound at Applied Compute. It monitors 110 F500 companies across high-value, judgment-intensive industries, surfaces relevant AI use cases and the right personas to contact, generates personalized outbound emails, and tracks every relationship through the full sales pipeline.

## What it does

**Research Agent** — for each target company, the agent searches for recent news and AI initiatives, maps the company to a specific Applied Compute use case (e.g. contract review, compliance monitoring, internal copilots), identifies the right persona to reach (CDO, General Counsel, VP Engineering, etc.), and drafts a personalized outbound email grounded in that research.

**Sales Tracker** — a full pipeline CRM with stages from `Identified` through `Negotiating` to `Closed Won`. Track contacts, notes, activity history, and next actions per company.

**Draft Review** — every AI-generated email lands in a review queue. Nothing goes out without human approval.

## Industries covered

Financial Services · Insurance · Healthcare & Pharma · Technology · Professional Services · Defense & Aerospace · Energy & Utilities · Telecommunications · Industrials

## Setup

**Requirements:** Python 3.9+ and an Anthropic API key (get one at console.anthropic.com — costs ~$0.03 per company researched).

```bash
# 1. Clone the repo
git clone <repo-url>
cd gtm-tool

# 2. Add your API key
cp .env.example .env
# Open .env and replace "your-key-here" with your actual key

# 3. Install dependencies
python3 -m pip install -r requirements.txt

# 4. Run the app
python3 -m streamlit run app.py
```

The app opens at `http://localhost:8501`. On first launch it seeds the database with all 110 target companies automatically.

**Mac users:** after setup, you can double-click `launch.command` to start the tool anytime.

## Project structure

```
gtm-tool/
├── app.py          # Streamlit web app (Dashboard, Pipeline, Research, Drafts)
├── agent.py        # Research agent — web search + Claude API
├── database.py     # SQLite layer (schema, queries, seed)
├── companies.py    # 110 F500 target companies with industry tags
├── requirements.txt
├── launch.command  # Mac double-click launcher
└── .env.example    # API key template
```
