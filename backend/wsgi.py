"""WSGI entry point for production servers: `gunicorn wsgi:app`.

Also picked up first by the `flask` CLI (e.g. `flask db upgrade`) when FLASK_APP is unset.
"""
import os
from app import create_app

app = create_app(os.getenv('FLASK_ENV', 'production'))
