// ============================================================
// Cineplex - Movie Recommendation & Booking Platform Script
// Connects UI dynamically to Python Flask REST API (/api/*)
// ============================================================

const API_BASE = '/api';
const TICKET_PRICE = 12.00; // Estimated ticket price

let currentSection = 'home';
let selectedMovie = null;
let selectedShow = null;
let allGenres = [];
let activeCategoryFilter = 'all';

document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    initSearchAndFilters();
    initRecommendationForm();
    initBookingForm();
    initCancelForm();
    initFeedbackForm();

    // Check Backend API Connection Status
    checkBackendStatus();

    // Initial data fetch
    loadMovies();
    loadGenres();
});

// ============================================================
// BACKEND STATUS
// ============================================================
async function checkBackendStatus() {
    const banner = document.getElementById('api-status-banner');
    const statusText = document.getElementById('status-text');
    if (!banner || !statusText) return;

    try {
        const res = await fetch(`${API_BASE}/status`);
        const data = await res.json();
        if (data.status === 'online') {
            banner.classList.add('online');
            statusText.textContent = `Python Backend (${data.source})`;
        } else {
            statusText.textContent = 'Backend Offline';
        }
    } catch (e) {
        statusText.textContent = 'Running in Client Mode';
        console.warn('Backend status check failed:', e);
    }
}

// ============================================================
// NAVIGATION
// ============================================================
function initNavigation() {
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const targetSection = link.getAttribute('data-section');
            showSection(targetSection);
        });
    });

    const backBtn = document.getElementById('back-to-movies-btn');
    if (backBtn) {
        backBtn.addEventListener('click', () => {
            showSection(currentSection === 'recommendations' ? 'recommendations' : 'home');
        });
    }

    const closeBtn = document.getElementById('close-booking-modal-btn');
    if (closeBtn) {
        closeBtn.addEventListener('click', closeBookingModal);
    }
}

function showSection(sectionId) {
    if (sectionId !== 'movie-details') {
        currentSection = sectionId;
    }

    document.querySelectorAll('.nav-link').forEach(link => {
        if (link.getAttribute('data-section') === sectionId) {
            link.classList.add('active');
        } else {
            link.classList.remove('active');
        }
    });

    document.querySelectorAll('.section').forEach(sec => {
        sec.classList.add('hidden');
        sec.classList.remove('active');
    });

    const target = document.getElementById(sectionId);
    if (target) {
        target.classList.remove('hidden');
        target.classList.add('active');
    }

    // Load section specific data
    if (sectionId === 'home') loadMovies();
    if (sectionId === 'recommendations' && allGenres.length === 0) loadGenres();
    if (sectionId === 'feedback') loadFeedback();
}

// ============================================================
// HOME - MOVIES LIST & SEARCH/FILTERS
// ============================================================
async function loadMovies() {
    const grid = document.getElementById('movie-grid');
    const countBadge = document.getElementById('movie-count-badge');
    
    grid.innerHTML = `
        <div class="loader-container">
            <div class="spinner"></div>
            <p>Loading movies from Python API...</p>
        </div>
    `;

    try {
        const res = await fetch(`${API_BASE}/movies`);
        const data = await res.json();

        if (data.success && data.movies) {
            if (countBadge) countBadge.textContent = `${data.movies.length} Movies Available`;
            filterAndRenderHomeMovies(data.movies);
        } else {
            grid.innerHTML = '<div class="placeholder-msg"><p>Failed to load movies.</p></div>';
        }
    } catch (err) {
        console.error('Error fetching movies:', err);
        grid.innerHTML = '<div class="placeholder-msg"><p>Error connecting to Python backend server.</p></div>';
    }
}

