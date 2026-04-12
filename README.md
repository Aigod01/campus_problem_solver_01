# 🎓 CampusSolver - AI Resolution Hub

A modern, high-performance campus problem resolver built with a **React (Vite) Frontend** and a **FastAPI Backend**.

---

## ⚡ Key Features

- **🤖 AI Intelligent Classification**: Uses Groq Llama-3 to automatically route complaints.
- **💎 Premium UX**: Modern Glassmorphism design with smooth animations.
- **📊 Real-time Dashboard**: Live analytics and issue management for executives.
- **🔒 Secure Admin Access**: Dedicated management portal for solving complaints.

---

## 📂 Project Structure

```text
campus_problem_solver/
├── client/           # React Frontend (Vite)
├── server/           # FastAPI Backend
│   ├── main.py       # API Entry point
│   ├── database.py   # SQLite Layer
│   └── ai_engine.py  # AI Integration
└── .env              # Shared API Keys
```

---

## 🚀 Getting Started

### 1. Prerequisites
- Node.js (v18+)
- Python (3.9+)

### 2. Backend Setup
```bash
cd server
pip install -r requirements.txt
uvicorn main:app --reload
```

### 3. Frontend Setup
```bash
cd client
npm install
npm run dev
```

### 4. Configuration
Ensure your `.env` file in the root directory contains your Groq API Key:
```env
GROQ_API_KEY=gsk_...
```

---

## 🛠 Admin Access
- **Access Key**: `admin2026`

---
*Built with ❤️ for the AI Hackathon.*
