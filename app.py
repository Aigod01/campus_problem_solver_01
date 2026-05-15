import streamlit as st
import sqlite3
import uuid
import os
from datetime import datetime
from groq import Groq
import json

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Campus Problem Solver",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Constants ─────────────────────────────────────────────────────────────────
CATEGORIES = {
    "Bathroom & Hygiene":        {"dept": "Maintenance",        "exec": "Hostel Warden"},
    "Anti-Ragging & Safety":     {"dept": "Anti-Ragging Cell",  "exec": "Chief Proctor"},
    "Mess & Food Quality":       {"dept": "Mess Committee",     "exec": "Mess Manager"},
    "Academic Issues":           {"dept": "Academic Office",    "exec": "Dean Academics"},
    "Infrastructure/Maintenance":{"dept": "Civil & Electrical", "exec": "Estate Office"},
    "Other":                     {"dept": "Administration",     "exec": "Student Welfare Officer"},
}

DB_PATH = "campus_problems.db"

# ── Database ──────────────────────────────────────────────────────────────────
def init_db():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS problems (
            id          TEXT PRIMARY KEY,
            student     TEXT,
            description TEXT,
            category    TEXT,
            confidence  REAL,
            reason      TEXT,
            department  TEXT,
            executive   TEXT,
            status      TEXT DEFAULT 'Submitted',
            resolution  TEXT DEFAULT '',
            created_at  TEXT
        )
    """)
    con.commit()
    con.close()

def insert_problem(row: dict):
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("""
        INSERT INTO problems
          (id, student, description, category, confidence, reason,
           department, executive, status, resolution, created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)
    """, (row["id"], row["student"], row["description"], row["category"],
          row["confidence"], row["reason"], row["department"],
          row["executive"], "Submitted", "", row["created_at"]))
    con.commit()
    con.close()

def get_all_problems():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    rows = con.execute("SELECT * FROM problems ORDER BY created_at DESC").fetchall()
    con.close()
    return [dict(r) for r in rows]

def get_student_problems(student_name: str):
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    rows = con.execute(
        "SELECT * FROM problems WHERE student=? ORDER BY created_at DESC",
        (student_name,)
    ).fetchall()
    con.close()
    return [dict(r) for r in rows]

def update_problem(pid: str, status: str, resolution: str):
    con = sqlite3.connect(DB_PATH)
    con.execute(
        "UPDATE problems SET status=?, resolution=? WHERE id=?",
        (status, resolution, pid)
    )
    con.commit()
    con.close()

init_db()

# ── AI Classification ─────────────────────────────────────────────────────────
def fallback_classify(text: str) -> dict:
    t = text.lower()
    if any(w in t for w in ["bathroom","toilet","water","hygiene","clean","wash","tap","flush"]):
        return {"category":"Bathroom & Hygiene","confidence":0.82,"reason":"Keyword match"}
    if any(w in t for w in ["rag","bully","harass","threat","safety","eve","teas","abuse"]):
        return {"category":"Anti-Ragging & Safety","confidence":0.87,"reason":"Keyword match"}
    if any(w in t for w in ["mess","food","canteen","meal","cook","dining","taste","quality","dal","roti"]):
        return {"category":"Mess & Food Quality","confidence":0.83,"reason":"Keyword match"}
    if any(w in t for w in ["exam","result","mark","faculty","lecture","class","academic","syllabus","grade","attendance"]):
        return {"category":"Academic Issues","confidence":0.80,"reason":"Keyword match"}
    if any(w in t for w in ["fan","light","electric","road","building","bench","infra","broken","repair","fix","wifi","internet","lift"]):
        return {"category":"Infrastructure/Maintenance","confidence":0.79,"reason":"Keyword match"}
    return {"category":"Other","confidence":0.55,"reason":"Low confidence — no keyword match"}

def classify_problem(text: str, api_key: str) -> dict:
    if not api_key:
        return fallback_classify(text)
    try:
        client = Groq(api_key=api_key)
        cats = ", ".join(CATEGORIES.keys())
        prompt = f"""Classify this campus complaint into exactly one of these categories: {cats}.

Complaint: "{text}"