function initSearchAndFilters() {
    const searchInput = document.getElementById('search-input');
    const clearBtn = document.getElementById('clear-search-btn');
    const pills = document.querySelectorAll('.cat-pill');

    let debounceTimer;

    // Search input handler
    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            const query = e.target.value.trim();
            if (clearBtn) {
                if (query) clearBtn.classList.remove('hidden');
                else clearBtn.classList.add('hidden');
            }

            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(async () => {
                const grid = document.getElementById('movie-grid');
                grid.innerHTML = '<div class="loader-container"><div class="spinner"></div><p>Searching...</p></div>';

                try {
                    const res = await fetch(`${API_BASE}/movies/search?q=${encodeURIComponent(query)}`);
                    const data = await res.json();
                    if (data.success) {
                        const countBadge = document.getElementById('movie-count-badge');
                        if (countBadge) countBadge.textContent = `${data.movies.length} Search Results`;
                        renderMovieGrid(data.movies, grid);
                    }
                } catch (err) {
                    console.error('Search error:', err);
                }
            }, 300);
        });
    }

    if (clearBtn) {
        clearBtn.addEventListener('click', () => {
            searchInput.value = '';
            clearBtn.classList.add('hidden');
            loadMovies();
        });
    }

    // Category pill click handlers
    pills.forEach(pill => {
        pill.addEventListener('click', () => {
            pills.forEach(p => p.classList.remove('active'));
            pill.classList.add('active');
            activeCategoryFilter = pill.getAttribute('data-genre');
            loadMovies();
        });
    });
}

function filterAndRenderHomeMovies(movies) {
    const grid = document.getElementById('movie-grid');
    if (activeCategoryFilter === 'all') {
        renderMovieGrid(movies, grid);
    } else {
        const filtered = movies.filter(m => 
            m.genre.toLowerCase() === activeCategoryFilter.toLowerCase() ||
            (m.genres && m.genres.some(g => g.toLowerCase() === activeCategoryFilter.toLowerCase()))
        );
        renderMovieGrid(filtered, grid);
    }
}

function renderMovieGrid(movies, container, isRecommendation = false) {
    container.innerHTML = '';

    if (!movies || movies.length === 0) {
        container.innerHTML = `
            <div class="placeholder-msg">
                <i class="fa-solid fa-film placeholder-icon"></i>
                <p>No movies found matching your criteria.</p>
            </div>
        `;
        return;
    }

    movies.forEach(movie => {
        const card = document.createElement('div');
        card.className = 'movie-card';
        card.onclick = () => loadMovieDetails(movie.id);

        const matchBadge = movie.matchScore ? `<span class="badge badge-match">${movie.matchScore}% Match</span>` : '';
        const genreBadge = `<span class="badge badge-primary">${movie.genre}</span>`;
        const ratingBadge = movie.rating ? `<span class="badge badge-star"><i class="fa-solid fa-star"></i> ${movie.rating}</span>` : '';

        const year = movie.releaseDate ? movie.releaseDate.split('-')[0] : '2024';

        card.innerHTML = `
            <div class="card-img-wrapper">
                <img src="${movie.imageUrl}" alt="${movie.title}" class="movie-img" onerror="this.onerror=null; this.src='images/placeholder.png';">
                <div class="card-overlay-badges">
                    ${matchBadge || genreBadge}
                    ${ratingBadge}
                </div>
            </div>
            <div class="movie-content">
                <h3>${movie.title}</h3>
                <div class="card-meta">
                    <span><i class="fa-solid fa-clock"></i> ${movie.duration} min</span>
                    <span><i class="fa-solid fa-calendar"></i> ${year}</span>
                </div>
                ${movie.matchReasons ? `<p class="match-reason"><i class="fa-solid fa-lightbulb"></i> ${movie.matchReasons[0]}</p>` : ''}
            </div>
        `;
        container.appendChild(card);
    });
}

