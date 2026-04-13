"""
Applied Compute GTM Tool — main Streamlit application.

Pages:
  Dashboard  — pipeline overview and key metrics
  Pipeline   — full company table with filters and detail view
  Research   — run the AI agent on selected companies
  Drafts     — review and approve outbound emails
"""

import os
from datetime import datetime

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from agent import find_contact, research_company
from database import (
    add_activity,
    get_all_companies,
    get_company_activity,
    get_company_detail,
    get_company_drafts,
    get_company_signals,
    get_contacts,
    get_drafts,
    init_db,
    migrate_db,
    save_contact,
    save_draft,
    save_research,
    save_signals,
    seed_companies,
    update_draft_status,
    update_notes,
    update_pipeline,
)

load_dotenv()

# ── Page config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Applied Compute GTM",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; }
    .section-label {
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #888;
        margin-bottom: 0.25rem;
    }
    .source-card {
        border: 1px solid #e0e0e0;
        border-radius: 6px;
        padding: 0.6rem 0.9rem;
        margin-bottom: 0.5rem;
        font-size: 0.88rem;
    }
</style>
""", unsafe_allow_html=True)

# ── Constants ─────────────────────────────────────────────────────────────────

STATUS_LABELS = {
    "identified":        "Identified",
    "research_done":     "Research Done",
    "draft_ready":       "Draft Ready",
    "outreach_sent":     "Outreach Sent",
    "replied":           "Replied",
    "meeting_scheduled": "Meeting Scheduled",
    "meeting_completed": "Meeting Done",
    "proposal_sent":     "Proposal Sent",
    "negotiating":       "Negotiating",
    "closed_won":        "Closed Won",
    "closed_lost":       "Closed Lost",
    "nurture":           "Nurture",
}

STATUS_ORDER = list(STATUS_LABELS.keys())

NEXT_TOUCH_LABELS = {
    "deck":           "Send Deck",
    "case_study":     "Send Case Study",
    "technical_note": "Send Technical Note",
    "follow_up":      "Send Follow-up",
}

# ── Initialise DB once per session ────────────────────────────────────────────

if "db_ready" not in st.session_state:
    init_db()
    migrate_db()
    seed_companies()
    st.session_state.db_ready = True

# ── Helpers ───────────────────────────────────────────────────────────────────

def get_api_key() -> str:
    key = os.getenv("ANTHROPIC_API_KEY", "")
    if not key or key.strip() == "paste-your-key-here":
        st.error("API key not found. Open the .env file and paste your key.")
        st.stop()
    return key.strip()


def get_apollo_key() -> str:
    return os.getenv("APOLLO_API_KEY", "").strip()


def show_draft(draft: dict, key_prefix: str, show_actions: bool = True):
    """Render a single email draft with subject, body (readable), and action buttons."""
    st.markdown(f"**To:** {draft.get('persona', '—')} at **{draft.get('company_name', '')}**")
    st.markdown(f"**Subject:** {draft['email_subject']}")
    st.markdown("**Email body:**")
    st.text_area(
        label="email_body",
        value=draft["email_body"],
        height=220,
        disabled=True,
        label_visibility="collapsed",
        key=f"{key_prefix}_body_{draft['id']}",
    )
    nt = NEXT_TOUCH_LABELS.get(draft.get("next_touch"), draft.get("next_touch", "—"))
    st.markdown(f"**Recommended next touch:** {nt}")
    if draft.get("next_touch_rationale"):
        st.caption(draft["next_touch_rationale"])

    if show_actions and draft.get("status") == "pending_review":
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Mark as Sent", key=f"{key_prefix}_sent_{draft['id']}", type="primary"):
                update_draft_status(draft["id"], "sent")
                update_pipeline(
                    draft["company_id"],
                    status="outreach_sent",
                    last_touch_date=datetime.now().strftime("%Y-%m-%d"),
                )
                add_activity(draft["company_id"], "Outreach Sent", draft["email_subject"])
                st.success("Marked as sent.")
                st.rerun()
        with col2:
            if st.button("Archive", key=f"{key_prefix}_arch_{draft['id']}"):
                update_draft_status(draft["id"], "archived")
                st.rerun()

# ── Sidebar navigation ────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## Applied Compute GTM")
    st.markdown("---")
    page = st.radio(
        "Go to",
        ["Dashboard", "Pipeline", "Research", "Drafts"],
        label_visibility="collapsed",
    )
    st.markdown("---")
    df_sidebar = get_all_companies()
    if not df_sidebar.empty:
        drafts_pending = int((df_sidebar["status"] == "draft_ready").sum())
        active = int(df_sidebar["status"].isin([
            "outreach_sent", "replied", "meeting_scheduled",
            "meeting_completed", "proposal_sent", "negotiating",
        ]).sum())
        st.metric("Companies tracked", len(df_sidebar))
        st.metric("Drafts to review", drafts_pending)
        st.metric("Active opportunities", active)

# ══════════════════════════════════════════════════════════════════════════════
# DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════

if page == "Dashboard":
    st.title("GTM Dashboard")
    st.caption("Applied Compute — Enterprise Sales Tracker")
    st.markdown("---")

    df = get_all_companies()

    if df.empty:
        st.info("No companies loaded yet.")
    else:
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Companies", len(df))
        col2.metric("Drafts to Review", int((df["status"] == "draft_ready").sum()))
        col3.metric(
            "Active Opportunities",
            int(df["status"].isin(["replied", "meeting_scheduled", "meeting_completed", "negotiating"]).sum()),
        )
        col4.metric("Closed Won", int((df["status"] == "closed_won").sum()))

        st.markdown("---")
        left, right = st.columns([3, 2])

        with left:
            st.subheader("Pipeline at a Glance")
            counts = (
                df.groupby("status")
                .size()
                .reindex(STATUS_ORDER, fill_value=0)
                .reset_index()
            )
            counts.columns = ["status", "count"]
            counts["label"] = counts["status"].map(STATUS_LABELS)
            counts = counts[counts["count"] > 0]
            for _, row in counts.iterrows():
                a, b = st.columns([5, 1])
                a.markdown(row["label"])
                b.markdown(f"**{row['count']}**")

        with right:
            st.subheader("By Industry")
            ind = (
                df.groupby("industry")
                .size()
                .sort_values(ascending=False)
                .reset_index()
            )
            ind.columns = ["Industry", "Companies"]
            st.dataframe(ind, hide_index=True, use_container_width=True)

        st.markdown("---")
        st.subheader("Needs Your Attention")
        attention = df[df["status"].isin(["draft_ready", "identified"])].sort_values(
            "priority", ascending=False
        ).head(8)

        if attention.empty:
            st.info("Nothing needs immediate attention.")
        else:
            h1, h2, h3, h4 = st.columns([3, 2, 2, 1])
            h1.markdown("**Company**"); h2.markdown("**Industry**")
            h3.markdown("**Status**"); h4.markdown("**Priority**")
            st.markdown("---")
            for _, row in attention.iterrows():
                c1, c2, c3, c4 = st.columns([3, 2, 2, 1])
                c1.markdown(row["name"])
                c2.markdown(row["industry"])
                c3.markdown(STATUS_LABELS.get(row["status"], row["status"]))
                c4.markdown(str(row["priority"]))

# ══════════════════════════════════════════════════════════════════════════════
# PIPELINE
# ══════════════════════════════════════════════════════════════════════════════

elif page == "Pipeline":
    st.title("Sales Pipeline")
    st.markdown("---")

    df = get_all_companies()

    # ── Filters ──────────────────────────────────────────────────────────────
    f1, f2, f3 = st.columns(3)
    with f1:
        status_filter = st.multiselect(
            "Filter by status",
            options=STATUS_ORDER,
            format_func=lambda x: STATUS_LABELS[x],
            default=[],
        )
    with f2:
        industries = sorted(df["industry"].dropna().unique().tolist())
        industry_filter = st.multiselect("Filter by industry", industries, default=[])
    with f3:
        min_priority = st.selectbox("Min priority", [1, 2, 3, 4, 5], index=0)

    filtered = df.copy()
    if status_filter:
        filtered = filtered[filtered["status"].isin(status_filter)]
    if industry_filter:
        filtered = filtered[filtered["industry"].isin(industry_filter)]
    filtered = filtered[filtered["priority"] >= min_priority]

    display = filtered[["name", "industry", "status", "priority", "use_case", "target_persona", "next_action"]].copy()
    display["status"] = display["status"].map(STATUS_LABELS).fillna(display["status"])
    display.columns = ["Company", "Industry", "Status", "Priority", "Use Case", "Target Persona", "Next Action"]

    st.markdown(f"**{len(filtered)}** companies")
    st.dataframe(display, use_container_width=True, hide_index=True)

    # ── Company detail ────────────────────────────────────────────────────────
    st.markdown("---")
    st.subheader("Company Detail")

    selected_name = st.selectbox(
        "Select a company",
        options=["— select —"] + filtered["name"].tolist(),
    )

    if selected_name and selected_name != "— select —":
        row = filtered[filtered["name"] == selected_name].iloc[0]
        company_id = int(row["id"])
        detail = get_company_detail(company_id)

        tabs = st.tabs(["Overview", "Research Sources", "Drafts", "Contacts", "Activity"])
        tab_overview, tab_sources, tab_drafts, tab_contacts, tab_activity = tabs

        # ── Overview ──────────────────────────────────────────────────────────
        with tab_overview:
            left_col, right_col = st.columns(2)

            with left_col:
                st.markdown('<p class="section-label">Company Info</p>', unsafe_allow_html=True)
                st.markdown(f"**Industry:** {detail.get('industry', '—')}")
                st.markdown(f"**HQ:** {detail.get('hq', '—')}")
                st.markdown(f"**Website:** {detail.get('website', '—')}")

                st.markdown("---")
                st.markdown('<p class="section-label">Research Output</p>', unsafe_allow_html=True)
                st.markdown(f"**Use Case:** {detail.get('use_case') or '*Not yet researched*'}")
                st.markdown(f"**Target Team:** {detail.get('target_team') or '—'}")
                st.markdown(f"**Target Persona:** {detail.get('target_persona') or '—'}")
                if detail.get("why_now"):
                    st.info(detail["why_now"])

            with right_col:
                st.markdown('<p class="section-label">Pipeline Status</p>', unsafe_allow_html=True)

                current_status = detail.get("status", "identified")
                if current_status not in STATUS_ORDER:
                    current_status = "identified"

                new_status = st.selectbox(
                    "Status",
                    options=STATUS_ORDER,
                    format_func=lambda x: STATUS_LABELS[x],
                    index=STATUS_ORDER.index(current_status),
                    key=f"status_{company_id}",
                )
                new_priority = st.slider(
                    "Priority (1 = low, 5 = urgent)",
                    1, 5,
                    int(detail.get("priority") or 3),
                    key=f"priority_{company_id}",
                )
                new_next_action = st.text_input(
                    "Next Action",
                    value=detail.get("next_action") or "",
                    key=f"next_{company_id}",
                )

                if st.button("Save Changes", key=f"save_{company_id}"):
                    update_pipeline(
                        company_id,
                        status=new_status,
                        priority=new_priority,
                        next_action=new_next_action,
                    )
                    add_activity(company_id, "Status Updated", f"Status → {STATUS_LABELS[new_status]}")
                    st.success("Saved.")
                    st.rerun()

                st.markdown("---")
                st.markdown('<p class="section-label">Notes</p>', unsafe_allow_html=True)
                new_notes = st.text_area(
                    "Notes",
                    value=detail.get("notes") or "",
                    height=120,
                    label_visibility="collapsed",
                    key=f"notes_{company_id}",
                )
                if st.button("Save Notes", key=f"save_notes_{company_id}"):
                    update_notes(company_id, new_notes)
                    st.success("Notes saved.")

        # ── Research Sources ──────────────────────────────────────────────────
        with tab_sources:
            signals = get_company_signals(company_id)
            if not signals:
                st.info("No research sources yet. Run research on this company to see what the agent read.")
            else:
                st.markdown(f"**{len(signals)} sources** read during last research run")
                st.markdown("---")
                for sig in signals:
                    title = sig.get("title", "Untitled")
                    url = sig.get("source", "")
                    snippet = sig.get("content", "")
                    date = sig.get("date", "")[:10] if sig.get("date") else ""

                    st.markdown(f"**{title}**")
                    if url:
                        st.markdown(f"[{url}]({url})")
                    if snippet:
                        st.caption(snippet)
                    if date:
                        st.caption(f"Saved: {date}")
                    st.markdown("---")

        # ── Drafts ────────────────────────────────────────────────────────────
        with tab_drafts:
            company_drafts = get_company_drafts(company_id)
            if not company_drafts:
                st.info("No drafts yet. Go to Research to generate one.")
            else:
                for draft in company_drafts:
                    draft["company_name"] = selected_name
                    label = f"{draft['email_subject']}  ({draft['status'].replace('_', ' ').title()})"
                    with st.expander(label, expanded=(draft["status"] == "pending_review")):
                        show_draft(draft, key_prefix=f"pipeline_{company_id}")

        # ── Contacts ──────────────────────────────────────────────────────────
        with tab_contacts:
            contacts = get_contacts(company_id)
            if contacts:
                for contact in contacts:
                    st.markdown(f"**{contact['name']}** — {contact['title']}")
                    if contact.get("email"):
                        st.markdown(f"Email: {contact['email']}")
                    if contact.get("linkedin"):
                        st.markdown(f"LinkedIn: [{contact['linkedin']}]({contact['linkedin']})")
                    if contact.get("notes"):
                        st.caption(contact["notes"])
                    st.markdown("---")
            else:
                st.info("No contacts saved yet.")

            st.markdown("---")

            # AI contact finder
            target_persona = detail.get("target_persona", "")
            st.markdown("**Find Contact with AI**")
            if not target_persona:
                st.warning("Run research on this company first to identify the target persona.")
            else:
                st.caption(f"Will search for: {target_persona} at {selected_name}")
                apollo_note = " (Apollo key detected)" if get_apollo_key() else " (using web search — add APOLLO_API_KEY to .env for better results)"
                st.caption(f"Source{apollo_note}")

                if st.button("Find Contact", key=f"find_contact_{company_id}"):
                    api_key = get_api_key()
                    with st.spinner(f"Searching for {target_persona} at {selected_name}..."):
                        result = find_contact(
                            company_name=selected_name,
                            target_persona=target_persona,
                            api_key=api_key,
                            apollo_key=get_apollo_key(),
                        )
                    st.session_state[f"found_contact_{company_id}"] = result

            if f"found_contact_{company_id}" in st.session_state:
                found = st.session_state[f"found_contact_{company_id}"]
                st.markdown("**Result:**")
                name = found.get("name") or "Not found"
                title = found.get("title") or "—"
                linkedin = found.get("linkedin_url") or ""
                email = found.get("email") or ""
                confidence = found.get("confidence", "")
                notes = found.get("notes", "")
                source = found.get("source", "")

                st.markdown(f"**Name:** {name}")
                st.markdown(f"**Title:** {title}")
                if linkedin:
                    st.markdown(f"**LinkedIn:** [{linkedin}]({linkedin})")
                if email:
                    st.markdown(f"**Email:** {email}")
                st.caption(f"Confidence: {confidence} · Source: {source}")
                if notes:
                    st.caption(notes)

                if name and name != "Not found":
                    if st.button("Save this Contact", key=f"save_found_{company_id}"):
                        save_contact(company_id, {
                            "name": name,
                            "title": title,
                            "email": email,
                            "linkedin": linkedin,
                            "notes": f"Found via AI ({source}). Confidence: {confidence}. {notes}",
                        })
                        add_activity(company_id, "Contact Added", f"{name} ({title}) via AI search")
                        del st.session_state[f"found_contact_{company_id}"]
                        st.success("Contact saved.")
                        st.rerun()

            st.markdown("---")
            with st.expander("Add a contact manually"):
                c_name     = st.text_input("Name",         key=f"cn_{company_id}")
                c_title    = st.text_input("Title",        key=f"ct_{company_id}")
                c_email    = st.text_input("Email",        key=f"ce_{company_id}")
                c_linkedin = st.text_input("LinkedIn URL", key=f"cl_{company_id}")
                c_notes    = st.text_area("Notes",         key=f"co_{company_id}", height=60)
                if st.button("Add Contact", key=f"add_c_{company_id}"):
                    if c_name.strip():
                        save_contact(company_id, {
                            "name": c_name, "title": c_title,
                            "email": c_email, "linkedin": c_linkedin, "notes": c_notes,
                        })
                        add_activity(company_id, "Contact Added", f"{c_name} ({c_title})")
                        st.success("Contact saved.")
                        st.rerun()
                    else:
                        st.warning("Name is required.")

        # ── Activity ──────────────────────────────────────────────────────────
        with tab_activity:
            activity = get_company_activity(company_id)
            if activity:
                for item in activity:
                    st.markdown(f"**{item['date'][:16]}** — {item['action']}")
                    if item.get("details"):
                        st.caption(item["details"])
            else:
                st.info("No activity yet.")

# ══════════════════════════════════════════════════════════════════════════════
# RESEARCH
# ══════════════════════════════════════════════════════════════════════════════

elif page == "Research":
    st.title("Research Agent")
    st.caption("Select companies and run the AI to surface use cases, personas, sources, and draft outbound emails.")
    st.markdown("---")

    api_key = get_api_key()
    df = get_all_companies()

    not_researched = df[
        df["use_case"].isna() | (df["use_case"].str.strip() == "")
    ]["name"].tolist()

    left, right = st.columns([3, 1])

    with left:
        mode = st.radio(
            "Which companies?",
            ["Companies not yet researched", "Choose specific companies"],
        )

        if mode == "Companies not yet researched":
            selected = st.multiselect(
                f"{len(not_researched)} companies haven't been researched yet — select which to run:",
                options=not_researched,
                default=not_researched[:3] if not_researched else [],
            )
        else:
            selected = st.multiselect(
                "Select companies (will re-research if already done):",
                options=df["name"].tolist(),
            )

    with right:
        st.markdown("**What the agent does:**")
        st.markdown("- Searches recent news and AI signals")
        st.markdown("- Saves sources with links for your review")
        st.markdown("- Maps company to a use case")
        st.markdown("- Identifies the right persona")
        st.markdown("- Writes a personalized email")
        st.markdown("- Saves draft for your review")
        if selected:
            est = len(selected) * 0.03
            st.markdown(f"**Estimated cost:** ~${est:.2f}")

    if selected:
        st.markdown("---")
        if st.button(
            f"Run Research — {len(selected)} {'company' if len(selected) == 1 else 'companies'}",
            type="primary",
        ):
            progress = st.progress(0)
            status_txt = st.empty()
            results_area = st.container()

            for i, name in enumerate(selected):
                status_txt.text(f"Researching {name}... ({i + 1}/{len(selected)})")
                company_row = df[df["name"] == name].iloc[0]
                company_id = int(company_row["id"])
                industry = company_row["industry"]

                try:
                    result = research_company(name, industry, api_key)
                    save_signals(company_id, result.get("sources", []))
                    save_research(company_id, result)
                    save_draft(company_id, {
                        "email_subject":        result.get("email_subject", ""),
                        "email_body":           result.get("email_body", ""),
                        "persona":              result.get("target_persona", ""),
                        "next_touch":           result.get("next_touch", ""),
                        "next_touch_rationale": result.get("next_touch_rationale", ""),
                    })
                    add_activity(company_id, "Research Completed", result.get("use_case", "")[:120])

                    with results_area:
                        with st.expander(
                            f"{name} — {result.get('use_case', '')[:70]}",
                            expanded=False,
                        ):
                            st.markdown(f"**Target:** {result.get('target_persona', '')}  ({result.get('target_team', '')})")
                            st.markdown(f"**Why now:** {result.get('why_now', '')}")
                            st.markdown(f"**Priority:** {result.get('priority_score', 3)} / 5")
                            st.markdown(f"**Next touch:** {NEXT_TOUCH_LABELS.get(result.get('next_touch'), result.get('next_touch', ''))}")

                            sources = result.get("sources", [])
                            if sources:
                                st.markdown(f"**Sources read ({len(sources)}):**")
                                for src in sources:
                                    url = src.get("url", "")
                                    title = src.get("title", "")
                                    if url:
                                        st.markdown(f"- [{title}]({url})")
                                    else:
                                        st.markdown(f"- {title}")

                            st.markdown("**Draft email:**")
                            st.text_area(
                                label="draft",
                                value=f"Subject: {result.get('email_subject','')}\n\n{result.get('email_body','')}",
                                height=220,
                                disabled=True,
                                label_visibility="collapsed",
                                key=f"research_draft_{company_id}_{i}",
                            )

                except Exception as exc:
                    with results_area:
                        st.error(f"{name}: research failed — {exc}")
                    add_activity(company_id, "Research Failed", str(exc)[:200])

                progress.progress((i + 1) / len(selected))

            status_txt.text("Done. Go to Drafts to review and approve emails, or Pipeline → Research Sources to verify what was read.")

# ══════════════════════════════════════════════════════════════════════════════
# DRAFTS
# ══════════════════════════════════════════════════════════════════════════════

elif page == "Drafts":
    st.title("Draft Review")
    st.caption("Review AI-generated outbound emails before you send them. Nothing goes out without your approval.")
    st.markdown("---")

    drafts = get_drafts(status="pending_review")

    if not drafts:
        st.info("No drafts pending review. Go to Research to generate some.")
    else:
        st.markdown(f"**{len(drafts)}** draft{'s' if len(drafts) != 1 else ''} waiting for your review")
        st.markdown("---")

        for draft in drafts:
            header = f"{draft['company_name']}  —  {draft['email_subject']}"
            with st.expander(header, expanded=True):
                show_draft(draft, key_prefix="drafts_page")
