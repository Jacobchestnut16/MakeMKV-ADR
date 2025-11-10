import requests

from utils.config import TMDB_TOKEN

BASE_URL = "https://api.themoviedb.org/3"

def search(search_val):
    url = f"{BASE_URL}/search/movie?query={search_val}"
    headers = {"Authorization": f"Bearer {TMDB_TOKEN}"}
    response = requests.get(url, headers=headers)
    return response.json()

def get_movie(movie_id):
    url = f"{BASE_URL}/movie/{movie_id}"
    headers = {"Authorization": f"Bearer {TMDB_TOKEN}"}
    response = requests.get(url, headers=headers)
    return response.json()

