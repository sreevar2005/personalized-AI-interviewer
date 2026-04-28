import os

import requests
import streamlit as st

from api_client import (
    evaluate_answer,
    generate_questions,
    get_dashboard,
    get_me,
    login,
    register,
    transcribe_audio,
    upload_resume,
)

DEFAULT_BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

CATEGORY_ICON = {
    "technical": "🔧",
    "behavioral": "💬",
    "experience": "🎓",
}


st.set_page_config(page_title="HireSense AI", page_icon="🎯", layout="wide")

st.title("🎯 HireSense AI")
st.caption("Upload your resume, answer questions (typed or spoken), and see your performance dashboard.")


# ---------- Sidebar ----------
with st.sidebar:
    st.header("Settings")
    base_url = st.text_input("Backend URL", value=DEFAULT_BACKEND_URL)
    num_questions = st.slider("Number of questions", 3, 15, 7)

    st.divider()
    st.header("Account")

    if st.session_state.get("token"):
        user = st.session_state.get("user", {})
        st.success(f"Logged in as **{user.get('username', '?')}**")
        if st.button("Logout"):
            st.session_state.token = None
            st.session_state.user = None
            st.rerun()
    else:
        st.caption("Optional — logging in will let you save interviews (next step).")
        tab_login, tab_register = st.tabs(["Login", "Register"])

        with tab_login:
            with st.form("login_form", clear_on_submit=False):
                lu = st.text_input("Username", key="login_user")
                lp = st.text_input("Password", type="password", key="login_pass")
                if st.form_submit_button("Login"):
                    if not lu or not lp:
                        st.warning("Fill in both fields.")
                    else:
                        try:
                            tok = login(base_url, lu, lp)
                            me = get_me(base_url, tok["access_token"])
                            st.session_state.token = tok["access_token"]
                            st.session_state.user = me
                            st.rerun()
                        except requests.HTTPError as exc:
                            st.error(f"Login failed: {exc.response.text}")
                        except requests.RequestException as exc:
                            st.error(f"Could not reach backend: {exc}")

        with tab_register:
            with st.form("register_form", clear_on_submit=True):
                ru = st.text_input("Username", key="reg_user")
                rp = st.text_input("Password (min 6 chars)", type="password", key="reg_pass")
                if st.form_submit_button("Register"):
                    if not ru or not rp:
                        st.warning("Fill in both fields.")
                    else:
                        try:
                            register(base_url, ru, rp)
                            st.success("Account created! Switch to the Login tab.")
                        except requests.HTTPError as exc:
                            st.error(f"Register failed: {exc.response.text}")
                        except requests.RequestException as exc:
                            st.error(f"Could not reach backend: {exc}")


# ---------- Session state ----------
for key in ("resume_text", "filename", "questions", "dashboard"):
    if key not in st.session_state:
        st.session_state[key] = None
if "evaluations" not in st.session_state:
    st.session_state.evaluations = {}


def _reset_interview_state() -> None:
    st.session_state.questions = None
    st.session_state.evaluations = {}
    st.session_state.dashboard = None
    for k in list(st.session_state.keys()):
        if k.startswith(("answer_", "audio_")):
            del st.session_state[k]


def _score_box(score: float, similarity: float) -> None:
    label = f"Score: **{score:.1f}/10**  ·  Similarity: **{similarity:.2f}**"
    if score >= 7.5:
        st.success(label)
    elif score >= 5:
        st.warning(label)
    else:
        st.error(label)


# ---------- Step 1: Upload ----------
st.header("1. Upload your resume")

uploaded_file = st.file_uploader("Choose a PDF", type=["pdf"])

