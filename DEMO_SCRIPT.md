# Demo Video Script (~5 minutes, both students speak)

Before recording, delete `study_buddy.db` for a clean start, make sure `.env` has a working key, and run `python app.py`.

| Time | Who | What to show / say |
|---|---|---|
| 0:00–0:40 | Student 1 | **The problem:** Re-reading notes is a passive way to study; practice questions work better but take time to write. Study Buddy writes them from your own notes and keeps your practice history. Introduce both team members. |
| 0:40–2:00 | Student 2 | **Full workflow:** Paste notes (or click *Use sample notes*), choose 5 questions, click *Generate*. Point out the loading message and the "AI: gemini-2.5-flash" badge. Answer the questions, click *Check my answers*, and show the green/red highlights, explanations, and score. |
| 2:00–2:50 | Student 1 | **Database:** Point to the new entry in *Saved study sessions*. **Refresh the page**, then **stop and restart the server** – it's still there. Open it, retake the quiz, and show that Practice history now has 2 attempts. (Optional: open `study_buddy.db` in DB Browser for SQLite to show the 3 tables.) |
| 2:50–3:40 | Student 2 | **How it connects:** Quickly show the code: `app.js` sends `fetch('/api/generate')` → `app.py` route → `ai_service.py` calls Gemini with our prompt → `database.py` saves to SQLite → JSON back to the page. Mention that the API key stays on the server in `.env`. |
| 3:40–4:30 | Student 1 | **How AI coding tools helped:** Generated the first full version, explained the code, helped debug. **One problem and what we learned:** _[your real problem from REFLECTION.md, e.g., the AI sometimes returned badly formatted JSON, so we validate the reply and skip broken questions.]_ |
| 4:30–5:00 | Student 2 | **Wrap-up:** Limitations (no logins, needs an API key, paste text only) and what we'd add next. |
