import os
import json
from flask import Flask, jsonify, request, send_from_directory
from dotenv import load_dotenv

from services.movie_service import movie_service
from services.recommender import recommender

# Load environment variables from .env if present
load_dotenv()

app = Flask(__name__, static_folder='.', static_url_path='')

# In-memory storage for bookings and feedback
BOOKINGS_FILE = "data_bookings.json"
FEEDBACK_FILE = "data_feedback.json"

def load_data(file_path, default_val):
    if os.path.exists(file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return default_val
    return default_val

def save_data(file_path, data):
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        print(f"Error saving data to {file_path}: {e}")

bookings_db = load_data(BOOKINGS_FILE, [])
feedback_db = load_data(FEEDBACK_FILE, [
    {
        "id": 1,
        "name": "Sarah Connor",
        "rating": 5,
        "comments": "Amazing IMAX experience for Terminator 2! Booking process was seamless.",
        "date": "2026-04-15"
    },
    {
        "id": 2,
        "name": "Alex Mercer",
        "rating": 5,
        "comments": "The personalized recommendations matched my taste in Sci-Fi perfectly! Found Interstellar and Dune 2.",
        "date": "2026-04-20"
    }
])
booking_counter = max([b.get("id", 0) for b in bookings_db], default=100) + 1


# Serve Frontend Web Pages
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    if os.path.exists(os.path.join('.', path)):
        return send_from_directory('.', path)
    return send_from_directory('.', 'index.html')


# REST API Endpoints
@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({
        "status": "online",
        "api_configured": movie_service.is_api_configured(),
        "source": "TMDB Live API" if movie_service.is_api_configured() else "Python Fallback Dataset"
    })

@app.route('/api/movies', methods=['GET'])
def get_movies():
    movies = movie_service.get_all_movies()
    return jsonify({"success": True, "count": len(movies), "movies": movies})

@app.route('/api/movies/search', methods=['GET'])
def search_movies():
    query = request.args.get('q', '')
    movies = movie_service.search_movies(query)
    return jsonify({"success": True, "query": query, "count": len(movies), "movies": movies})

@app.route('/api/movies/<int:movie_id>', methods=['GET'])
def get_movie_detail(movie_id):
    movie = movie_service.get_movie_by_id(movie_id)
    if not movie:
        return jsonify({"success": False, "error": "Movie not found"}), 404
    
    similar = recommender.get_similar_movies(movie_id, limit=4)
    movie["similarMovies"] = similar
    return jsonify({"success": True, "movie": movie})

@app.route('/api/genres', methods=['GET'])
def get_genres():
    genres = movie_service.get_all_genres()
    return jsonify({"success": True, "genres": genres})

@app.route('/api/recommendations/personalized', methods=['POST'])
def get_personalized_recommendations():
    try:
        prefs = request.get_json() or {}
        limit = int(prefs.get("limit", 6))
        recommendations = recommender.get_personalized_recommendations(prefs, limit=limit)
        return jsonify({
            "success": True,
            "count": len(recommendations),
            "recommendations": recommendations
        })
    except Exception as e:
        print(f"Error generating recommendations: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/bookings', methods=['GET'])
def get_bookings():
    email = request.args.get('email', '').strip().lower()
    if email:
        user_bookings = [b for b in bookings_db if b.get('email', '').strip().lower() == email and b.get('status') == 'ACTIVE']
        return jsonify({"success": True, "bookings": user_bookings})
    return jsonify({"success": True, "bookings": bookings_db})

@app.route('/api/bookings', methods=['POST'])
def create_booking():
    global booking_counter
    data = request.get_json() or {}
    
    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    show_id = data.get("showId")
    seats = int(data.get("seats", 1))

    if not name or not email or not show_id:
        return jsonify({"success": False, "error": "Missing required fields (name, email, showId)"}), 400

    booking_id = booking_counter
    booking_counter += 1

    new_booking = {
        "id": booking_id,
        "name": name,
        "email": email,
        "showId": show_id,
        "seatsBooked": seats,
        "status": "ACTIVE",
        "createdAt": "2026-05-01T12:00:00"
    }

    bookings_db.append(new_booking)
    save_data(BOOKINGS_FILE, bookings_db)

    return jsonify({
        "success": True,
        "message": "Booking confirmed successfully!",
        "booking": new_booking
    }), 201

@app.route('/api/bookings/<int:booking_id>', methods=['DELETE'])
def cancel_booking(booking_id):
    data = request.get_json() or {}
    email = data.get("email", "").strip().lower()

    found = None
    for b in bookings_db:
        if b.get("id") == booking_id:
            if b.get("email", "").strip().lower() == email:
                found = b
                b["status"] = "CANCELLED"
                break
            else:
                return jsonify({"success": False, "error": "Email does not match booking record."}), 403

    if not found:
        return jsonify({"success": False, "error": "Booking ID not found."}), 404

    save_data(BOOKINGS_FILE, bookings_db)
    return jsonify({"success": True, "message": f"Booking #{booking_id} cancelled successfully."})

@app.route('/api/feedback', methods=['GET'])
def get_feedback():
    return jsonify({"success": True, "feedback": feedback_db})

@app.route('/api/feedback', methods=['POST'])
def add_feedback():
    data = request.get_json() or {}
    name = data.get("name", "").strip()
    rating = int(data.get("rating", 5))
    comments = data.get("comments", "").strip()

    if not name or not comments:
        return jsonify({"success": False, "error": "Name and comments are required."}), 400

    item = {
        "id": len(feedback_db) + 1,
        "name": name,
        "rating": rating,
        "comments": comments,
        "date": "2026-05-01"
    }

    feedback_db.insert(0, item)
    save_data(FEEDBACK_FILE, feedback_db)

    return jsonify({"success": True, "message": "Feedback submitted!", "feedback": item}), 201


if __name__ == '__main__':
    port = int(os.getenv("PORT", 5000))
    print(f"\n========================================================")
    print(f" Cineplex Movie Recommendation & Retrieval System")
    print(f" Server running on http://127.0.0.1:{port}")
    print(f" Data Source: {'TMDB Live API' if movie_service.is_api_configured() else 'Python Fallback Dataset'}")
    print(f"========================================================\n")
    app.run(host='0.0.0.0', port=port, debug=True)
