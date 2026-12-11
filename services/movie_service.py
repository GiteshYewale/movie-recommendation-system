import os
import requests
from typing import List, Dict, Any, Optional

# TMDB API base URL & image base URL
TMDB_BASE_URL = "https://api.themoviedb.org/3"
TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"

# Comprehensive Fallback Dataset used when no API key is provided or API request fails
FALLBACK_MOVIES: List[Dict[str, Any]] = [
    {
        "id": 1,
        "tmdb_id": 27205,
        "title": "Inception",
        "overview": "A thief who steals corporate secrets through the use of dream-sharing technology is given the inverse task of planting an idea into the mind of a C.E.O.",
        "imageUrl": "images/inception.png",
        "backdropUrl": "images/inception.png",
        "genre": "Sci-Fi",
        "genres": ["Sci-Fi", "Action", "Adventure"],
        "duration": 148,
        "rating": 8.8,
        "releaseDate": "2010-07-16",
        "keywords": ["dreams", "mind-bending", "heist", "subconscious", "reality"]
    },
    {
        "id": 2,
        "tmdb_id": 155,
        "title": "The Dark Knight",
        "overview": "When the menace known as the Joker wreaks havoc and chaos on the people of Gotham, Batman must accept one of the greatest psychological and physical tests of his ability to fight injustice.",
        "imageUrl": "images/the_dark_knight.png",
        "backdropUrl": "images/the_dark_knight.png",
        "genre": "Action",
        "genres": ["Action", "Crime", "Drama"],
        "duration": 152,
        "rating": 9.0,
        "releaseDate": "2008-07-18",
        "keywords": ["superhero", "vigilante", "joker", "gotham", "chaos", "crime"]
    },
    {
        "id": 3,
        "tmdb_id": 157336,
        "title": "Interstellar",
        "overview": "A team of explorers travel through a wormhole in space in an attempt to ensure humanity's survival as Earth faces agricultural collapse.",
        "imageUrl": "images/interstellar.png",
        "backdropUrl": "images/interstellar.png",
        "genre": "Sci-Fi",
        "genres": ["Sci-Fi", "Drama", "Adventure"],
        "duration": 169,
        "rating": 8.7,
        "releaseDate": "2014-11-07",
        "keywords": ["space", "black hole", "wormhole", "time dilation", "father daughter", "future"]
    },
    {
        "id": 4,
        "tmdb_id": 280,
        "title": "Terminator 2: Judgment Day",
        "overview": "A cyborg, identical to the one who failed to kill Sarah Connor, must now protect her ten year old son John from an even more advanced and powerful cyborg.",
        "imageUrl": "images/terminator_2.png",
        "backdropUrl": "images/terminator_2.png",
        "genre": "Action",
        "genres": ["Action", "Sci-Fi"],
        "duration": 137,
        "rating": 8.6,
        "releaseDate": "1991-07-03",
        "keywords": ["cyborg", "time travel", "future", "robot", "action", "ai"]
    },
    {
        "id": 5,
        "tmdb_id": 512195,
        "title": "Red Notice",
        "overview": "An Interpol agent tracks the world's most wanted art thief, forming an unlikely alliance to execute a daring heist.",
        "imageUrl": "images/red_notice.png",
        "backdropUrl": "images/red_notice.png",
        "genre": "Comedy",
        "genres": ["Comedy", "Action", "Crime"],
        "duration": 118,
        "rating": 6.3,
        "releaseDate": "2021-11-05",
        "keywords": ["heist", "art thief", "interpol", "humor", "partner"]
    },
    {
        "id": 6,
        "tmdb_id": 370172,
        "title": "No Time to Die",
        "overview": "James Bond has left active service. His peace is short-lived when Felix Leiter, an old friend from the CIA, turns up asking for help.",
        "imageUrl": "images/no_time_to_die.png",
        "backdropUrl": "images/no_time_to_die.png",
        "genre": "Action",
        "genres": ["Action", "Thriller", "Adventure"],
        "duration": 163,
        "rating": 7.3,
        "releaseDate": "2021-09-30",
        "keywords": ["james bond", "spy", "007", "secret agent", "action"]
    },
    {
        "id": 7,
        "tmdb_id": 36557,
        "title": "Casino Royale",
        "overview": "After earning 00 status and a licence to kill, secret agent James Bond sets out on his first mission as 007 to defeat a high-stakes poker banker.",
        "imageUrl": "images/casino_royale.png",
        "backdropUrl": "images/casino_royale.png",
        "genre": "Action",
        "genres": ["Action", "Thriller", "Adventure"],
        "duration": 144,
        "rating": 8.0,
        "releaseDate": "2006-11-16",
        "keywords": ["james bond", "poker", "casino", "007", "secret agent"]
    },
    {
        "id": 8,
        "tmdb_id": 634649,
        "title": "Spider-Man: No Way Home",
        "overview": "With Spider-Man's identity now revealed, Peter asks Doctor Strange for help. When a spell goes wrong, dangerous foes from other worlds start to appear.",
        "imageUrl": "images/spiderman_nwh.png",
        "backdropUrl": "images/spiderman_nwh.png",
        "genre": "Action",
        "genres": ["Action", "Adventure", "Sci-Fi"],
        "duration": 148,
        "rating": 8.2,
        "releaseDate": "2021-12-17",
        "keywords": ["multiverse", "spider-man", "marvel", "superhero", "magic"]
    },
    {
        "id": 9,
        "tmdb_id": 693134,
        "title": "Dune: Part Two",
        "overview": "Paul Atreides unites with Chani and the Fremen while seeking revenge against the conspirators who destroyed his family.",
        "imageUrl": "images/dune_part_two.png",
        "backdropUrl": "images/dune_part_two.png",
        "genre": "Sci-Fi",
        "genres": ["Sci-Fi", "Adventure", "Drama"],
        "duration": 166,
        "rating": 8.5,
        "releaseDate": "2024-03-01",
        "keywords": ["desert", "spice", "sandworm", "prophecy", "war", "empire"]
    },
    {
        "id": 10,
        "tmdb_id": 872585,
        "title": "Oppenheimer",
        "overview": "The story of American scientist J. Robert Oppenheimer and his role in the development of the atomic bomb during World War II.",
        "imageUrl": "images/oppenheimer.png",
        "backdropUrl": "images/oppenheimer.png",
        "genre": "Drama",
        "genres": ["Drama", "History", "Biography"],
        "duration": 180,
        "rating": 8.9,
        "releaseDate": "2023-07-21",
        "keywords": ["atomic bomb", "physics", "world war ii", "history", "biography"]
    },
    {
        "id": 11,
        "tmdb_id": 603,
        "title": "The Matrix",
        "overview": "When a beautiful stranger leads computer hacker Neo to a forbidding underworld, he discovers the shocking truth about the simulated reality he lives in.",
        "imageUrl": "images/the_matrix.png",
        "backdropUrl": "images/the_matrix.png",
        "genre": "Sci-Fi",
        "genres": ["Sci-Fi", "Action"],
        "duration": 136,
        "rating": 8.7,
        "releaseDate": "1999-03-31",
        "keywords": ["virtual reality", "hacker", "cyberpunk", "chosen one", "dystopia"]
    },
    {
        "id": 12,
        "tmdb_id": 603692,
        "title": "John Wick: Chapter 4",
        "overview": "John Wick uncovers a path to defeating The High Table, but to earn his freedom he must face a new enemy with powerful alliances across the globe.",
        "imageUrl": "images/john_wick_4.png",
        "backdropUrl": "images/john_wick_4.png",
        "genre": "Action",
        "genres": ["Action", "Crime", "Thriller"],
        "duration": 169,
        "rating": 7.8,
        "releaseDate": "2023-03-24",
        "keywords": ["assassin", "revenge", "martial arts", "gun fu", "action"]
    },
    {
        "id": 13,
        "tmdb_id": 313369,
        "title": "La La Land",
        "overview": "While navigating their careers in Los Angeles, a pianist and an actress fall in love while attempting to reconcile their aspirations for the future.",
        "imageUrl": "images/la_la_land.png",
        "backdropUrl": "images/la_la_land.png",
        "genre": "Romance",
        "genres": ["Romance", "Drama", "Music"],
        "duration": 128,
        "rating": 8.0,
        "releaseDate": "2016-12-09",
        "keywords": ["jazz", "musical", "hollywood", "love story", "dreams", "artist"]
    },
    {
        "id": 14,
        "tmdb_id": 238,
        "title": "The Godfather",
        "overview": "The aging patriarch of an organized crime dynasty transfers control of his clandestine empire to his reluctant son.",
        "imageUrl": "images/the_godfather.png",
        "backdropUrl": "images/the_godfather.png",
        "genre": "Crime",
        "genres": ["Crime", "Drama"],
        "duration": 175,
        "rating": 9.2,
        "releaseDate": "1972-03-24",
        "keywords": ["mafia", "family", "crime syndicate", "godfather", "classic"]
    },
    {
        "id": 15,
        "tmdb_id": 98,
        "title": "Gladiator",
        "overview": "A former Roman General sets out to exact vengeance against the corrupt emperor who murdered his family and sent him into slavery.",
        "imageUrl": "images/gladiator.png",
        "backdropUrl": "images/gladiator.png",
        "genre": "Action",
        "genres": ["Action", "Drama", "Adventure"],
        "duration": 155,
        "rating": 8.5,
        "releaseDate": "2000-05-05",
        "keywords": ["rome", "gladiator", "revenge", "emperor", "arena", "historical"]
    },
    {
        "id": 16,
        "tmdb_id": 129,
        "title": "Spirited Away",
        "overview": "A ten-year-old girl wanders into a world ruled by gods, witches, and spirits, and where humans are changed into beasts.",
        "imageUrl": "images/placeholder.png",
        "backdropUrl": "images/placeholder.png",
        "genre": "Animation",
        "genres": ["Animation", "Family", "Fantasy"],
        "duration": 125,
        "rating": 8.6,
        "releaseDate": "2001-07-20",
        "keywords": ["anime", "spirits", "ghibli", "magic", "fantasy", "journey"]
    },
    {
        "id": 17,
        "tmdb_id": 496243,
        "title": "Parasite",
        "overview": "Greed and class discrimination threaten the newly formed symbiotic relationship between the wealthy Park family and the destitute Kim clan.",
        "imageUrl": "images/placeholder.png",
        "backdropUrl": "images/placeholder.png",
        "genre": "Thriller",
        "genres": ["Thriller", "Drama", "Comedy"],
        "duration": 132,
        "rating": 8.5,
        "releaseDate": "2019-05-30",
        "keywords": ["class struggle", "dark comedy", "seoul", "family", "social commentary"]
    },
    {
        "id": 18,
        "tmdb_id": 680,
        "title": "Pulp Fiction",
        "overview": "The lives of two mob hitmen, a boxer, a gangster and his wife, and a pair of diner bandits intertw in four tales of violence and redemption.",
        "imageUrl": "images/placeholder.png",
        "backdropUrl": "images/placeholder.png",
        "genre": "Crime",
        "genres": ["Crime", "Drama"],
        "duration": 154,
        "rating": 8.9,
        "releaseDate": "1994-09-10",
        "keywords": ["hitman", "nonlinear", "cult classic", "gangster", "tarantino"]
    }
]


