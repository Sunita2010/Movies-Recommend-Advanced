import streamlit as st
import requests
from model import recommend, movies

st.set_page_config(layout="wide")

# 🎨 NETFLIX STYLE CSS
st.markdown("""
<style>
body {
    background-color: #0e1117;
}
.title {
    text-align:center;
    font-size:40px;
    color:#E50914;
    font-weight:bold;
}
.card {
    background:#1c1c1c;
    padding:10px;
    border-radius:12px;
    transition: transform 0.3s;
}
.card:hover {
    transform: scale(1.05);
}
.rating {
    color: gold;
    font-size: 14px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("<div class='title'>🎬 Netflix Style Movie Recommender</div>", unsafe_allow_html=True)

# 🔑 API KEY
API_KEY = "f91b3dec6078903951125470f6f28507"

# 🌍 Language Filter (REAL)
language = st.selectbox("🌍 Select Language", ["All", "Hindi", "Punjabi", "English"])

# 🎭 Actor Search
actor_name = st.text_input("🎭 Search by Actor (optional)")

# 🎯 Movie Dropdown
selected_movie = st.selectbox("Choose a movie", movies['title'].values)

# 🎥 Fetch full movie data
def fetch_movie_data(movie):
    try:
        url = f"https://api.themoviedb.org/3/search/movie?api_key={API_KEY}&query={movie}"
        data = requests.get(url).json()

        if data.get('results'):
            movie_data = data['results'][0]

            poster = None
            if movie_data.get('poster_path'):
                poster = "https://image.tmdb.org/t/p/w500/" + movie_data['poster_path']

            rating = movie_data.get('vote_average', 'N/A')
            movie_id = movie_data.get('id')

            return poster, rating, movie_id
    except:
        pass

    return None, "N/A", None

# 🎭 Actor Filter using API
def check_actor(movie_id, actor_name):
    if not actor_name:
        return True

    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}/credits?api_key={API_KEY}"
        data = requests.get(url).json()

        for cast in data.get('cast', []):
            if actor_name.lower() in cast['name'].lower():
                return True
    except:
        return False

    return False

# 🌍 Language Filter (API based)
def check_language(movie_id):
    if language == "All":
        return True

    lang_map = {
        "Hindi": "hi",
        "Punjabi": "pa",
        "English": "en"
    }

    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}"
        data = requests.get(url).json()

        return data.get('original_language') == lang_map[language]
    except:
        return False

# ▶️ Trailer
def trailer(movie):
    return f"https://www.youtube.com/results?search_query={movie}+trailer"

# 🎯 BUTTON
if st.button("Recommend"):

    recommendations = recommend(selected_movie)

    st.subheader("🔥 Top 10 Recommendations")

    cols = st.columns(5)

    count = 0

    for movie in recommendations:

        poster, rating, movie_id = fetch_movie_data(movie)

        # Apply filters
        if not check_language(movie_id):
            continue

        if not check_actor(movie_id, actor_name):
            continue

        with cols[count % 5]:

            st.markdown("<div class='card'>", unsafe_allow_html=True)

            # Poster
            if poster:
                st.image(poster)
            else:
                st.markdown("❌ Poster Not Available")

            # Title
            st.write(movie)

            # Rating
            st.markdown(f"<div class='rating'>⭐ {rating}</div>", unsafe_allow_html=True)

            # Trailer
            st.markdown(f"[▶️ Watch Trailer]({trailer(movie)})")

            st.markdown("</div>", unsafe_allow_html=True)

        count += 1

        if count == 10:
            break