if uploaded_file and st.button("Extract text", type="primary"):
    with st.spinner("Parsing PDF..."):
        try:
            result = upload_resume(base_url, uploaded_file)
            st.session_state.resume_text = result["extracted_text"]
            st.session_state.filename = result["filename"]
            _reset_interview_state()
            st.success(
                f"Extracted {result['text_length']} characters "
                f"from **{result['filename']}**."
            )
        except requests.HTTPError as exc:
            st.error(f"Upload failed ({exc.response.status_code}): {exc.response.text}")
        except requests.RequestException as exc:
            st.error(f"Could not reach backend: {exc}")


if st.session_state.resume_text:
    with st.expander("📄 Resume preview"):
        preview = st.session_state.resume_text[:1500]
        if len(st.session_state.resume_text) > 1500:
            preview += "\n\n... (truncated)"
        st.text(preview)


# ---------- Step 2: Generate questions ----------
if st.session_state.resume_text:
    st.header("2. Generate interview questions")

    if st.button("Generate questions", type="primary"):
        with st.spinner("The AI is thinking..."):
            try:
                result = generate_questions(
                    base_url,
                    st.session_state.resume_text,
                    num_questions,
                )
                _reset_interview_state()
                st.session_state.questions = result["questions"]
            except requests.HTTPError as exc:
                st.error(
                    f"Generation failed ({exc.response.status_code}): "
                    f"{exc.response.text}"
                )
            except requests.RequestException as exc:
                st.error(f"Could not reach backend: {exc}")


# ---------- Step 3: Answer + Evaluate ----------
if st.session_state.questions:
    st.header("3. Answer the questions")
    st.caption("Type, or record with the mic and hit **Transcribe**. Then click **Evaluate**.")

    for q in st.session_state.questions:
        qid = q["id"]
        icon = CATEGORY_ICON.get(q["category"], "❓")
        answer_key = f"answer_{qid}"
        audio_key = f"audio_{qid}"

        if answer_key not in st.session_state:
            st.session_state[answer_key] = ""

        with st.container(border=True):
            st.markdown(f"**Q{qid}.  {icon} {q['category'].title()}**")
            st.markdown(f"#### {q['question']}")
            with st.expander("Why this question?"):
                st.caption(q["rationale"])

            st.text_area(
                "Your answer",
                key=answer_key,
                height=140,
                placeholder="Type your answer, or record below and transcribe...",
            )

            audio = st.audio_input("🎤 Or record your answer", key=audio_key)
            col_t, col_e = st.columns([1, 1])
            with col_t:
                if st.button("Transcribe", key=f"transcribe_{qid}", disabled=audio is None):
                    with st.spinner("Transcribing audio..."):
                        try:
                            result = transcribe_audio(base_url, audio)
                            st.session_state[answer_key] = result["text"]
                            st.rerun()
                        except requests.HTTPError as exc:
                            st.error(
                                f"Transcription failed ({exc.response.status_code}): "
                                f"{exc.response.text}"
                            )
                        except requests.RequestException as exc:
                            st.error(f"Could not reach backend: {exc}")
            with col_e:
                if st.button("Evaluate", key=f"eval_{qid}", type="primary"):
                    current_answer = st.session_state.get(answer_key, "").strip()
                    if not current_answer:
                        st.warning("Please write or record an answer first.")
                    else:
                        with st.spinner("Evaluating your answer..."):
                            try:
                                result = evaluate_answer(
                                    base_url,
                                    q["question"],
                                    current_answer,
                                    st.session_state.resume_text,
                                )
                                st.session_state.evaluations[qid] = result
                                st.session_state.dashboard = None  # invalidate cached dashboard
                            except requests.HTTPError as exc:
                                st.error(
                                    f"Evaluation failed ({exc.response.status_code}): "
                                    f"{exc.response.text}"
                                )
                            except requests.RequestException as exc:
                                st.error(f"Could not reach backend: {exc}")

            if qid in st.session_state.evaluations:
                ev = st.session_state.evaluations[qid]
                _score_box(ev["score"], ev["similarity"])
                if ev.get("summary"):
                    st.markdown(f"*{ev['summary']}*")

                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown("**✅ Strengths**")
                    for s in ev["strengths"]:
                        st.markdown(f"- {s}")
                with col_b:
                    st.markdown("**🔄 Improvements**")
                    for i in ev["improvements"]:
                        st.markdown(f"- {i}")

                with st.expander("See the reference ideal answer"):
                    st.caption(ev["ideal_answer_preview"])