// ============================================================
// MOVIE DETAILS & SIMILAR RECOMMENDATIONS
// ============================================================
async function loadMovieDetails(movieId) {
    showSection('movie-details');

    const poster = document.getElementById('detail-poster');
    const title = document.getElementById('detail-title');
    const genre = document.getElementById('detail-genre');
    const duration = document.getElementById('detail-duration');
    const rating = document.getElementById('detail-rating');
    const release = document.getElementById('detail-release');
    const desc = document.getElementById('detail-desc');
    const showsList = document.getElementById('shows-list');
    const suggestionRow = document.getElementById('suggestion-row');

    poster.innerHTML = '<div class="loader-container"><div class="spinner"></div></div>';
    showsList.innerHTML = '';
    suggestionRow.innerHTML = '<div class="loader-container"><div class="spinner"></div></div>';

    try {
        const res = await fetch(`${API_BASE}/movies/${movieId}`);
        const data = await res.json();

        if (!data.success || !data.movie) {
            alert('Movie details not found');
            showSection('home');
            return;
        }

        const movie = data.movie;
        selectedMovie = movie;

        poster.innerHTML = `<img src="${movie.imageUrl}" alt="${movie.title}" onerror="this.onerror=null; this.src='images/placeholder.png';">`;
        title.textContent = movie.title;
        genre.textContent = movie.genre;
        duration.innerHTML = `<i class="fa-solid fa-clock"></i> ${movie.duration} min`;
        rating.innerHTML = `<i class="fa-solid fa-star"></i> ${movie.rating}`;
        release.innerHTML = `<i class="fa-solid fa-calendar"></i> ${movie.releaseDate ? movie.releaseDate.split('-')[0] : '2024'}`;
        desc.textContent = movie.overview;

        // Render Showtimes
        if (movie.shows && movie.shows.length > 0) {
            showsList.innerHTML = '';
            movie.shows.forEach(show => {
                const btn = document.createElement('button');
                btn.className = 'show-btn';
                const formattedTime = new Date(show.showTime).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
                const formattedDate = new Date(show.showTime).toLocaleDateString([], { month: 'short', day: 'numeric' });
                
                btn.innerHTML = `
                    <div><strong>${formattedTime}</strong></div>
                    <small style="color: var(--text-muted);">${formattedDate} • ${show.totalSeats} seats</small>
                `;
                btn.onclick = () => openBookingModal(show);
                showsList.appendChild(btn);
            });
        } else {
            showsList.innerHTML = '<p>No showtimes available for this movie.</p>';
        }

        // Render Content-Based Similar Movies
        if (movie.similarMovies && movie.similarMovies.length > 0) {
            suggestionRow.innerHTML = '';
            movie.similarMovies.forEach(sim => {
                const card = document.createElement('div');
                card.className = 'suggestion-card';
                card.onclick = () => loadMovieDetails(sim.id);
                card.innerHTML = `
                    <div style="position: absolute; top: 8px; right: 8px; z-index: 2;">
                        <span class="badge badge-match">${sim.matchScore}% Match</span>
                    </div>
                    <img src="${sim.imageUrl}" alt="${sim.title}" onerror="this.onerror=null; this.src='images/placeholder.png';">
                    <div class="suggestion-info">
                        <h4>${sim.title}</h4>
                        <p style="font-size: 12px; color: var(--text-muted); margin-top: 4px;">
                            <i class="fa-solid fa-star text-star"></i> ${sim.rating} | ${sim.genre}
                        </p>
                    </div>
                `;
                suggestionRow.appendChild(card);
            });
        } else {
            suggestionRow.innerHTML = '<p class="placeholder-msg">No similar recommendations found.</p>';
        }

    } catch (err) {
        console.error('Error loading movie details:', err);
    }
}

// ============================================================
// PERSONALIZED RECOMMENDATION QUIZ
// ============================================================
async function loadGenres() {
    const container = document.getElementById('genre-checkboxes');
    if (!container) return;

    try {
        const res = await fetch(`${API_BASE}/genres`);
        const data = await res.json();

        if (data.success && data.genres) {
            allGenres = data.genres;
            container.innerHTML = '';

            allGenres.forEach(genre => {
                const label = document.createElement('label');
                label.className = 'genre-pill';
                label.innerHTML = `
                    <input type="checkbox" name="genres" value="${genre}">
                    <span>${genre}</span>
                `;
                container.appendChild(label);
            });
        }
    } catch (err) {
        console.error('Error loading genres:', err);
    }
}

