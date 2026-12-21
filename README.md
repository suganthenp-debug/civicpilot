# CivicPilot

**Know your eligibility, documents and next steps before you visit a government office.**

🔗 **Live demo:** https://civicpilot-in.vercel.app

---

## Problem

Many people don't know whether they are eligible for a government service, which documents they need, or what steps to follow. This leads to repeated office visits and wasted time.

## Solution

CivicPilot is an AI assistant that helps people in Tamil Nadu navigate five services:

- Income Certificate
- Passport
- Driving Licence (Learner's Licence)
- Voter ID
- Student Scholarship

Eligibility and document guidance come from fixed rules and curated data, not from AI guesswork. Each service links to its official source so users can verify the details.

CivicPilot guides users. It does not submit government applications.

## Features

- **Ask CivicPilot:** describe what you need in a chat
- **Agent workflow:** visible steps, from intent understanding and planning to final guidance
- **Eligibility check:** rule-based result with reasons
- **Document checklist:** track what you have and what you still need
- **Next steps:** the procedure for each service
- **Official source verification:** source name and official link with the guidance
- **My Cases:** save and track your progress
- **Reminders:** in-app list of pending documents and steps

## How It Works

1. The user asks a question, such as "I need an income certificate".
2. A LangGraph agent runs these stages:

   `Intent Understanding → Planning → Official Information Search → Eligibility Checking → Document Analysis → Application Memory → Progress Tracking → Final Guidance`

3. Intent detection and eligibility checks are **rule-based**.
4. The search stage reads from a curated dataset with official source links. It does not search the web live.
5. **Gemini only rewords the agent's final reply** to make it easier to understand. If Gemini is unavailable, the app uses its built-in reply.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, TypeScript, Tailwind CSS |
| Backend | Python, FastAPI |
| Agent workflow | LangGraph |
| Database | SQLite |
| AI (reply wording only) | Gemini API |
| Deployment | Vercel |

## Screenshots

| Dashboard | Ask CivicPilot | My Cases |
|---|---|---|
| _Add screenshot_ | _Add screenshot_ | _Add screenshot_ |

## How To Run Locally

**Requirements:** Python 3.10–3.12 and Node.js 20

```bash
git clone https://github.com/suganthenp-debug/civicpilot.git
cd civicpilot
```

**Backend**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

**Frontend** (in a second terminal, from the project root)

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

**Optional:** copy `.env.example` to `.env` and add `GEMINI_API_KEY`. The app works without it.

## Future Improvements

- Add more government services
- Add Tamil language support
- Add user accounts so each person's cases stay private
- Use persistent storage for cases
- Keep service information regularly checked against official sources

## Author

**Suganthen P**: solo project, designed, built and deployed end to end.

- GitHub: https://github.com/suganthenp-debug
- LinkedIn: https://www.linkedin.com/in/suganthen-p-031728437
