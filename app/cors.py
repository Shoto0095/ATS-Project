import os
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()  # load .env during local development


def setup_cors(app):

    allowed_origins = os.getenv("ALLOWED_ORIGINS", "")
    domains = [d.strip() for d in allowed_origins.split(",") if d.strip()]
    if not domains:
        # default to localhost when env is not set
        domains = ["localhost"]

    escaped = "|".join(d.replace(".", r"\.") for d in domains)
    allow_origin_regex = rf"^https?://([a-z0-9-]+\.)*({escaped})(:\d+)?$"

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