function initRecommendationForm() {
    const form = document.getElementById('reco-form');
    const ratingRange = document.getElementById('reco-rating');
    const ratingDisplay = document.getElementById('rating-val-display');

    if (ratingRange && ratingDisplay) {
        ratingRange.addEventListener('input', (e) => {
            ratingDisplay.textContent = e.target.value;
        });
    }

    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            const checkedGenres = Array.from(document.querySelectorAll('input[name="genres"]:checked')).map(cb => cb.value);
            const minRating = parseFloat(document.getElementById('reco-rating').value);
            const era = document.getElementById('reco-era').value;

            const grid = document.getElementById('reco-movie-grid');
            const countBadge = document.getElementById('reco-match-count');
            grid.innerHTML = '<div class="loader-container"><div class="spinner"></div><p>Calculating Personalized Recommendation Vectors...</p></div>';

            try {
                const res = await fetch(`${API_BASE}/recommendations/personalized`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        genres: checkedGenres,
                        minRating: minRating,
                        era: era,
                        limit: 6
                    })
                });

                const data = await res.json();
                if (data.success && data.recommendations) {
                    if (countBadge) {
                        countBadge.classList.remove('hidden');
                        countBadge.textContent = `${data.recommendations.length} Matches Generated`;
                    }
                    renderMovieGrid(data.recommendations, grid, true);
                } else {
                    grid.innerHTML = '<p class="placeholder-msg">Could not generate recommendations.</p>';
                }
            } catch (err) {
                console.error('Recommendation request failed:', err);
                grid.innerHTML = '<p class="placeholder-msg">Error running recommendation algorithm.</p>';
            }
        });
    }
}

// ============================================================
// BOOKING MODAL & ACTIONS
// ============================================================
function openBookingModal(show) {
    selectedShow = show;
    const modal = document.getElementById('booking-modal');
    const info = document.getElementById('booking-show-info');
    const msg = document.getElementById('booking-msg');
    const seatsInput = document.getElementById('b-seats');
    const priceTag = document.getElementById('total-price-tag');

    msg.textContent = '';
    msg.className = 'msg';

    const formattedTime = new Date(show.showTime).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' });
    info.innerHTML = `
        <h4 style="font-size: 16px; margin-bottom: 4px; color: var(--primary);">${selectedMovie ? selectedMovie.title : 'Movie'}</h4>
        <p style="color: var(--text-muted); font-size: 13px;"><i class="fa-solid fa-clock"></i> ${formattedTime}</p>
    `;

    document.getElementById('booking-show-id').value = show.id;
    
    // Update live price
    const updatePrice = () => {
        const numSeats = parseInt(seatsInput.value) || 1;
        priceTag.textContent = `$${(numSeats * TICKET_PRICE).toFixed(2)}`;
    };
    seatsInput.oninput = updatePrice;
    updatePrice();

    modal.style.display = 'flex';
}

function closeBookingModal() {
    document.getElementById('booking-modal').style.display = 'none';
}

function initBookingForm() {
    const form = document.getElementById('booking-form');
    const msg = document.getElementById('booking-msg');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        msg.textContent = 'Processing booking...';

        const name = document.getElementById('b-name').value.trim();
        const email = document.getElementById('b-email').value.trim();
        const seats = parseInt(document.getElementById('b-seats').value);
        const showId = parseInt(document.getElementById('booking-show-id').value);

        try {
            const res = await fetch(`${API_BASE}/bookings`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name, email, seats, showId })
            });

            const data = await res.json();
            if (data.success) {
                msg.className = 'msg success';
                msg.innerHTML = `🎉 Booking Confirmed! <strong>Ticket Pass #${data.booking.id}</strong>`;
                setTimeout(() => {
                    closeBookingModal();
                    form.reset();
                    // Auto load my bookings tab
                    document.getElementById('c-email').value = email;
                    document.getElementById('c-id').value = data.booking.id;
                    showSection('my-bookings');
                    loadUserBookings(email);
                }, 2000);
            } else {
                msg.className = 'msg error';
                msg.textContent = data.error || 'Failed to confirm booking.';
            }
        } catch (err) {
            msg.className = 'msg error';
            msg.textContent = 'Server connection error.';
        }
    });
}

function initCancelForm() {
    const form = document.getElementById('cancel-form');
    const msg = document.getElementById('cancel-msg');

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        msg.textContent = 'Processing...';

        const bookingId = parseInt(document.getElementById('c-id').value);
        const email = document.getElementById('c-email').value.trim();

        try {
            const res = await fetch(`${API_BASE}/bookings/${bookingId}`, {
                method: 'DELETE',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email })
            });

            const data = await res.json();
            if (data.success) {
                msg.className = 'msg success';
                msg.textContent = data.message;
                form.reset();
                loadUserBookings(email);
            } else {
                msg.className = 'msg error';
                msg.textContent = data.error || 'Could not cancel booking.';
            }
        } catch (err) {
            msg.className = 'msg error';
            msg.textContent = 'Server connection error.';
        }
    });
}

