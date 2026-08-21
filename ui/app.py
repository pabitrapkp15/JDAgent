"""Streamlit demo UI for the JD Agent. Reuses the real tool functions directly."""

import json
import sys
from pathlib import Path

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from tools.draft_jd import draft_jd
from tools.generate_screening_questions import generate_screening_questions
from tools.post_to_careers_site import post_to_careers_site
from tools.retrieve_historical_jds import retrieve_historical_jds
from tools.retrieve_team_style import retrieve_team_style

TEAM_STYLE_PATH = PROJECT_ROOT / "ingestion" / "data" / "team_style_memory.json"
OTHER_TEAM_OPTION = "Other (type below)"


def load_team_names() -> list[str]:
    """Return the team names defined in the style memory JSON."""
    with TEAM_STYLE_PATH.open(encoding="utf-8") as style_file:
        return list(json.load(style_file).keys())


st.set_page_config(page_title="JD Agent", layout="wide")
st.title("JD Agent")
st.caption(
    "Drafts role- and team-tailored job descriptions from historical JDs and team "
    "style memory, generates screening questions, and gates posting behind human approval."
)

team_names = load_team_names()

with st.form("jd_form"):
    team_choice = st.selectbox("Team", team_names + [OTHER_TEAM_OPTION])
    custom_team = ""
    if team_choice == OTHER_TEAM_OPTION:
        custom_team = st.text_input("Custom team name")
    role = st.text_input("Role", placeholder="Senior Backend Engineer")
    submitted = st.form_submit_button("Generate Draft")

team = custom_team.strip() if team_choice == OTHER_TEAM_OPTION else team_choice

with st.sidebar:
    st.header("Active team style")
    if team:
        style = retrieve_team_style(team)
        st.markdown(f"**Team:** {team}")
        st.markdown(f"**Tone:** {style['tone']}")
        st.markdown("**Banned phrases:**")
        st.markdown("\n".join(f"- {phrase}" for phrase in style["banned_phrases"]))
        st.markdown("**Required sections:**")
        st.markdown("\n".join(f"- {section}" for section in style["required_sections"]))
        st.markdown(f"**Max word count:** {style['max_word_count']}")
    else:
        st.info("Select or enter a team to see its style constraints.")

if submitted:
    if not team:
        st.error("Please provide a team name.")
    elif not role.strip():
        st.error("Please provide a role.")
    else:
        with st.spinner("Retrieving context and generating the draft (real LLM calls)..."):
            historical_jds = retrieve_historical_jds(role, team)
            style_memory = retrieve_team_style(team)
            drafted_jd = draft_jd(role, team, historical_jds, style_memory)
            questions = generate_screening_questions(role, drafted_jd)
        st.session_state["draft_jd"] = drafted_jd
        st.session_state["questions"] = questions
        st.session_state["role"] = role
        st.session_state["team"] = team
        st.session_state.pop("post_result", None)

if "draft_jd" in st.session_state:
    st.subheader(f"Draft JD — {st.session_state['role']} ({st.session_state['team']})")
    with st.container(border=True):
        st.markdown(st.session_state["draft_jd"])

    st.subheader("Screening Questions")
    for index, question in enumerate(st.session_state["questions"], start=1):
        st.markdown(f"{index}. {question}")

    approve_col, reject_col = st.columns(2)
    with approve_col:
        approve = st.button("Approve & Post", type="primary", use_container_width=True)
    with reject_col:
        reject = st.button("Reject", use_container_width=True)

    if approve:
        result = post_to_careers_site(
            st.session_state["draft_jd"], st.session_state["questions"], approved=True
        )
        st.success("Mock confirmation: approved JD posted to the careers site.")
        st.json(result)

    if reject:
        st.warning("Rejected by human reviewer. No post made.")
        for key in ("draft_jd", "questions", "role", "team", "post_result"):
            st.session_state.pop(key, None)
        st.rerun()
