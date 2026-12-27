"""Authenticated local installation serving the client and the API from one port."""

from fastapi.staticfiles import StaticFiles

from baymark.main import app

app.mount("/", StaticFiles(directory="../web/dist", html=True), name="web")
