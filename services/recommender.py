import math
from typing import List, Dict, Any, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from services.movie_service import movie_service

class MovieRecommender:
    def __init__(self):
        pass

    def _build_corpus(self, movies: List[Dict[str, Any]]) -> List[str]:
        corpus = []
        for m in movies:
            title = m.get("title", "")
            overview = m.get("overview", "")
            genre = m.get("genre", "")
            genres = " ".join(m.get("genres", []))
            keywords = " ".join(m.get("keywords", []))
            
            # Combine fields into rich textual representation
            text = f"{title} {genre} {genres} {overview} {keywords}".lower()
            corpus.append(text)
        return corpus

    def get_similar_movies(self, target_movie_id: int, limit: int = 4) -> List[Dict[str, Any]]:
        """Compute content similarity between target movie and all other movies using TF-IDF & Cosine Similarity."""
        all_movies = movie_service.get_all_movies()
        if not all_movies:
            return []

        target_idx = None
        for i, m in enumerate(all_movies):
            if m.get("id") == target_movie_id or m.get("tmdb_id") == target_movie_id:
                target_idx = i
                break

        if target_idx is None:
            # Fallback if target movie isn't in main list
            return [m for m in all_movies[:limit]]

        corpus = self._build_corpus(all_movies)
        try:
            vectorizer = TfidfVectorizer(stop_words='english')
            tfidf_matrix = vectorizer.fit_transform(corpus)
            similarity_scores = cosine_similarity(tfidf_matrix[target_idx], tfidf_matrix).flatten()

            # Rank indices by score excluding target movie itself
            related_indices = similarity_scores.argsort()[::-1]
            results = []
            for idx in related_indices:
                if idx == target_idx:
                    continue
                m_copy = dict(all_movies[idx])
                score_pct = int(round(similarity_scores[idx] * 100))
                # Normalize lower similarity bounds for user UI display (between 65% and 98%)
                match_pct = max(65, min(98, 65 + int(score_pct * 0.35)))
                m_copy["matchScore"] = match_pct
                results.append(m_copy)
                if len(results) >= limit:
                    break

            return results
        except Exception as e:
            print(f"[MovieRecommender] Error computing similarity: {e}")
            # Fallback: return movies with matching genre
            target_genre = all_movies[target_idx].get("genre")
            matches = [dict(m) for m in all_movies if m.get("id") != target_movie_id and m.get("genre") == target_genre]
            for m in matches:
                m["matchScore"] = 85
            return matches[:limit]

    def get_personalized_recommendations(self, prefs: Dict[str, Any], limit: int = 6) -> List[Dict[str, Any]]:
        """
        Generate personalized movie recommendations based on user preference profile:
        - preferred_genres: list of strings (e.g. ['Sci-Fi', 'Action'])
        - min_rating: float (e.g. 7.5)
        - preferred_era: string ('all', 'classic', '2000s', 'modern')
        - favorite_ids: list of int
        """
        all_movies = movie_service.get_all_movies()
        if not all_movies:
            return []

        user_genres = [g.strip().lower() for g in prefs.get("genres", [])]
        min_rating = float(prefs.get("minRating", 0))
        preferred_era = prefs.get("era", "all").lower()
        favorite_ids = set(prefs.get("favoriteIds", []))

        scored_movies = []

        for movie in all_movies:
            # Skip movies user explicitly added to favorites if requested
            m_id = movie.get("id")
            
            score = 0.0

            # 1. Genre score (Max 45 points)
            m_genres = [g.lower() for g in movie.get("genres", [movie.get("genre", "")])]
            if user_genres:
                matching_genres = [g for g in m_genres if g in user_genres or movie.get("genre", "").lower() in user_genres]
                if matching_genres:
                    score += 45.0 * (len(matching_genres) / len(user_genres))
                else:
                    score += 5.0  # Base curiosity points
            else:
                score += 35.0  # Default genre points if no preference specified

            # 2. Rating score (Max 25 points)
            m_rating = float(movie.get("rating", 7.0))
            if m_rating >= min_rating:
                score += 25.0 * (m_rating / 10.0)
            else:
                # Penalty for falling below user's minimum rating filter
                score += max(0.0, 25.0 * (m_rating / 10.0) - 10.0)

            # 3. Release Era score (Max 15 points)
            rel_date = movie.get("releaseDate", "2020-01-01")
            year = int(rel_date.split("-")[0]) if "-" in rel_date else 2020
            
            if preferred_era == "classic" and year < 2000:
                score += 15.0
            elif preferred_era == "2000s" and 2000 <= year < 2010:
                score += 15.0
            elif preferred_era == "modern" and year >= 2010:
                score += 15.0
            elif preferred_era == "all":
                score += 12.0
            else:
                score += 5.0

            # 4. Favorite baseline bonus (Max 15 points)
            if favorite_ids:
                if m_id in favorite_ids:
                    score += 15.0
                else:
                    score += 10.0
            else:
                score += 10.0

            # Normalize match score between 70% and 99%
            final_match_pct = int(round(min(99.0, max(70.0, score))))

            m_copy = dict(movie)
            m_copy["matchScore"] = final_match_pct
            m_copy["matchReasons"] = self._explain_match(movie, user_genres, min_rating, preferred_era)
            scored_movies.append(m_copy)

        # Sort descending by matchScore
        scored_movies.sort(key=lambda x: x["matchScore"], reverse=True)
        return scored_movies[:limit]

    def _explain_match(self, movie: Dict[str, Any], user_genres: List[str], min_rating: float, era: str) -> List[str]:
        reasons = []
        m_genre = movie.get("genre", "")
        m_genres = [g.lower() for g in movie.get("genres", [m_genre])]
        
        for ug in user_genres:
            if ug in m_genres or ug == m_genre.lower():
                reasons.append(f"Matches your preference for {m_genre}")
                break

        if float(movie.get("rating", 0)) >= 8.5:
            reasons.append(f"Critically Acclaimed ({movie.get('rating')}/10)")
        
        return reasons if reasons else ["Top Pick for You"]


# Singleton instance
recommender = MovieRecommender()
