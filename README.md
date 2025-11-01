# AI Roadmap Study Planner

This is a small study-planner web app implementing your 300-day roadmap concept. It is designed to be usable as:

- A static front-end (pure HTML/CSS/JS) that stores everything in the browser (localStorage). This is the easiest to deploy to Vercel or Netlify.
- An optional lightweight Flask backend providing endpoints for backups and file uploads if you want server-side storage.

Features in this scaffold (MVP):

- Day-by-day list (300 days pre-populated with compact titles). Select a day to view details.
- Add learning resources (title, URL, type), favorite them, open in new tab.
- Notes with Markdown support (preview via marked.js) and code syntax highlighting (highlight.js). A richer editor (EasyMDE) is integrated with autosave/drafts per day. Attach images saved as base64 in localStorage.
- Simple chatbot that searches notes/resources for keywords (client-side).
- Export/import backup of all data as JSON.

Tech stack:

- Frontend: HTML, CSS, JavaScript (client-side only, can be served statically).
- Backend (optional): Python Flask (small API endpoints). Not required for static deploy.

How to run locally (with backend):

1. Create a virtual environment and install requirements:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Run the Flask app:

```powershell
python app.py
```

Open http://127.0.0.1:5000 in your browser.

Static-only deploy to Vercel / Netlify:

- If you want purely static hosting (no backend), deploy the `templates/index.html` and `static/` folder as the site root. The app stores data in the browser and will work without a server.

Notes & next steps:

- This is an MVP scaffold focusing on functionality you requested. Next steps I can implement on request:
  - Full pre-population of the exact text for every day in the roadmap.
  - Rich-text editor (e.g., SimpleMDE) with autosave.
  - Smart reminders using Service Workers + push notifications (requires server or supported host).
  - Better chatbot: integrate with an LLM API (OpenAI/Azure) with server-side proxy for API keys.
  - User accounts and cloud sync (requires a server and DB).

If you'd like, I can now:

1. Expand the day titles to exactly match your provided schedule.
2. Implement the richer features (reminders, tagging UI, search across notes, nicer UI polish).
3. Prepare exact deployment instructions for Vercel/Netlify (static) or Render/Vercel functions (with Flask backend).

Tell me which of the above you'd like me to do next and I will continue.
