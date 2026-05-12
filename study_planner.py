"""
🎓 AI-Powered Study Planner for Class 9 Students
Built with Streamlit, Plotly, Pandas, and Gemini AI
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
import time
import os
import json
import google.generativeai as genai

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="📚 AI Study Planner",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# CUSTOM CSS  –  vibrant, student-friendly look
# ─────────────────────────────────────────────
st.markdown("""
<style>
/* ── Global ── */
body { font-family: 'Segoe UI', sans-serif; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
}
[data-testid="stSidebar"] * { color: #e0e0e0 !important; }
[data-testid="stSidebar"] .stRadio label { color: #ffffff !important; }

/* ── Cards ── */
.card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 20px; border-radius: 16px; color: white;
    text-align: center; margin: 8px 0;
    box-shadow: 0 4px 15px rgba(102,126,234,0.4);
}
.card h2 { font-size: 2.4rem; margin: 0; font-weight: 800; }
.card p  { margin: 4px 0 0; font-size: 0.9rem; opacity: 0.9; }

.card-green  { background: linear-gradient(135deg, #11998e, #38ef7d); }
.card-orange { background: linear-gradient(135deg, #f093fb, #f5576c); }
.card-blue   { background: linear-gradient(135deg, #4facfe, #00f2fe); }

/* ── Timer ── */
.timer-box {
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    border-radius: 20px; padding: 30px; text-align: center; color: white;
    box-shadow: 0 8px 32px rgba(31,38,135,0.37);
}
.timer-display {
    font-size: 5rem; font-weight: 900; letter-spacing: 6px;
    color: #00f2fe; text-shadow: 0 0 20px #00f2fe;
}
.timer-label { font-size: 1.2rem; color: #a0a0c0; margin-top: 8px; }

/* ── Schedule cards ── */
.schedule-item {
    background: white; border-left: 5px solid #667eea;
    border-radius: 10px; padding: 12px 16px; margin: 8px 0;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}
.schedule-item.weak { border-left-color: #f5576c; }
.schedule-item.break { border-left-color: #38ef7d; background: #f0fff4; }

/* ── Chat bubbles ── */
.chat-user {
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: white; padding: 12px 16px; border-radius: 18px 18px 4px 18px;
    margin: 8px 0; max-width: 75%; margin-left: auto; text-align: right;
}
.chat-ai {
    background: #f0f4ff; color: #1a1a2e;
    padding: 12px 16px; border-radius: 18px 18px 18px 4px;
    margin: 8px 0; max-width: 75%; border: 1px solid #dde4ff;
}

/* ── Flashcard ── */
.flashcard {
    background: linear-gradient(135deg, #1a1a2e, #16213e);
    color: white; padding: 40px; border-radius: 20px;
    text-align: center; min-height: 180px;
    box-shadow: 0 8px 25px rgba(0,0,0,0.3);
    display: flex; flex-direction: column; justify-content: center;
}

/* ── Section headers ── */
.section-header {
    background: linear-gradient(90deg, #667eea, #764ba2);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    font-size: 1.8rem; font-weight: 800; margin-bottom: 16px;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #667eea, #764ba2) !important;
    color: white !important; border: none !important; border-radius: 10px !important;
    font-weight: 600 !important; padding: 8px 20px !important;
}
.stButton > button:hover {
    opacity: 0.85 !important; transform: translateY(-1px);
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# DATA HELPERS  –  load / save CSV files
# ─────────────────────────────────────────────

def load_students():
    return pd.read_csv("students.csv")

def load_subjects():
    return pd.read_csv("subjects.csv")

def load_tasks():
    return pd.read_csv("tasks.csv")

def load_notes():
    return pd.read_csv("notes.csv")

def load_sessions():
    df = pd.read_csv("study_sessions.csv")
    if df.empty:
        return pd.DataFrame(columns=["student_id","date","subject","hours"])
    return df

def save_df(df, filename):
    df.to_csv(filename, index=False)

# ─────────────────────────────────────────────
# GEMINI AI SETUP
# ─────────────────────────────────────────────

def get_gemini_response(prompt: str, api_key: str) -> str:
    """Call Gemini and return the text response."""
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"⚠️ Gemini error: {e}"

# ─────────────────────────────────────────────
# SIDEBAR  –  student selector + API key
# ─────────────────────────────────────────────

with st.sidebar:
    st.markdown("## 📚 Study Planner")
    st.markdown("---")

    students_df = load_students()
    student_names = students_df["name"].tolist()
    selected_name = st.selectbox("👤 Select Student", student_names)
    student = students_df[students_df["name"] == selected_name].iloc[0]
    student_id = int(student["student_id"])

    st.markdown(f"""
    **Class:** {student['class']}
    **Daily Goal:** {student['daily_study_hours']} hrs
    """)

    st.markdown("---")
    gemini_api_key = st.text_input("🔑 Gemini API Key", type="password",
                                   help="Get yours free at aistudio.google.com")

    st.markdown("---")
    page = st.radio("📌 Navigate", [
        "🏠 Home",
        "📅 Study Planner",
        "🤖 AI Chatbot",
        "⏱️ Pomodoro Timer",
        "📊 Progress Dashboard",
        "📖 Study Material",
        "📝 Homework Tracker",
        "➕ Add Data",
    ])

# ─────────────────────────────────────────────
# ── PAGE: HOME ────────────────────────────────
# ─────────────────────────────────────────────
if page == "🏠 Home":
    st.markdown(f"<div class='section-header'>Welcome back, {selected_name}! 🎉</div>",
                unsafe_allow_html=True)

    subjects_df = load_subjects()
    tasks_df    = load_tasks()
    sessions_df = load_sessions()

    my_subjects  = subjects_df[subjects_df["student_id"] == student_id]
    my_tasks     = tasks_df[tasks_df["student_id"] == student_id]
    my_sessions  = sessions_df[sessions_df["student_id"] == student_id]
    weak_count   = len(my_subjects[my_subjects["weak"].str.lower() == "yes"])
    pending_hw   = len(my_tasks[my_tasks["status"].str.lower() == "pending"])
    total_hours  = round(my_sessions["hours"].sum(), 1) if not my_sessions.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class="card">
            <h2>{len(my_subjects)}</h2><p>📚 Subjects</p></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="card card-green">
            <h2>{total_hours}</h2><p>⏰ Hours Studied</p></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="card card-orange">
            <h2>{weak_count}</h2><p>⚠️ Weak Subjects</p></div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class="card card-blue">
            <h2>{pending_hw}</h2><p>📝 Pending Tasks</p></div>""", unsafe_allow_html=True)

    st.markdown("---")
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("📌 Today's Quick Tips")
        tips = [
            "🌅 Study hardest subjects in the morning when your brain is fresh.",
            "🔁 Review yesterday's notes for 10 minutes before starting new topics.",
            "💧 Drink water every 30 minutes — hydration boosts memory!",
            "📵 Keep phone in another room while studying.",
            "✅ Tick off completed topics — it gives a motivation boost!",
        ]
        for tip in tips:
            st.info(tip)

    with col_b:
        st.subheader("📅 Upcoming Deadlines")
        if not my_tasks.empty:
            pending = my_tasks[my_tasks["status"].str.lower() == "pending"].copy()
            pending["deadline"] = pd.to_datetime(pending["deadline"])
            pending = pending.sort_values("deadline")
            for _, row in pending.iterrows():
                days_left = (row["deadline"].date() - date.today()).days
                colour = "🔴" if days_left <= 3 else ("🟡" if days_left <= 7 else "🟢")
                st.markdown(f"{colour} **{row['task']}** — {row['deadline'].strftime('%b %d')} "
                            f"({days_left} days left)")
        else:
            st.success("🎉 No pending tasks!")

# ─────────────────────────────────────────────
# ── PAGE: STUDY PLANNER ───────────────────────
# ─────────────────────────────────────────────
elif page == "📅 Study Planner":
    st.markdown("<div class='section-header'>📅 Smart Study Planner</div>",
                unsafe_allow_html=True)

    subjects_df = load_subjects()
    my_subjects = subjects_df[subjects_df["student_id"] == student_id]

    study_date  = st.date_input("📆 Generate plan for", date.today())
    daily_hours = st.slider("⏰ Available study hours today",
                            1.0, 12.0, float(student["daily_study_hours"]), 0.5)

    if st.button("✨ Generate My Study Schedule"):
        if my_subjects.empty:
            st.warning("No subjects found. Add subjects in ➕ Add Data.")
        else:
            # ── Smart scheduling logic ──────────────────────────
            # Priority score: weak=3, hard=2, medium=1, easy=0
            def priority(row):
                score = 0
                if str(row.get("weak","")).lower() == "yes":
                    score += 3
                d = str(row.get("difficulty","")).lower()
                if d == "hard":   score += 2
                elif d == "medium": score += 1
                return score

            subs = my_subjects.copy()
            subs["priority"] = subs.apply(priority, axis=1)
            subs = subs.sort_values("priority", ascending=False)

            # Allocate time proportional to priority (minimum 0.5 hr)
            total_priority = subs["priority"].sum() or 1
            subs["alloc_hours"] = (subs["priority"] / total_priority * daily_hours * 0.8).round(1)
            subs["alloc_hours"] = subs["alloc_hours"].clip(lower=0.5)

            # Scale down if total > daily_hours
            if subs["alloc_hours"].sum() > daily_hours * 0.85:
                factor = (daily_hours * 0.85) / subs["alloc_hours"].sum()
                subs["alloc_hours"] = (subs["alloc_hours"] * factor).round(1)

            st.success(f"📋 Study plan for **{study_date.strftime('%A, %B %d')}**")

            start_time = datetime(study_date.year, study_date.month, study_date.day, 8, 0)
            schedule_rows = []

            for _, row in subs.iterrows():
                is_weak = str(row.get("weak","")).lower() == "yes"
                label   = f"{'⚠️ ' if is_weak else ''}**{row['subject']}** — {row['chapter']}"
                badge   = f"{'🔴 Weak' if is_weak else '🟡 Normal'} | {row.get('difficulty','')}"
                hrs     = row["alloc_hours"]

                end_time = start_time + timedelta(hours=hrs)
                time_str = f"{start_time.strftime('%I:%M %p')} → {end_time.strftime('%I:%M %p')}"

                card_class = "weak" if is_weak else ""
                st.markdown(f"""
                <div class="schedule-item {card_class}">
                    <strong>{time_str}</strong> &nbsp;|&nbsp; {label}
                    &nbsp;&nbsp;<span style="opacity:0.6;font-size:0.85rem">{badge} · {hrs} hrs</span>
                </div>""", unsafe_allow_html=True)

                schedule_rows.append({
                    "Time": time_str, "Subject": row["subject"],
                    "Chapter": row["chapter"], "Hours": hrs
                })

                start_time = end_time
                # 10-min break after every session
                break_end = start_time + timedelta(minutes=10)
                st.markdown(f"""<div class="schedule-item break">
                    ☕ Break: {start_time.strftime('%I:%M %p')} → {break_end.strftime('%I:%M %p')}
                    </div>""", unsafe_allow_html=True)
                start_time = break_end

            # Revision block at end
            rev_start = start_time
            rev_end   = rev_start + timedelta(minutes=30)
            st.markdown(f"""<div class="schedule-item" style="border-left-color:#f093fb">
                📖 Revision: {rev_start.strftime('%I:%M %p')} → {rev_end.strftime('%I:%M %p')}
                — Quick recap of all topics studied today
                </div>""", unsafe_allow_html=True)

            st.markdown("---")
            st.info(f"💡 Total focused study: **{subs['alloc_hours'].sum():.1f} hrs** "
                    f"+ breaks + 30 min revision")

# ─────────────────────────────────────────────
# ── PAGE: AI CHATBOT ──────────────────────────
# ─────────────────────────────────────────────
elif page == "🤖 AI Chatbot":
    st.markdown("<div class='section-header'>🤖 AI Study Assistant</div>",
                unsafe_allow_html=True)

    if not gemini_api_key:
        st.warning("🔑 Please enter your Gemini API Key in the sidebar to use the chatbot.")
        st.stop()

    # Chat history in session state
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Quick prompts
    st.markdown("**💬 Quick Questions:**")
    qcols = st.columns(3)
    quick_prompts = [
        "What should I study today?",
        "Make me a timetable",
        "How can I improve in Maths?",
        "Give me exam tips",
        "Explain Newton's laws simply",
        "How to manage study stress?",
    ]
    for i, qp in enumerate(quick_prompts):
        with qcols[i % 3]:
            if st.button(qp, key=f"qp_{i}"):
                st.session_state.chat_history.append({"role": "user", "text": qp})
                subjects_df = load_subjects()
                my_subs = subjects_df[subjects_df["student_id"] == student_id]
                context = (f"You are a friendly, encouraging study assistant for a Class "
                           f"{student['class']} student named {selected_name}. "
                           f"Their subjects and chapters: {my_subs[['subject','chapter','weak']].to_dict('records')}. "
                           f"Daily study hours available: {student['daily_study_hours']}. "
                           f"Give short, practical, beginner-friendly answers. Use emojis.")
                reply = get_gemini_response(f"{context}\n\nStudent: {qp}", gemini_api_key)
                st.session_state.chat_history.append({"role": "ai", "text": reply})

    st.markdown("---")

    # Chat display
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f'<div class="chat-user">🧑‍🎓 {msg["text"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-ai">🤖 {msg["text"]}</div>', unsafe_allow_html=True)

    # Input
    user_input = st.chat_input("Ask your study assistant anything...")
    if user_input:
        st.session_state.chat_history.append({"role": "user", "text": user_input})
        subjects_df = load_subjects()
        my_subs = subjects_df[subjects_df["student_id"] == student_id]
        context = (f"You are a friendly, encouraging study assistant for a Class "
                   f"{student['class']} student named {selected_name}. "
                   f"Subjects: {my_subs[['subject','chapter']].to_dict('records')}. "
                   f"Be concise, use emojis, and keep language simple.")
        with st.spinner("Thinking..."):
            reply = get_gemini_response(f"{context}\n\nStudent: {user_input}", gemini_api_key)
        st.session_state.chat_history.append({"role": "ai", "text": reply})
        st.rerun()

    if st.button("🗑️ Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()

# ─────────────────────────────────────────────
# ── PAGE: POMODORO TIMER ──────────────────────
# ─────────────────────────────────────────────
elif page == "⏱️ Pomodoro Timer":
    st.markdown("<div class='section-header'>⏱️ Pomodoro Timer</div>",
                unsafe_allow_html=True)

    # Initialise timer state
    if "pomo_running"   not in st.session_state: st.session_state.pomo_running   = False
    if "pomo_mode"      not in st.session_state: st.session_state.pomo_mode      = "Study"
    if "pomo_end"       not in st.session_state: st.session_state.pomo_end       = None
    if "pomo_sessions"  not in st.session_state: st.session_state.pomo_sessions  = 0
    if "pomo_paused_at" not in st.session_state: st.session_state.pomo_paused_at = None

    STUDY_MINS = 25
    BREAK_MINS = 5

    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.markdown("""
        <div class='timer-box'>
            <div style='font-size:1.3rem;color:#a0a0c0;margin-bottom:8px'>🍅 Pomodoro Technique</div>
        """, unsafe_allow_html=True)

        # Calculate remaining time
        if st.session_state.pomo_running and st.session_state.pomo_end:
            remaining = max(0, int(st.session_state.pomo_end - time.time()))
        elif st.session_state.pomo_paused_at:
            remaining = st.session_state.pomo_paused_at
        else:
            remaining = (STUDY_MINS if st.session_state.pomo_mode == "Study" else BREAK_MINS) * 60

        mins, secs = divmod(remaining, 60)
        colour = "#00f2fe" if st.session_state.pomo_mode == "Study" else "#38ef7d"

        st.markdown(f"""
            <div class='timer-display' style='color:{colour};text-shadow:0 0 20px {colour}'>
                {mins:02d}:{secs:02d}
            </div>
            <div class='timer-label'>
                {'📖 Study Session' if st.session_state.pomo_mode == 'Study' else '☕ Break Time'}
            </div>
        </div>""", unsafe_allow_html=True)

        b1, b2, b3 = st.columns(3)
        with b1:
            if not st.session_state.pomo_running:
                if st.button("▶️ Start"):
                    total_secs = remaining if st.session_state.pomo_paused_at else (
                        STUDY_MINS if st.session_state.pomo_mode == "Study" else BREAK_MINS) * 60
                    st.session_state.pomo_end       = time.time() + total_secs
                    st.session_state.pomo_running   = True
                    st.session_state.pomo_paused_at = None
                    st.rerun()
        with b2:
            if st.session_state.pomo_running:
                if st.button("⏸️ Pause"):
                    remaining_now = max(0, int(st.session_state.pomo_end - time.time()))
                    st.session_state.pomo_paused_at = remaining_now
                    st.session_state.pomo_running   = False
                    st.rerun()
        with b3:
            if st.button("🔄 Reset"):
                st.session_state.pomo_running   = False
                st.session_state.pomo_end       = None
                st.session_state.pomo_paused_at = None
                st.session_state.pomo_mode      = "Study"
                st.rerun()

        # Auto-switch when timer ends
        if st.session_state.pomo_running and remaining == 0:
            if st.session_state.pomo_mode == "Study":
                st.session_state.pomo_sessions += 1
                st.session_state.pomo_mode = "Break"
                st.success(f"🎉 Study session {st.session_state.pomo_sessions} done! Take a break!")
            else:
                st.session_state.pomo_mode = "Study"
                st.info("☕ Break over — back to studying!")
            st.session_state.pomo_running   = False
            st.session_state.pomo_end       = None
            st.session_state.pomo_paused_at = None
            st.rerun()

        # Auto-refresh every second while running
        if st.session_state.pomo_running:
            time.sleep(1)
            st.rerun()

    with col_right:
        st.markdown("### 📊 Session Stats")
        st.markdown(f"""
        - 🍅 Sessions completed: **{st.session_state.pomo_sessions}**
        - ⏱️ Focus time: **{st.session_state.pomo_sessions * 25} min**
        - ☕ Break time: **{st.session_state.pomo_sessions * 5} min**
        """)

        st.markdown("---")
        st.markdown("### 💡 Pomodoro Tips")
        tips = [
            "📵 Silence your phone",
            "💧 Keep water nearby",
            "📝 Write your goal before starting",
            "🎵 Try lo-fi music",
            "🪟 Work near natural light",
        ]
        for t in tips:
            st.caption(t)

        # Progress rings
        if st.session_state.pomo_sessions > 0:
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=st.session_state.pomo_sessions,
                title={"text": "Sessions Today"},
                gauge={
                    "axis": {"range": [0, 8]},
                    "bar": {"color": "#667eea"},
                    "steps": [
                        {"range": [0, 4], "color": "#e8e8f0"},
                        {"range": [4, 8], "color": "#d0d0f0"},
                    ],
                    "threshold": {"line": {"color": "red", "width": 2}, "value": 8}
                }
            ))
            fig.update_layout(height=200, margin=dict(t=30, b=0))
            st.plotly_chart(fig, use_container_width=True)

# ─────────────────────────────────────────────
# ── PAGE: PROGRESS DASHBOARD ─────────────────
# ─────────────────────────────────────────────
elif page == "📊 Progress Dashboard":
    st.markdown("<div class='section-header'>📊 Progress Dashboard</div>",
                unsafe_allow_html=True)

    sessions_df  = load_sessions()
    tasks_df     = load_tasks()
    subjects_df  = load_subjects()

    my_sessions  = sessions_df[sessions_df["student_id"] == student_id]
    my_tasks     = tasks_df[tasks_df["student_id"] == student_id]
    my_subjects  = subjects_df[subjects_df["student_id"] == student_id]

    total_hours  = round(my_sessions["hours"].sum(), 1) if not my_sessions.empty else 0
    done_tasks   = len(my_tasks[my_tasks["status"].str.lower() == "done"])
    total_tasks  = len(my_tasks)
    completion   = round(done_tasks / total_tasks * 100) if total_tasks > 0 else 0

    # ── Streak calculation ────────────────────
    streak = 0
    if not my_sessions.empty:
        dates = sorted(pd.to_datetime(my_sessions["date"]).dt.date.unique(), reverse=True)
        check = date.today()
        for d in dates:
            if d == check:
                streak += 1
                check -= timedelta(days=1)
            else:
                break

    # Stat cards
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="card"><h2>{total_hours}</h2><p>⏰ Total Hours</p></div>',
                    unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="card card-green"><h2>{streak}🔥</h2><p>Study Streak (days)</p></div>',
                    unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="card card-orange"><h2>{done_tasks}/{total_tasks}</h2><p>✅ Tasks Done</p></div>',
                    unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="card card-blue"><h2>{completion}%</h2><p>🎯 Completion Rate</p></div>',
                    unsafe_allow_html=True)

    st.markdown("---")

    row1_l, row1_r = st.columns(2)

    # ── Chart 1: Hours per subject ────────────
    with row1_l:
        st.subheader("📚 Hours by Subject")
        if not my_sessions.empty:
            sub_hours = my_sessions.groupby("subject")["hours"].sum().reset_index()
            fig1 = px.bar(sub_hours, x="subject", y="hours",
                          color="hours", color_continuous_scale="Viridis",
                          labels={"hours": "Hours", "subject": "Subject"})
            fig1.update_layout(margin=dict(t=10,b=10), height=280,
                               plot_bgcolor="rgba(0,0,0,0)",
                               paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig1, use_container_width=True)
        else:
            st.info("No study sessions recorded yet. Log sessions in ➕ Add Data.")

    # ── Chart 2: Task status pie ──────────────
    with row1_r:
        st.subheader("✅ Task Status")
        if not my_tasks.empty:
            status_counts = my_tasks["status"].value_counts().reset_index()
            status_counts.columns = ["Status", "Count"]
            fig2 = px.pie(status_counts, names="Status", values="Count",
                          color_discrete_sequence=["#667eea","#38ef7d","#f5576c"])
            fig2.update_layout(margin=dict(t=10,b=10), height=280,
                               paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No tasks found.")

    row2_l, row2_r = st.columns(2)

    # ── Chart 3: Study hours over time ────────
    with row2_l:
        st.subheader("📈 Study Hours Over Time")
        if not my_sessions.empty:
            daily = my_sessions.groupby("date")["hours"].sum().reset_index()
            daily["date"] = pd.to_datetime(daily["date"])
            fig3 = px.line(daily, x="date", y="hours",
                           markers=True, color_discrete_sequence=["#667eea"])
            fig3.update_layout(margin=dict(t=10,b=10), height=250,
                               plot_bgcolor="rgba(0,0,0,0)",
                               paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.info("No session data yet.")

    # ── Chart 4: Subject difficulty breakdown ─
    with row2_r:
        st.subheader("⚡ Subject Difficulty")
        if not my_subjects.empty:
            diff_counts = my_subjects["difficulty"].value_counts().reset_index()
            diff_counts.columns = ["Difficulty", "Count"]
            fig4 = px.bar(diff_counts, x="Difficulty", y="Count",
                          color="Difficulty",
                          color_discrete_map={"Easy":"#38ef7d","Medium":"#f093fb","Hard":"#f5576c"})
            fig4.update_layout(margin=dict(t=10,b=10), height=250,
                               plot_bgcolor="rgba(0,0,0,0)",
                               paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig4, use_container_width=True)
        else:
            st.info("No subject data.")

# ─────────────────────────────────────────────
# ── PAGE: STUDY MATERIAL ──────────────────────
# ─────────────────────────────────────────────
elif page == "📖 Study Material":
    st.markdown("<div class='section-header'>📖 AI Study Material Generator</div>",
                unsafe_allow_html=True)

    if not gemini_api_key:
        st.warning("🔑 Please enter your Gemini API Key in the sidebar.")
        st.stop()

    subjects_df = load_subjects()
    my_subjects = subjects_df[subjects_df["student_id"] == student_id]

    if my_subjects.empty:
        st.warning("No subjects found. Add subjects in ➕ Add Data.")
        st.stop()

    subject_list = my_subjects["subject"].unique().tolist()
    chapter_dict = {row["subject"]: row["chapter"]
                    for _, row in my_subjects.iterrows()}

    col1, col2 = st.columns(2)
    with col1:
        sel_subject = st.selectbox("📚 Select Subject", subject_list)
    with col2:
        # Get chapters for this subject
        chapters = my_subjects[my_subjects["subject"] == sel_subject]["chapter"].tolist()
        sel_chapter = st.selectbox("📖 Select Chapter", chapters)

    material_type = st.radio("🎯 What do you want to generate?",
                             ["📝 Revision Notes", "❓ MCQs (5 questions)",
                              "🗂️ Flashcards", "📊 Summary Table"],
                             horizontal=True)

    if st.button("🚀 Generate Study Material"):
        with st.spinner("✨ AI is creating your study material..."):
            if material_type == "📝 Revision Notes":
                prompt = (f"Create clear, beginner-friendly revision notes for Class 9 "
                          f"chapter '{sel_chapter}' from subject '{sel_subject}'. "
                          f"Use bullet points, simple language, and include key definitions, "
                          f"important formulas, and 3 example questions. Use emojis.")
            elif material_type == "❓ MCQs (5 questions)":
                prompt = (f"Create exactly 5 multiple-choice questions (with 4 options each, "
                          f"mark correct answer) for Class 9 '{sel_chapter}' in '{sel_subject}'. "
                          f"Format: Q1. [question] A) B) C) D) ✅ Answer: [letter]")
            elif material_type == "🗂️ Flashcards":
                prompt = (f"Create 6 flashcards for Class 9 '{sel_chapter}' in '{sel_subject}'. "
                          f"Format each as: FRONT: [concept/term] | BACK: [definition/answer]. "
                          f"Keep each answer under 2 sentences. Use emojis.")
            else:
                prompt = (f"Create a summary table for Class 9 '{sel_chapter}' in '{sel_subject}'. "
                          f"Include columns: Concept | Definition | Example | Memory Tip. "
                          f"Give 5-6 rows with the most important concepts.")

            result = get_gemini_response(prompt, gemini_api_key)

        st.success(f"✅ {material_type} for **{sel_subject} – {sel_chapter}**")

        # Special rendering for flashcards
        if material_type == "🗂️ Flashcards":
            lines = [l.strip() for l in result.split("\n") if "|" in l and "FRONT" in l.upper()]
            if lines:
                st.markdown("### 🗂️ Flashcards — click a card to flip!")
                for i, line in enumerate(lines):
                    parts = line.split("|")
                    if len(parts) >= 2:
                        front = parts[0].replace("FRONT:", "").strip()
                        back  = parts[1].replace("BACK:", "").strip()
                        with st.expander(f"Card {i+1}: {front}"):
                            st.info(back)
            else:
                st.markdown(result)
        else:
            st.markdown(result)

        # Save to notes CSV
        notes_df = load_notes()
        new_note = pd.DataFrame([{
            "student_id": student_id,
            "subject": sel_subject,
            "notes": f"[{material_type}] {sel_chapter}: {result[:100]}..."
        }])
        notes_df = pd.concat([notes_df, new_note], ignore_index=True)
        save_df(notes_df, "notes.csv")
        st.caption("💾 Saved to your notes!")

# ─────────────────────────────────────────────
# ── PAGE: HOMEWORK TRACKER ────────────────────
# ─────────────────────────────────────────────
elif page == "📝 Homework Tracker":
    st.markdown("<div class='section-header'>📝 Homework & Notes Tracker</div>",
                unsafe_allow_html=True)

    tasks_df = load_tasks()
    notes_df = load_notes()
    my_tasks = tasks_df[tasks_df["student_id"] == student_id].copy()
    my_notes = notes_df[notes_df["student_id"] == student_id]

    tab1, tab2 = st.tabs(["📋 Homework & Tasks", "📓 Class Notes"])

    with tab1:
        st.subheader("📋 Your Tasks & Homework")

        if not my_tasks.empty:
            my_tasks["deadline"] = pd.to_datetime(my_tasks["deadline"])
            my_tasks["Days Left"] = (my_tasks["deadline"].dt.date - date.today()).apply(
                lambda x: f"{'🔴 ' if x.days <= 3 else ('🟡 ' if x.days <= 7 else '🟢 ')}{x.days}d")
            my_tasks["deadline_fmt"] = my_tasks["deadline"].dt.strftime("%b %d, %Y")

            # Status filter
            status_filter = st.selectbox("Filter by status", ["All", "Pending", "Done"])
            filtered = my_tasks if status_filter == "All" else my_tasks[
                my_tasks["status"].str.lower() == status_filter.lower()]

            for idx, row in filtered.iterrows():
                c1, c2, c3, c4 = st.columns([3, 2, 2, 1])
                with c1: st.markdown(f"**{row['task']}**")
                with c2: st.caption(f"📅 {row['deadline_fmt']}")
                with c3: st.caption(row["Days Left"])
                with c4:
                    if row["status"].lower() == "pending":
                        if st.button("✅", key=f"done_{idx}"):
                            tasks_df.loc[tasks_df.index[
                                (tasks_df["student_id"] == student_id) &
                                (tasks_df["task"] == row["task"])
                            ][0], "status"] = "Done"
                            save_df(tasks_df, "tasks.csv")
                            st.rerun()
        else:
            st.info("No tasks found. Add some in ➕ Add Data!")

        st.markdown("---")
        st.subheader("➕ Quick Add Task")
        nt1, nt2, nt3 = st.columns(3)
        with nt1: new_task = st.text_input("Task name")
        with nt2: new_deadline = st.date_input("Deadline", min_value=date.today())
        with nt3: st.markdown("<br>", unsafe_allow_html=True)

        if st.button("Add Task") and new_task:
            new_row = pd.DataFrame([{
                "student_id": student_id, "task": new_task,
                "deadline": new_deadline.strftime("%Y-%m-%d"), "status": "Pending"
            }])
            tasks_df = pd.concat([tasks_df, new_row], ignore_index=True)
            save_df(tasks_df, "tasks.csv")
            st.success(f"✅ Task '{new_task}' added!")
            st.rerun()

    with tab2:
        st.subheader("📓 Your Class Notes")
        if not my_notes.empty:
            for _, row in my_notes.iterrows():
                with st.expander(f"📚 {row['subject']} — {row['notes'][:50]}..."):
                    st.write(row["notes"])
        else:
            st.info("No notes saved yet. Generate study material to auto-save notes!")

# ─────────────────────────────────────────────
# ── PAGE: ADD DATA ────────────────────────────
# ─────────────────────────────────────────────
elif page == "➕ Add Data":
    st.markdown("<div class='section-header'>➕ Add Your Data</div>",
                unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📚 Add Subject", "⏰ Log Study Session", "👤 Add Student"])

    with tab1:
        st.subheader("📚 Add a New Subject / Chapter")
        subjects_df = load_subjects()

        c1, c2 = st.columns(2)
        with c1:
            new_subj  = st.text_input("Subject name (e.g. Mathematics)")
            new_chap  = st.text_input("Chapter name (e.g. Polynomials)")
        with c2:
            new_diff  = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])
            new_weak  = st.selectbox("Is this a weak subject?", ["No", "Yes"])

        if st.button("Add Subject") and new_subj and new_chap:
            new_row = pd.DataFrame([{
                "student_id": student_id, "subject": new_subj,
                "chapter": new_chap, "difficulty": new_diff, "weak": new_weak
            }])
            subjects_df = pd.concat([subjects_df, new_row], ignore_index=True)
            save_df(subjects_df, "subjects.csv")
            st.success(f"✅ Added **{new_subj} – {new_chap}**!")
            st.rerun()

        st.markdown("---")
        st.subheader("Your Current Subjects")
        my_subj = subjects_df[subjects_df["student_id"] == student_id]
        if not my_subj.empty:
            st.dataframe(my_subj.drop("student_id", axis=1), use_container_width=True)

    with tab2:
        st.subheader("⏰ Log a Study Session")
        sessions_df = load_sessions()
        subjects_df = load_subjects()
        my_subj = subjects_df[subjects_df["student_id"] == student_id]

        if my_subj.empty:
            st.warning("Add subjects first.")
        else:
            c1, c2, c3 = st.columns(3)
            with c1:
                log_date    = st.date_input("Date", date.today())
            with c2:
                log_subject = st.selectbox("Subject", my_subj["subject"].unique().tolist())
            with c3:
                log_hours   = st.number_input("Hours studied", 0.5, 10.0, 1.0, 0.5)

            if st.button("Log Session") and log_subject:
                new_row = pd.DataFrame([{
                    "student_id": student_id,
                    "date": log_date.strftime("%Y-%m-%d"),
                    "subject": log_subject,
                    "hours": log_hours
                }])
                sessions_df = pd.concat([sessions_df, new_row], ignore_index=True)
                save_df(sessions_df, "study_sessions.csv")
                st.success(f"✅ Logged {log_hours} hrs of {log_subject}!")
                st.rerun()

        st.markdown("---")
        st.subheader("Recent Sessions")
        my_sess = sessions_df[sessions_df["student_id"] == student_id]
        if not my_sess.empty:
            st.dataframe(my_sess.drop("student_id", axis=1).tail(10), use_container_width=True)

    with tab3:
        st.subheader("👤 Add New Student")
        students_df = load_students()

        c1, c2, c3 = st.columns(3)
        with c1: new_name  = st.text_input("Student name")
        with c2: new_class = st.number_input("Class", 6, 12, 9)
        with c3: new_hrs   = st.number_input("Daily study hours", 1.0, 12.0, 3.0, 0.5)

        if st.button("Add Student") and new_name:
            new_id  = students_df["student_id"].max() + 1
            new_row = pd.DataFrame([{
                "student_id": new_id, "name": new_name,
                "class": new_class, "daily_study_hours": new_hrs
            }])
            students_df = pd.concat([students_df, new_row], ignore_index=True)
            save_df(students_df, "students.csv")
            st.success(f"✅ Student **{new_name}** added! Switch to them in the sidebar.")
            st.rerun()

        st.markdown("---")
        st.subheader("All Students")
        st.dataframe(students_df, use_container_width=True)
