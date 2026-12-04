"""Vercel serverless entry point.

Vercel's Python builder imports this module and looks for an `app` object.
We re-export the Flask app from the project root so the same code runs
locally (`python app.py`) and on Vercel.
"""

import os
import sys

# Ensure the project root (which holds app.py and the module folders) is on
# sys.path when this file is imported from api/ by the Vercel runtime.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app import app  # noqa: E402

# Vercel also accepts `handler`; expose it for compatibility.
handler = app
