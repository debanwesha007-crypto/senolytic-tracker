# Senolytic & NAD+ Protocol Tracker

A tracking and reflection tool for people who experiment with longevity protocols. Log what you take, how you feel and your lab values in one place, then see how they line up over time.

Built in 24 hours for a biotechnology hackathon.

> **Not medical advice.** This app never suggests doses or protocol changes. Evidence for senolytic and NAD+ protocols in humans is still early, and these decisions belong with a qualified healthcare professional. All data in the demo is **synthetic**.

**Live demo:** [add link]

## The problem

Anyone self-tracking a protocol usually keeps doses in one app, lab results in a PDF and how they feel nowhere at all. That makes it hard to see whether anything is changing. This project puts all three in one timeline.

## Features

- **Dose logging** for multiple protocols (for example a cyclical senolytic and a daily NAD+ precursor).
- **Daily check-ins** for energy, sleep and mood (1 to 10), with an optional side-effects note. One check-in per day; saving the same day again updates it.
- **Lab values** such as hs-CRP and fasting glucose, with dates and units.
- **Phase-aware charts.** Every day is tagged from the doses you actually logged:
  - `on`: a senolytic dose was logged that day
  - `post`: within 14 days after the most recent "on" day
  - `baseline`: everything else

  The check-in chart shades "on" and "post" periods, and lab-value dots are coloured by the phase on the test date.
- **Safety by design:** a visible disclaimer, no dose recommendations, and demo data clearly labelled as synthetic.

## Tech stack

| Layer | Tools |
| --- | --- |
| Backend | FastAPI, SQLAlchemy 2, Pydantic, SQLite |
| Frontend | React (Vite), Recharts |

## Project structure

```
senolytic-tracker/
├── backend/
│   ├── main.py          # FastAPI app and endpoints
│   ├── models.py        # SQLAlchemy tables
│   ├── schemas.py       # Pydantic request/response models
│   ├── phases.py        # on / post / baseline logic
│   ├── database.py      # SQLite setup
│   ├── seed.py          # synthetic demo data
│   └── requirements.txt
└── frontend/
    └── src/
        ├── App.jsx
        ├── api.js
        └── components/  # charts and forms
```

## Run it locally

You need Python 3.10+ and Node 18+.

**1. Backend**

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
python seed.py                 # loads 10 weeks of synthetic demo data
uvicorn main:app --reload
```

The API runs at http://127.0.0.1:8000 and interactive docs are at http://127.0.0.1:8000/docs.

**2. Frontend** (in a second terminal)

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

## API overview

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET, POST | `/protocols` | List or create protocols |
| GET, POST | `/doses` | List or log doses |
| GET, POST | `/biomarkers` | List or add lab values |
| GET, POST | `/check-ins` | List or save daily check-ins |
| GET | `/phases` | Day-by-day phase tags |

## Deployment notes

- The frontend reads the backend address from the `VITE_API_URL` environment variable. Set it to the bare backend URL with **no trailing slash** (for example `https://your-backend.onrender.com`), then redeploy.
- SQLite on a free hosting tier resets when the service restarts, so demo data may need to be re-seeded.

## Limitations

- Demo data is synthetic and designed only to show how the charts work. It says nothing about real-world effects.
- With few data points, any visual pattern can be chance. This is a tool for reflection, not for drawing conclusions.
- No user accounts: this is a single-user prototype.
- CORS is open for hackathon convenience and should be restricted before any real use.

## Roadmap (planned)

- Compare on-cycle and baseline periods with simple statistics and honest "not enough data" notes.
- Plain-language summaries of your own trends, without recommending changes.
- Flags for unusual shifts in lab values or symptoms.

## Team

- **Anwesha Deb**: development (backend, frontend, deployment)
- **Souriya Mandal**: research and ideation
