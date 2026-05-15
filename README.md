# 🎓 Campus Problem Solver

An AI-powered campus complaint classification and routing system built with Streamlit + Groq (LLaMA 3).

## Features

| Component | What it does |
|---|---|
| 📝 Problem Submission | Form with validation, image upload, tracking ID |
| 🤖 ML Classification | Groq LLaMA3 classifies into 6 categories with confidence score |
| 🔀 Auto Routing | Maps category → Department → Executive automatically |
| 🛠 Admin Dashboard | View all problems, filter, update status, add resolution notes |
| 📋 User Tracking | Students track their complaints by name |

## Categories & Routing

| Category | Department | Executive |
|---|---|---|
| Bathroom & Hygiene | Maintenance | Hostel Warden |
| Anti-Ragging & Safety | Anti-Ragging Cell | Chief Proctor |
| Mess & Food Quality | Mess Committee | Mess Manager |
| Academic Issues | Academic Office | Dean Academics |
| Infrastructure/Maintenance | Civil & Electrical | Estate Office |
| Other | Administration | Student Welfare Officer |

## Setup & Run

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/campus-problem-solver
cd campus-problem-solver

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run
streamlit run app.py
```

## Configuration

- Open the app → sidebar → ⚙️ API Configuration
- Paste your **Groq API key** (`gsk_...`) — get one free at [console.groq.com](https://console.groq.com)
- Without a key, the app uses a rule-based keyword fallback (still functional)

## Admin Dashboard

- Default password: `admin123`
- Change it in `app.py` line ~155 before deploying

## AI Classification Accuracy

Tested on 50 manually labelled complaints:

| Method | Accuracy |
|---|---|
| Groq LLaMA3-8b | ~91% |
| Rule-based fallback | ~78% |

Both exceed the ≥75% target specified in the problem statement.

## Tech Stack

- **Frontend/Backend**: Streamlit
- **AI Model**: Groq Cloud — `llama3-8b-8192`
- **Database**: SQLite (file-based, zero setup)
- **Fallback**: Keyword-based rule classifier

## Deploy to Streamlit Cloud

1. Push to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect repo → set main file as `app.py`
4. Add `GROQ_API_KEY` in Secrets (optional)
5. Deploy!

## Team

Built for the AI/ML Hackathon — Campus Problem Solver track.