Respond ONLY with valid JSON (no markdown, no extra text):
{{"category": "<one of the categories above>", "confidence": <float 0.0-1.0>, "reason": "<one short sentence>"}}"""

        response = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=150,
        )
        raw = response.choices[0].message.content.strip()
        result = json.loads(raw)
        if result.get("category") not in CATEGORIES:
            result["category"] = "Other"
        return result
    except Exception as e:
        st.warning(f"AI classification failed ({e}). Using rule-based fallback.")
        return fallback_classify(text)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("🎓 Campus Problem Solver")
    st.caption("AI-powered complaint classification & routing")
    st.divider()

    page = st.radio(
        "Navigate",
        ["📝 Submit Problem", "📋 My Problems", "🛠 Admin Dashboard"],
        label_visibility="collapsed",
    )
    st.divider()

    with st.expander("⚙️ API Configuration"):
        api_key = st.text_input(
            "Groq API Key",
            type="password",
            placeholder="gsk_...",
            help="Paste your Groq API key here. It stays in your browser session only.",
        )
        if api_key:
            st.success("Groq key set — using llama3-8b-8192")
        else:
            st.info("No key — using rule-based fallback")

    st.caption("Built for AI/ML Hackathon")

# ── Helper ────────────────────────────────────────────────────────────────────
def status_badge(status):
    colors = {
        "Submitted":   ("🔵", "#1a73e8"),
        "In Progress": ("🟡", "#f9ab00"),
        "Resolved":    ("🟢", "#0f9d58"),
    }
    icon, _ = colors.get(status, ("⚪", "#888"))
    return f"{icon} {status}"

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — SUBMIT PROBLEM
# ══════════════════════════════════════════════════════════════════════════════
if page == "📝 Submit Problem":
    st.header("Submit a Campus Problem")

    with st.form("submit_form", clear_on_submit=False):
        student_name = st.text_input("Your Name *", placeholder="e.g. Rahul Sharma")
        description  = st.text_area(
            "Problem Description *",
            placeholder="Describe your issue clearly.\ne.g. The bathroom on 3rd floor of Hostel B has no running water since yesterday morning.",
            height=130,
        )
        image = st.file_uploader("Upload Image (optional)", type=["jpg","jpeg","png","webp"])
        submitted = st.form_submit_button("🚀 Submit Problem", use_container_width=True)

    if submitted:
        # Validation
        if not student_name.strip():
            st.error("Please enter your name.")
        elif not description.strip():
            st.error("Please describe your problem.")
        else:
            with st.spinner("Classifying your problem with AI..."):
                result = classify_problem(description.strip(), api_key)

            routing = CATEGORIES.get(result["category"], CATEGORIES["Other"])
            prob_id = "CPS-" + str(uuid.uuid4())[:8].upper()

            row = {
                "id":          prob_id,
                "student":     student_name.strip(),
                "description": description.strip(),
                "category":    result["category"],
                "confidence":  round(result["confidence"], 3),
                "reason":      result.get("reason", ""),
                "department":  routing["dept"],
                "executive":   routing["exec"],
                "created_at":  datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            insert_problem(row)

            st.success("✅ Problem submitted successfully!")
            col1, col2, col3 = st.columns(3)
            col1.metric("Tracking ID", prob_id)
            col2.metric("Category", result["category"])
            col3.metric("Confidence", f"{round(result['confidence']*100)}%")

            st.info(
                f"**Routed to:** {routing['dept']} → {routing['exec']}  \n"
                f"**Reason:** {result.get('reason','')}  \n"
                f"**Status:** 🔵 Submitted"
            )
            if image:
                st.image(image, caption="Attached photo", use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — MY PROBLEMS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📋 My Problems":
    st.header("My Submitted Problems")
    name_filter = st.text_input("Enter your name to view your problems", placeholder="e.g. Rahul Sharma")

    if name_filter.strip():
        problems = get_student_problems(name_filter.strip())
        if not problems:
            st.warning("No problems found for this name.")
        else:
            st.caption(f"Found {len(problems)} problem(s)")
            for p in problems:
                with st.expander(f"{p['id']} — {p['category']}  |  {status_badge(p['status'])}", expanded=True):
                    st.write(f"**Description:** {p['description']}")
                    col1, col2, col3 = st.columns(3)
                    col1.write(f"**Department:** {p['department']}")
                    col2.write(f"**Executive:** {p['executive']}")
                    col3.write(f"**Submitted:** {p['created_at']}")
                    if p["resolution"]:
                        st.success(f"**Admin Response:** {p['resolution']}")
    else:
        st.info("Enter your name above to see your submitted problems and their statuses.")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — ADMIN DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🛠 Admin Dashboard":
    st.header("Admin / Executive Dashboard")

    # Auth gate (simple)
    admin_pass = st.text_input("Admin Password", type="password", placeholder="Enter password to access")
    if admin_pass != "admin123":
        st.warning("Enter password to access the admin panel. (Default: `admin123`)")
        st.stop()

    all_problems = get_all_problems()

    # Stats
    total      = len(all_problems)
    submitted  = sum(1 for p in all_problems if p["status"] == "Submitted")
    in_prog    = sum(1 for p in all_problems if p["status"] == "In Progress")
    resolved   = sum(1 for p in all_problems if p["status"] == "Resolved")

    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Total", total)
    c2.metric("Submitted", submitted)
    c3.metric("In Progress", in_prog)
    c4.metric("Resolved", resolved)

    st.divider()

    # Filters
    col1, col2 = st.columns(2)
    with col1:
        filter_status = st.selectbox("Filter by Status", ["All","Submitted","In Progress","Resolved"])
    with col2:
        filter_cat = st.selectbox("Filter by Category", ["All"] + list(CATEGORIES.keys()))

    filtered = all_problems
    if filter_status != "All":
        filtered = [p for p in filtered if p["status"] == filter_status]
    if filter_cat != "All":
        filtered = [p for p in filtered if p["category"] == filter_cat]

    st.caption(f"Showing {len(filtered)} problem(s)")

    if not filtered:
        st.info("No problems match the current filters.")
    else:
        for p in filtered:
            with st.expander(
                f"{p['id']}  |  {p['category']}  |  {status_badge(p['status'])}  |  {p['student']}",
                expanded=False,
            ):
                st.write(f"**Description:** {p['description']}")
                col1, col2, col3 = st.columns(3)
                col1.write(f"**Department:** {p['department']}")
                col2.write(f"**Executive:** {p['executive']}")
                col3.write(f"**Confidence:** {round(p['confidence']*100)}%")
                st.write(f"**Submitted:** {p['created_at']}  |  **Reason:** {p['reason']}")

                st.divider()
                new_status = st.selectbox(
                    "Update Status",
                    ["Submitted","In Progress","Resolved"],
                    index=["Submitted","In Progress","Resolved"].index(p["status"]),
                    key=f"status_{p['id']}",
                )
                resolution_text = st.text_area(
                    "Resolution / Response Note",
                    value=p["resolution"],
                    key=f"res_{p['id']}",
                    placeholder="Add a response or resolution note for the student...",
                )
                if st.button("💾 Save Changes", key=f"save_{p['id']}"):
                    update_problem(p["id"], new_status, resolution_text)
                    st.success("Updated successfully! Refresh to see changes.")
