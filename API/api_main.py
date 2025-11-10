from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from API.routes import *

def create_app():
    app = FastAPI(title="JellyStat-ADR TMDB", version="1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
        allow_credentials=True,
    )

    return app