# Default show times generator for booking tickets
def _generate_shows_for_movie(movie_id: int) -> List[Dict[str, Any]]:
    return [
        {"id": movie_id * 10 + 1, "movieId": movie_id, "showTime": "2026-05-01T10:00:00", "totalSeats": 100},
        {"id": movie_id * 10 + 2, "movieId": movie_id, "showTime": "2026-05-01T14:30:00", "totalSeats": 120},
        {"id": movie_id * 10 + 3, "movieId": movie_id, "showTime": "2026-05-01T19:00:00", "totalSeats": 150}
    ]


class MovieService:
    def __init__(self):
        self.api_key = os.getenv("TMDB_API_KEY", "").strip()

    def is_api_configured(self) -> bool:
        return bool(self.api_key)

    def _fetch_from_tmdb(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        if not self.api_key:
            return None
        
        url = f"{TMDB_BASE_URL}{endpoint}"
        query_params = {"api_key": self.api_key}
        if params:
            query_params.update(params)
        
        try:
            response = requests.get(url, params=query_params, timeout=5)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"[MovieService] API Error calling {endpoint}: {e}")
        
        return None

    def _format_tmdb_movie(self, tmdb_item: Dict[str, Any]) -> Dict[str, Any]:
        poster_path = tmdb_item.get("poster_path")
        backdrop_path = tmdb_item.get("backdrop_path")
        
        image_url = f"{TMDB_IMAGE_BASE_URL}{poster_path}" if poster_path else "images/placeholder.png"
        backdrop_url = f"{TMDB_IMAGE_BASE_URL}{backdrop_path}" if backdrop_path else image_url

        # Mapping genre IDs to main genre name
        genre_name = "Action"
        genre_ids = tmdb_item.get("genre_ids", [])
        if genre_ids:
            genre_name = self.get_genre_name(genre_ids[0])

        return {
            "id": tmdb_item.get("id"),
            "tmdb_id": tmdb_item.get("id"),
            "title": tmdb_item.get("title") or tmdb_item.get("name") or "Untitled",
            "overview": tmdb_item.get("overview") or "No overview available.",
            "imageUrl": image_url,
            "backdropUrl": backdrop_url,
            "genre": genre_name,
            "genres": [self.get_genre_name(gid) for gid in genre_ids] if genre_ids else [genre_name],
            "duration": tmdb_item.get("runtime") or 120,
            "rating": round(tmdb_item.get("vote_average", 7.0), 1),
            "releaseDate": tmdb_item.get("release_date") or tmdb_item.get("first_air_date") or "2024-01-01",
            "keywords": [genre_name.lower(), "movie", "cinema"]
        }

    def get_genre_name(self, genre_id: int) -> str:
        genres_map = {
            28: "Action", 12: "Adventure", 16: "Animation", 35: "Comedy",
            80: "Crime", 99: "Documentary", 18: "Drama", 10751: "Family",
            14: "Fantasy", 36: "History", 27: "Horror", 10402: "Music",
            9648: "Mystery", 10749: "Romance", 878: "Sci-Fi", 10770: "TV Movie",
            53: "Thriller", 10752: "War", 37: "Western"
        }
        return genres_map.get(genre_id, "Drama")

    def get_all_movies(self) -> List[Dict[str, Any]]:
        """Fetch movies list from TMDB API if key exists, otherwise fallback to rich built-in dataset."""
        if self.is_api_configured():
            data = self._fetch_from_tmdb("/movie/popular")
            if data and "results" in data:
                return [self._format_tmdb_movie(m) for m in data["results"]]
        
        return FALLBACK_MOVIES

    def search_movies(self, query: str) -> List[Dict[str, Any]]:
        """Search movies by title, genre, or keyword."""
        if not query or not query.strip():
            return self.get_all_movies()
        
        query_str = query.strip().lower()

        if self.is_api_configured():
            data = self._fetch_from_tmdb("/search/movie", {"query": query_str})
            if data and "results" in data:
                return [self._format_tmdb_movie(m) for m in data["results"]]

        # Fallback local search
        results = []
        for movie in FALLBACK_MOVIES:
            title_match = query_str in movie["title"].lower()
            genre_match = query_str in movie["genre"].lower() or any(query_str in g.lower() for g in movie.get("genres", []))
            desc_match = query_str in movie["overview"].lower()
            if title_match or genre_match or desc_match:
                results.append(movie)
        return results

    def get_movie_by_id(self, movie_id: int) -> Optional[Dict[str, Any]]:
        """Get single movie by ID with detailed info."""
        if self.is_api_configured():
            data = self._fetch_from_tmdb(f"/movie/{movie_id}")
            if data:
                movie = self._format_tmdb_movie(data)
                movie["duration"] = data.get("runtime") or 120
                movie["shows"] = _generate_shows_for_movie(movie["id"])
                return movie

        # Local fallback search
        for movie in FALLBACK_MOVIES:
            if movie["id"] == movie_id or movie.get("tmdb_id") == movie_id:
                movie_copy = dict(movie)
                movie_copy["shows"] = _generate_shows_for_movie(movie_copy["id"])
                return movie_copy
        
        return None

    def get_all_genres(self) -> List[str]:
        """Return distinct genres list."""
        all_g = set()
        for m in FALLBACK_MOVIES:
            all_g.add(m["genre"])
            for g in m.get("genres", []):
                all_g.add(g)
        return sorted(list(all_g))


# Singleton instance
movie_service = MovieService()
