# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.  
Run the tests: `pip install pytest && pytest -q`. Three tests fail today. See `ISSUE.md`.

How to start the app locally:  

Backend: `uvicorn backend.main:app --reload --port 8000`  
Frontend: `cd frontend`  
`npm run dev`