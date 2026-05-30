import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Tuple
import logging
import re

logger = logging.getLogger(__name__)


class MovieRecommender:
    def __init__(self):
        self.movies_df: pd.DataFrame = None
        self.tfidf_matrix = None
        self.similarity_matrix = None
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words="english",
            ngram_range=(1, 2),
            min_df=1
        )
        self._is_fitted = False

    def _build_feature_string(self, row: pd.Series) -> str:
        parts = []

        title = str(row.get("title", "")).lower()
        parts.append(title)

        genre = str(row.get("genre", ""))
        genres = re.split(r"[|,/]", genre)
        for g in genres:
            g = g.strip().lower().replace(" ", "_")
            if g:
                parts.extend([g] * 3)

        overview = str(row.get("overview", ""))
        if overview and overview != "nan":
            parts.append(overview[:500])

        year = row.get("release_year")
        if year and not pd.isna(year):
            decade = (int(year) // 10) * 10
            parts.append(f"decade_{decade}")

        return " ".join(parts)

    def fit(self, movies_df: pd.DataFrame):
        if movies_df.empty:
            logger.warning("Empty dataframe passed to recommender.")
            return

        self.movies_df = movies_df.copy().reset_index(drop=True)
        self.movies_df["feature_string"] = self.movies_df.apply(
            self._build_feature_string, axis=1
        )

        self.tfidf_matrix = self.vectorizer.fit_transform(
            self.movies_df["feature_string"]
        )
        self.similarity_matrix = cosine_similarity(self.tfidf_matrix, self.tfidf_matrix)
        self._is_fitted = True
        logger.info(
            f"Recommender fitted with {len(self.movies_df)} movies. "
            f"Matrix shape: {self.similarity_matrix.shape}"
        )

    def _get_movie_index(self, movie_id: int) -> int:
        matches = self.movies_df.index[self.movies_df["id"] == movie_id].tolist()
        if not matches:
            return -1
        return matches[0]

    def get_recommendations(
        self,
        liked_ids: List[int],
        neutral_ids: List[int],
        disliked_ids: List[int],
        n: int = 10
    ) -> Tuple[List[Dict], List[str]]:
        if not self._is_fitted:
            return [], []

        all_feedback_ids = set(liked_ids + neutral_ids + disliked_ids)
        scores = np.zeros(len(self.movies_df))

        based_on_titles = []

        for movie_id in liked_ids:
            idx = self._get_movie_index(movie_id)
            if idx >= 0:
                scores += self.similarity_matrix[idx] * 1.5
                title = self.movies_df.iloc[idx]["title"]
                based_on_titles.append(title)

        for movie_id in neutral_ids:
            idx = self._get_movie_index(movie_id)
            if idx >= 0:
                scores += self.similarity_matrix[idx] * 0.3

        for movie_id in disliked_ids:
            idx = self._get_movie_index(movie_id)
            if idx >= 0:
                scores -= self.similarity_matrix[idx] * 1.0

        for movie_id in all_feedback_ids:
            idx = self._get_movie_index(movie_id)
            if idx >= 0:
                scores[idx] = -999

        top_indices = np.argsort(scores)[::-1][:n]

        recommendations = []
        for idx in top_indices:
            if scores[idx] <= 0 and not liked_ids:
                continue
            row = self.movies_df.iloc[idx]
            recommendations.append({
                "id": int(row["id"]),
                "title": str(row["title"]),
                "genre": str(row["genre"]),
                "overview": str(row.get("overview", "")),
                "release_year": int(row["release_year"]) if not pd.isna(row.get("release_year", np.nan)) else None,
                "rating": float(row["rating"]) if not pd.isna(row.get("rating", np.nan)) else None,
                "poster_path": str(row.get("poster_path", "")) if row.get("poster_path") else None,
            })

        return recommendations, based_on_titles[:5]

    def get_similar_movies(self, movie_id: int, n: int = 6) -> List[Dict]:
        if not self._is_fitted:
            return []

        idx = self._get_movie_index(movie_id)
        if idx < 0:
            return []

        sim_scores = list(enumerate(self.similarity_matrix[idx]))
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
        sim_scores = [s for s in sim_scores if s[0] != idx][:n]

        results = []
        for i, score in sim_scores:
            row = self.movies_df.iloc[i]
            results.append({
                "id": int(row["id"]),
                "title": str(row["title"]),
                "genre": str(row["genre"]),
                "overview": str(row.get("overview", "")),
                "release_year": int(row["release_year"]) if not pd.isna(row.get("release_year", np.nan)) else None,
                "rating": float(row["rating"]) if not pd.isna(row.get("rating", np.nan)) else None,
                "poster_path": str(row.get("poster_path", "")) if row.get("poster_path") else None,
            })

        return results


recommender = MovieRecommender()
