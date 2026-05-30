import logging
import uuid
from contextlib import asynccontextmanager
from typing import List, Optional

import pandas as pd
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import get_db, create_tables, Movie, User, Feedback
from recommender import recommender
from schemas import (
    MovieResponse,
    MoviesListResponse,
    FeedbackCreate,
    FeedbackResponse,
    RecommendationResponse,
    UserResponse,
)
from load_data import load_movies

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def init_recommender(db: Session):
    """Load all movies from DB into the recommender engine."""
    movies = db.query(Movie).all()
    if not movies:
        logger.warning("No movies found in DB for recommender.")
        return

    data = [
        {
            "id": m.id,
            "title": m.title,
            "genre": m.genre,
            "overview": m.overview or "",
            "release_year": m.release_year,
            "rating": m.rating,
            "poster_path": m.poster_path,
        }
        for m in movies
    ]
    df = pd.DataFrame(data)
    recommender.fit(df)
    logger.info(f"Recommender initialized with {len(movies)} movies.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Movie Recommender API...")
    create_tables()
    load_movies()

    from database import SessionLocal
    db = SessionLocal()
    try:
        init_recommender(db)
    finally:
        db.close()

    logger.info("API startup complete.")
    yield
    logger.info("Shutting down API.")


app = FastAPI(
    title="Movie Recommender API",
    description="A content-based movie recommendation system.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────
# Movies
# ─────────────────────────────────────────────

@app.get("/movies", response_model=MoviesListResponse)
def get_movies(
    search: Optional[str] = Query(None, max_length=200),
    genre: Optional[str] = Query(None, max_length=100),
    limit: int = Query(30, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """Return a paginated list of movies, with optional search and genre filter."""
    query = db.query(Movie)

    if search:
        query = query.filter(Movie.title.ilike(f"%{search}%"))
    if genre:
        query = query.filter(Movie.genre.ilike(f"%{genre}%"))

    total = query.count()
    movies = query.order_by(Movie.rating.desc()).offset(offset).limit(limit).all()

    return MoviesListResponse(
        movies=[MovieResponse.model_validate(m) for m in movies],
        total=total,
    )


@app.get("/movies/{movie_id}", response_model=MovieResponse)
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    """Return a single movie by ID."""
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found.")
    return MovieResponse.model_validate(movie)


@app.get("/movies/{movie_id}/similar", response_model=List[MovieResponse])
def get_similar_movies(movie_id: int, n: int = Query(6, ge=1, le=20), db: Session = Depends(get_db)):
    """Return movies similar to a given movie."""
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found.")

    similar = recommender.get_similar_movies(movie_id, n=n)

    results = []
    for s in similar:
        m = db.query(Movie).filter(Movie.id == s["id"]).first()
        if m:
            results.append(MovieResponse.model_validate(m))
    return results


# ─────────────────────────────────────────────
# Users
# ─────────────────────────────────────────────

@app.post("/users", response_model=UserResponse, status_code=201)
def create_user(db: Session = Depends(get_db)):
    """Create a new anonymous user and return their ID."""
    user = User(id=str(uuid.uuid4()))
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info(f"Created user: {user.id}")
    return UserResponse.model_validate(user)


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    return UserResponse.model_validate(user)


# ─────────────────────────────────────────────
# Feedback
# ─────────────────────────────────────────────

@app.post("/feedback", response_model=FeedbackResponse, status_code=201)
def post_feedback(payload: FeedbackCreate, db: Session = Depends(get_db)):
    """Record user feedback (like/neutral/dislike) for a movie."""
    # Auto-create user if not existing
    user = db.query(User).filter(User.id == payload.user_id).first()
    if not user:
        user = User(id=payload.user_id)
        db.add(user)

    movie = db.query(Movie).filter(Movie.id == payload.movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found.")

    existing = (
        db.query(Feedback)
        .filter(Feedback.user_id == payload.user_id, Feedback.movie_id == payload.movie_id)
        .first()
    )
    if existing:
        existing.reaction = payload.reaction
        db.commit()
        db.refresh(existing)
        logger.info(f"Updated feedback: user={payload.user_id} movie={payload.movie_id} reaction={payload.reaction}")
        return FeedbackResponse.model_validate(existing)

    feedback = Feedback(
        user_id=payload.user_id,
        movie_id=payload.movie_id,
        reaction=payload.reaction,
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    logger.info(f"New feedback: user={payload.user_id} movie={payload.movie_id} reaction={payload.reaction}")
    return FeedbackResponse.model_validate(feedback)


@app.get("/feedback/{user_id}", response_model=List[FeedbackResponse])
def get_user_feedback(user_id: str, db: Session = Depends(get_db)):
    """Return all feedback submitted by a specific user."""
    feedbacks = db.query(Feedback).filter(Feedback.user_id == user_id).all()
    return [FeedbackResponse.model_validate(f) for f in feedbacks]


# ─────────────────────────────────────────────
# Recommendations
# ─────────────────────────────────────────────

@app.get("/recommendations/{user_id}", response_model=RecommendationResponse)
def get_recommendations(user_id: str, n: int = Query(10, ge=1, le=20), db: Session = Depends(get_db)):
    """Generate content-based recommendations based on user feedback."""
    feedbacks = db.query(Feedback).filter(Feedback.user_id == user_id).all()

    if not feedbacks:
        movies = db.query(Movie).order_by(Movie.rating.desc()).limit(n).all()
        return RecommendationResponse(
            movies=[MovieResponse.model_validate(m) for m in movies],
            based_on=[],
        )

    liked_ids = [f.movie_id for f in feedbacks if f.reaction == "like"]
    neutral_ids = [f.movie_id for f in feedbacks if f.reaction == "neutral"]
    disliked_ids = [f.movie_id for f in feedbacks if f.reaction == "dislike"]

    rec_data, based_on = recommender.get_recommendations(
        liked_ids=liked_ids,
        neutral_ids=neutral_ids,
        disliked_ids=disliked_ids,
        n=n,
    )

    results = []
    for r in rec_data:
        m = db.query(Movie).filter(Movie.id == r["id"]).first()
        if m:
            results.append(MovieResponse.model_validate(m))

    return RecommendationResponse(movies=results, based_on=based_on)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "recommender_ready": recommender._is_fitted,
        "movies_indexed": len(recommender.movies_df) if recommender.movies_df is not None else 0,
    }
