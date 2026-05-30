# 🎬 CineMatch — Movie Recommendation System

A full-stack movie recommendation system using React + FastAPI with content-based ML filtering (TF-IDF + Cosine Similarity).

---

## 📁 Project Structure

```
movie-recommender/
├── backend/
│   ├── main.py           # FastAPI app + all endpoints
│   ├── models.py         # (alias for database.py)
│   ├── database.py       # SQLAlchemy models + DB setup
│   ├── schemas.py        # Pydantic request/response schemas
│   ├── recommender.py    # ML engine (TF-IDF + Cosine Similarity)
│   ├── load_data.py      # Dataset seeder (45 curated films)
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── pages/
    │   │   ├── HomePage.jsx
    │   │   └── MovieDetailPage.jsx
    │   ├── components/
    │   │   ├── Navbar.jsx
    │   │   ├── MovieCard.jsx
    │   │   ├── SearchBar.jsx
    │   │   ├── ReactionButtons.jsx
    │   │   ├── RecommendationSection.jsx
    │   │   ├── StarRating.jsx
    │   │   ├── SkeletonCard.jsx
    │   │   └── ErrorMessage.jsx
    │   ├── services/
    │   │   └── api.js
    │   ├── hooks/
    │   │   ├── useUser.js
    │   │   └── useFeedback.js
    │   ├── App.jsx
    │   ├── main.jsx
    │   └── index.css
    ├── index.html
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    └── postcss.config.js
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+

---

### Backend Setup

```bash
cd movie-recommender/backend

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Start the API server
uvicorn main:app --reload --port 8000
```

The backend auto-seeds the database on first start. You should see:
```
INFO: Successfully loaded 45 movies into the database.
INFO: Recommender initialized with 45 movies.
INFO: Application startup complete.
```

---

### Frontend Setup

```bash
cd movie-recommender/frontend

# Install dependencies
npm install

# Start the dev server
npm run dev
```

App available at: **http://localhost:5173**

---

## 🌐 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/movies` | List movies (supports `?search=`, `?genre=`, `?limit=`, `?offset=`) |
| GET | `/movies/{id}` | Single movie details |
| GET | `/movies/{id}/similar` | Similar movies (content-based) |
| POST | `/users` | Create anonymous user |
| GET | `/users/{user_id}` | Get user |
| POST | `/feedback` | Submit like/neutral/dislike |
| GET | `/feedback/{user_id}` | Get all user feedback |
| GET | `/recommendations/{user_id}` | Get personalized recommendations |
| GET | `/health` | Health check + recommender status |

API docs: **http://localhost:8000/docs**

---

## 🧠 Recommendation Engine

**Algorithm**: Content-Based Filtering with TF-IDF + Cosine Similarity

**Feature Engineering**:
- Movie title (1×)
- Genre tags (3× weighted — boosted for stronger signal)
- Plot overview (truncated to 500 chars)
- Decade of release

**Scoring Logic**:
- 👍 Liked movies → `+1.5×` similarity score
- 😐 Neutral movies → `+0.3×` similarity score
- 👎 Disliked movies → `-1.0×` similarity score
- Already-rated movies are excluded from results

**Performance**:
- Similarity matrix precomputed at startup
- Recommendations generated in <100ms
- No retraining per request

---

## 🗃️ Database Schema

```sql
users (id TEXT, created_at DATETIME)
movies (id INT, title TEXT, genre TEXT, overview TEXT, release_year INT, rating FLOAT, poster_path TEXT)
feedback (id INT, user_id TEXT, movie_id INT, reaction TEXT, timestamp DATETIME)
```

---

## 🧪 Testing

### Test the API manually:

```bash
# Health check
curl http://localhost:8000/health

# List movies
curl http://localhost:8000/movies

# Search
curl "http://localhost:8000/movies?search=dark"

# Create user
curl -X POST http://localhost:8000/users

# Submit feedback (replace USER_ID)
curl -X POST http://localhost:8000/feedback \
  -H "Content-Type: application/json" \
  -d '{"user_id": "USER_ID", "movie_id": 3, "reaction": "like"}'

# Get recommendations
curl http://localhost:8000/recommendations/USER_ID
```

### Reload dataset (if needed):

```bash
cd backend
python load_data.py
```

---

## 🏗️ Build for Production

```bash
# Frontend
cd frontend
npm run build
# Output in frontend/dist/

# Backend — run with a production ASGI server
pip install gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

---

## 📦 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Vite, Tailwind CSS |
| Routing | React Router v6 |
| Backend | FastAPI, Uvicorn |
| Database | SQLite via SQLAlchemy |
| ML | scikit-learn (TF-IDF, Cosine Similarity), pandas, numpy |
| Styling | Tailwind CSS + custom cinema theme |
| Fonts | Playfair Display, DM Sans |

---

## ⚡ Performance Notes

- Similarity matrix computed once at startup, never on request
- Movie posters served from TMDB CDN
- Frontend uses debounced search (350ms)
- Skeleton loading states for all async operations
- Optimistic feedback updates (local-first, syncs to backend)