async function loadUserBookings(email) {
    const container = document.getElementById('active-bookings-list');
    if (!container || !email) return;

    try {
        const res = await fetch(`${API_BASE}/bookings?email=${encodeURIComponent(email)}`);
        const data = await res.json();

        if (data.success && data.bookings && data.bookings.length > 0) {
            container.innerHTML = '';
            data.bookings.forEach(b => {
                const card = document.createElement('div');
                card.className = 'ticket-pass';
                card.innerHTML = `
                    <div class="ticket-pass-header">
                        <h4><i class="fa-solid fa-ticket"></i> Ticket Pass</h4>
                        <span class="ticket-id-tag">#${b.id}</span>
                    </div>
                    <p style="font-size: 14px; font-weight: 700;">Name: ${b.name}</p>
                    <p style="font-size: 13px; color: var(--text-muted);">Seats Reserved: ${b.seatsBooked}</p>
                    <span class="badge badge-primary" style="margin-top: 8px;">STATUS: ${b.status}</span>
                `;
                container.appendChild(card);
            });
        } else {
            container.innerHTML = '<div class="placeholder-msg"><p>No active bookings found for this email.</p></div>';
        }
    } catch (e) {
        console.error('Error fetching user bookings:', e);
    }
}

// ============================================================
// FEEDBACK REVIEWS
// ============================================================
async function loadFeedback() {
    const container = document.getElementById('feedback-list');
    container.innerHTML = '<div class="loader-container"><div class="spinner"></div></div>';

    try {
        const res = await fetch(`${API_BASE}/feedback`);
        const data = await res.json();

        if (data.success && data.feedback) {
            container.innerHTML = '';
            data.feedback.forEach(item => {
                const card = document.createElement('div');
                card.className = 'glass-panel feedback-card';
                let stars = '';
                for (let i = 1; i <= 5; i++) {
                    stars += i <= item.rating ? '<i class="fa-solid fa-star text-star"></i> ' : '<i class="fa-regular fa-star text-muted"></i> ';
                }
                card.innerHTML = `
                    <div class="fb-header">
                        <strong><i class="fa-solid fa-user-circle text-accent"></i> ${item.name}</strong>
                        <div>${stars}</div>
                    </div>
                    <p class="fb-comment">${item.comments}</p>
                    <small style="color: var(--text-muted); font-size: 12px; margin-top: 6px; display: block;">Submitted: ${item.date || 'Recent'}</small>
                `;
                container.appendChild(card);
            });
        }
    } catch (err) {
        container.innerHTML = '<p class="placeholder-msg">Could not load feedback.</p>';
    }
}

function initFeedbackForm() {
    const form = document.getElementById('feedback-form');
    const msg = document.getElementById('feedback-msg');
    const starBtns = document.querySelectorAll('.star-btn');
    const ratingInput = document.getElementById('f-rating');

    // Interactive Star Rating Selector
    starBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const val = parseInt(btn.getAttribute('data-rating'));
            ratingInput.value = val;
            starBtns.forEach(b => {
                const bVal = parseInt(b.getAttribute('data-rating'));
                if (bVal <= val) {
                    b.classList.add('active');
                } else {
                    b.classList.remove('active');
                }
            });
        });
    });

    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            msg.textContent = 'Submitting feedback...';

            const name = document.getElementById('f-name').value.trim();
            const rating = parseInt(ratingInput.value);
            const comments = document.getElementById('f-comments').value.trim();

            try {
                const res = await fetch(`${API_BASE}/feedback`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ name, rating, comments })
                });

                const data = await res.json();
                if (data.success) {
                    msg.className = 'msg success';
                    msg.textContent = 'Thank you for your feedback!';
                    form.reset();
                    loadFeedback();
                } else {
                    msg.className = 'msg error';
                    msg.textContent = data.error || 'Failed to submit feedback.';
                }
            } catch (err) {
                msg.className = 'msg error';
                msg.textContent = 'Server connection error.';
            }
        });
    }
}