# ---------- Step 4: Dashboard ----------
if st.session_state.evaluations:
    st.header("4. Performance dashboard")

    if st.button("📊 Generate dashboard", type="primary"):
        with st.spinner("Crunching the numbers..."):
            try:
                answers_payload = []
                for qid, ev in st.session_state.evaluations.items():
                    q = next(
                        (x for x in st.session_state.questions if x["id"] == qid),
                        None,
                    )
                    if q is None:
                        continue
                    answers_payload.append(
                        {
                            "question_id": qid,
                            "category": q["category"],
                            "question": q["question"],
                            "answer": st.session_state.get(f"answer_{qid}", ""),
                            "score": ev["score"],
                            "similarity": ev["similarity"],
                        }
                    )
                st.session_state.dashboard = get_dashboard(base_url, answers_payload)
            except requests.HTTPError as exc:
                st.error(
                    f"Dashboard failed ({exc.response.status_code}): "
                    f"{exc.response.text}"
                )
            except requests.RequestException as exc:
                st.error(f"Could not reach backend: {exc}")

    dash = st.session_state.dashboard
    if dash:
        # -- Top-level metrics --
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Overall score", f"{dash['average_score']:.1f}/10")
        m2.metric("Questions answered", dash["total_answers"])
        m3.metric("Total filler words", dash["total_filler_words"])
        m4.metric("Total words spoken", dash["total_words"])

        m5, m6, m7 = st.columns(3)
        m5.metric("Highest score", f"{dash['highest_score']:.1f}/10")
        m6.metric("Lowest score", f"{dash['lowest_score']:.1f}/10")
        m7.metric("Avg similarity", f"{dash['average_similarity']:.2f}")

        st.divider()

        # -- Category breakdown --
        st.subheader("By category")
        if dash["category_breakdown"]:
            cat_cols = st.columns(len(dash["category_breakdown"]))
            for col, cat in zip(cat_cols, dash["category_breakdown"]):
                icon = CATEGORY_ICON.get(cat["category"], "❓")
                col.metric(
                    f"{icon} {cat['category'].title()}",
                    f"{cat['average_score']:.1f}/10",
                    help=f"{cat['count']} question(s)",
                )
        else:
            st.caption("No category data yet.")

        st.divider()

        # -- Per-question table --
        st.subheader("Per-question breakdown")
        q_by_id = {q["id"]: q for q in st.session_state.questions}
        table_rows = []
        for pa in dash["per_answer"]:
            ev = st.session_state.evaluations.get(pa["question_id"], {})
            q = q_by_id.get(pa["question_id"], {})
            table_rows.append(
                {
                    "Q": pa["question_id"],
                    "Category": q.get("category", "—"),
                    "Score": f"{ev.get('score', 0):.1f}",
                    "Similarity": f"{ev.get('similarity', 0):.2f}",
                    "Words": pa["word_count"],
                    "Fillers": pa["filler_count"],
                }
            )
        st.dataframe(table_rows, use_container_width=True, hide_index=True)

        # -- Filler word detail --
        with st.expander("🔎 Filler word breakdown"):
            any_fillers = False
            for pa in dash["per_answer"]:
                if pa["filler_breakdown"]:
                    any_fillers = True
                    fillers_str = ", ".join(
                        f"*{w}*×{c}" for w, c in sorted(
                            pa["filler_breakdown"].items(),
                            key=lambda x: -x[1],
                        )
                    )
                    st.markdown(f"**Q{pa['question_id']}** — {fillers_str}")
            if not any_fillers:
                st.caption("✨ No filler words detected. Crisp delivery!")
