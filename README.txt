
Ophthalmology Triage Prototype
==============================

Contents:
  - app.py                 : Flask backend serving frontend and triage endpoint
  - templates/index.html   : Simple single-page frontend (dynamic form)
  - static/                : (empty - for future assets)

How to run locally:
  1. Install requirements:
     pip install flask

  2. Run:
     python app.py

  3. Open in browser:
     http://127.0.0.1:5000/

Notes:
  - This is a prototype decision-support tool for demonstration and testing only.
  - The triage rules are simplified heuristics and NOT production-ready.
  - Do not use this prototype for clinical decision-making without proper validation.
