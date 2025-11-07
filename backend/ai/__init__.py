# backend/ai/__init__.py

"""
AI module for resume parsing and job-fit scoring.
This file makes the 'ai' folder a valid Python package.
"""

# Optional convenience imports (so you can import directly from backend.ai)
from .parser import parse_resume
from .scoring import compute_job_fit
