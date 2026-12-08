"""Vercel and local entry point for the Airbnb Data Analysis Dashboard."""

import os

from app import app, dash_app

__all__ = ["app", "dash_app"]

if __name__ == "__main__":
    dash_app.run(
        debug=False,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8050")),
    )
