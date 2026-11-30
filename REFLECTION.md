# Vibe Coding Reflection

Each student documents **three** AI coding interactions. At least one (per team) must describe a problem and how you solved it. Short notes or screenshots with captions are fine.

> Fill these in with what **you actually did**. Interaction 1 below is already drafted from the first prompt to Claude – edit it so it's in your own words. For the others, pick real moments as you run, test, and improve the app. There are ideas at the bottom.

---

## Student 1: _[Name]_

### Interaction 1 – Generating the first version
- **What we wanted:** A complete first version of an app that meets the assignment: webpage, database, AI feature, and the full input → AI → database → display workflow.
- **What we asked:** We gave Claude the assignment and asked it to "create whatever is easiest that fulfills the requirements" (we're undergrads, so no graduate enhancement).
- **What happened:** Claude chose a Study Assistant built with Flask, SQLite, and the Google Gemini API. It made the backend, database tables, AI prompt, a one-page frontend, and a README. It also added a "demo mode" so the app runs without an API key, and tested the workflow before giving it to us.
- **What we did next:** _[e.g., We ran it locally, created our Gemini key, put it in `.env`, and generated questions from our own class notes. We checked that sessions were still there after restarting the server.]_

### Interaction 2 – _[title]_
- **What I wanted:**
- **What I asked:**
- **What happened:**
- **What I did next:**

### Interaction 3 – _[title]_
- **What I wanted:**
- **What I asked:**
- **What happened:**
- **What I did next:**

---

## Student 2: _[Name]_

### Interaction 1 – _[title]_
- **What I wanted:**
- **What I asked:**
- **What happened:**
- **What I did next:**

### Interaction 2 – _[title]_
- **What I wanted:**
- **What I asked:**
- **What happened:**
- **What I did next:**

### Interaction 3 – _[title]_ (problem we worked through)
- **What I wanted:**
- **What I asked:**
- **What happened:**
- **What I did next:**

---

## Ideas for real follow-up interactions (try these, then write them up)

1. **Explain the code:** Ask the AI, "Explain how a click on 'Generate questions' gets to the database and back to the page." Good preparation for the "both students must explain" requirement.
2. **Bad AI output (problem example):** AI models sometimes wrap JSON in ```` ``` ```` code fences, or return a question with only 3 choices. Ask the AI how the app handles this, then test it. (`_parse_questions` in `ai_service.py` removes fences and skips broken questions.) Write up what you saw.
3. **Setup errors (common problem example):** If you get `Gemini API error 400/403` (bad key) or `429` (rate limit) or a `ModuleNotFoundError: flask`, paste the error into the AI and describe how you fixed it.
4. **Improve something:** e.g., "Add a difficulty setting (easy/medium/hard) that changes the prompt," "Show which questions I got wrong most often," or "Add a search box for saved sessions." Test it and describe what you had to fix.
5. **Usability:** Ask the AI to review the page for clarity, then change one thing (labels, loading message, colors).
