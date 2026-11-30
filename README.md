# Study Buddy – AI Practice Question Generator

**Team:** _[Student 1 name]_ and _[Student 2 name]_
**Course:** _[Course number]_ – Vibe Coding Project

## Description

Study Buddy turns your class notes into practice quizzes. You paste notes into the webpage, an AI model (Google Gemini) writes multiple-choice questions with explanations, and everything is saved in a database. You can come back later, open any saved study session, retake the quiz, and see your practice history (scores over time).

**Workflow:** user pastes notes → Gemini generates questions → questions saved in SQLite → quiz shown on the page → each attempt's score is saved → saved sessions and history can be reopened anytime.

## Tools and technologies

| Part | What we used |
|---|---|
| Frontend | HTML, CSS, plain JavaScript (`fetch` calls), one page |
| Backend | Python 3 + Flask |
| Database | SQLite (file `study_buddy.db`, created automatically) |
| AI feature | Google Gemini API (`gemini-2.5-flash`, free tier), called from the server |
| AI coding assistant | Claude _(add any others you used)_ |

### How the parts connect

- `templates/index.html` + `static/app.js` – the webpage. JavaScript sends requests to the Flask API and draws the quiz.
- `app.py` – Flask routes:
  - `POST /api/generate` – takes notes → calls the AI → saves to the DB → returns the questions
  - `GET /api/sessions` – lists saved sessions
  - `GET /api/sessions/<id>` – one session with its questions and attempts
  - `POST /api/sessions/<id>/attempts` – grades answers and saves the score
  - `DELETE /api/sessions/<id>` – deletes a session
- `ai_service.py` – builds the prompt, calls Gemini, and checks that the reply is valid JSON with 4 choices per question.
- `database.py` – creates the tables and does all reads and writes.

### What is stored (3 tables)

- **sessions** – title, original notes, which AI model was used, created time
- **questions** – question text, 4 choices, index of the correct answer, explanation
- **attempts** – score, total, and time for each practice attempt

## How to run

Requires Python 3.9+.

```bash
# 1. (optional) create a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. install Flask
pip install -r requirements.txt

# 3. add your API key
cp .env.example .env             # Windows: copy .env.example .env
#    then open .env and paste your key from https://aistudio.google.com/apikey

# 4. start the app
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

**Trying it out:** click **Use sample notes** (photosynthesis notes are filled in), then **Generate questions with AI**. Answer the questions, click **Check my answers**, and the score appears under Practice history. Refresh the page or restart the server — the session is still listed under **Saved study sessions**.

**No API key yet?** The app still runs in a clearly labeled *demo mode* that makes simple fill-in-the-blank questions without AI, so you can test the page and database. Use a real key for the actual AI feature and for the demo video.

## Contributions

- **[Student 1]:** _e.g., planned the app with the AI assistant, built and tested the Gemini integration (`ai_service.py`), wrote the prompt, handled bad AI responses._
- **[Student 2]:** _e.g., built the webpage and styling, connected the database (`database.py`), added the practice history feature, recorded the demo._
- **Both:** tested the full workflow, fixed bugs, wrote the README and reflection.

## Known limitations

- No user accounts – everyone using the app sees the same saved sessions.
- The AI can occasionally write a weak or debatable question; the explanation helps you check it.
- Notes are limited to 20,000 characters; uploading files (PDF/Word) is not supported – paste text instead.
- Needs internet access and a Gemini API key for the AI feature (free tier has rate limits).
- Runs locally only (not deployed).

## Security note

The API key lives only in `.env` on the server side and is never sent to the browser. `.env` is listed in `.gitignore` – do not submit it.
