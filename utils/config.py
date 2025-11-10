from dotenv import load_dotenv
import os

load_dotenv()


PORT = os.getenv("PORT")
TMDB_TOKEN = os.getenv("TMDB_API_KEY", "")
if not TMDB_TOKEN:
    TMDB_TOKEN = os.getenv("TMDB_TOKEN", "")
