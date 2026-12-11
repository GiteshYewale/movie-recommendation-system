# Cineplex - Python Movie Retrieval & Personalized Recommendation Engine

A full-stack Python web application that retrieves movie information via **TMDB API** (or fallback dataset) and generates personalized movie recommendations using **scikit-learn** content-based similarity and user preference matching.

---

## 🌟 Features

1. **Live Movie API Integration**:
   - Fetches live trending movies, detailed metadata, posters, ratings, and release dates from **The Movie Database (TMDB) API**.
   - Built-in rich offline fallback dataset so the app functions seamlessly out of the box even without an API key.

2. **Python Recommendation Engine**:
   - **Content-Based Recommendation**: Uses TF-IDF vectorization and Cosine Similarity to find similar movies based on plot overviews, genres, and keywords.
   - **Personalized Preference Engine**: Interactive recommendation quiz allowing users to select favorite genres, minimum rating thresholds, and release eras to receive custom movie recommendations with match percentage badges (e.g. `96% Match`).

3. **Full Ticket Booking & Customer Feedback System**:
   - Real-time showtime selection and ticket booking.
   - Manage and cancel bookings via REST API endpoints.
   - Customer feedback review submission and viewing.

4. **Modern Glassmorphism UI**:
   - Dark mode responsive interface built with modern CSS and vanilla JavaScript communicating with the Flask backend.

---

## 🚀 Quick Start Instructions

### 1. Install Dependencies
Make sure Python 3.9+ is installed on your system, then install requirements:
```bash
pip install -r requirements.txt
```

### 2. (Optional) Configure TMDB API Key
Copy `.env.example` to `.env` and add your free TMDB API key:
```bash
cp .env.example .env
```
Inside `.env`:
```env
TMDB_API_KEY=your_actual_tmdb_api_key_here
PORT=5000
```
> *Note: If no API key is set, the system automatically uses the built-in offline movie database.*

### 3. Run the Flask Web Application
Start the server:
```bash
python app.py
```

Open your browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 📁 Project Architecture

```
movie recom/
├── app.py                      # Main Flask application & REST API server
├── services/
│   ├── movie_service.py        # API integration (TMDB & fallback dataset)
│   └── recommender.py          # TF-IDF & preference recommendation algorithms
├── index.html                  # Main Web UI with Recommendation Quiz section
├── js/
│   └── script.js               # Frontend JavaScript client for REST API
├── css/
│   └── style.css               # Modern glassmorphism UI styles
├── requirements.txt            # Python dependencies (Flask, scikit-learn, requests)
├── .env.example                # Environment variables template
└── README.md                   # Project documentation
```

---

## 🛠️ API Endpoints Summary

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/status` | Check backend & TMDB API connection status |
| `GET` | `/api/movies` | List now-showing / trending movies |
| `GET` | `/api/movies/search?q=...` | Search movies live by query or genre |
| `GET` | `/api/movies/<id>` | Movie details + TF-IDF similar movie suggestions |
| `GET` | `/api/genres` | List available movie genres |
| `POST` | `/api/recommendations/personalized` | Generate personalized recommendations based on quiz choices |
| `POST` | `/api/bookings` | Confirm movie ticket booking |
| `DELETE` | `/api/bookings/<id>` | Cancel an existing booking |
| `GET` | `/api/feedback` | Fetch customer feedback & reviews |
| `POST` | `/api/feedback` | Submit new customer review |
