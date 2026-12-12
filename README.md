# Resume Matcher

A small app that compares a resume against a job description and scores how
well they match using **TF-IDF cosine similarity**.

- **Backend** — FastAPI service that extracts text from PDF/DOCX resumes and
  computes the similarity score (`backend/main.py`).
- **Frontend** — Streamlit UI that sends the resume and job description to the
  backend and displays the result (`streamlit_app.py`).

> The score measures text overlap between two documents. It is **not** a
> probability of being hired or a definitive measure of qualification.

## Project structure

```
Resume matcher/
├── backend/
│   └── main.py          # FastAPI API: PDF/DOCX text extraction + TF-IDF scoring
├── streamlit_app.py     # Streamlit frontend
├── requirements.txt
└── .gitignore
```

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run

Start the API in one terminal:

```powershell
uvicorn backend.main:app --reload
```

Interactive API docs are available at http://127.0.0.1:8000/docs.

Then start the Streamlit UI in another terminal:

```powershell
streamlit run streamlit_app.py
```

Open the URL Streamlit prints (usually http://localhost:8501), paste a job
description, upload a PDF or DOCX resume, and click **Analyze match**.

## API

### `POST /analyze`

Multipart form data:

| Field             | Type   | Description                        |
| ----------------- | ------ | ---------------------------------- |
| `job_description` | string | Full job description text          |
| `resume`          | file   | Resume as PDF or DOCX (max 5 MB)   |

Example response:

```json
{
  "match_percentage": 42.17,
  "matched_terms": ["api", "fastapi", "python", "sql"],
  "note": "This is a text-similarity score, not a probability of getting hired or a definitive measure of qualification."
}
```

Errors: `400` for an empty job description / unreadable resume, `413` for files
over 5 MB, and `415` for unsupported file types.

## How it works

1. The resume is uploaded to the API.
2. Text is extracted from the PDF (`pypdf`) or DOCX (`python-docx`).
3. A `TfidfVectorizer` (English stop words) is fit on both the resume and the
   job description.
4. `cosine_similarity` between the two vectors gives the score, which is shown
   as a percentage along with the terms found in both documents.
