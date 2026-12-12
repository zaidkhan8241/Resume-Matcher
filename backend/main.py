from io import BytesIO

from docx import Document
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = FastAPI(title="Resume Matcher API")

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


@app.get("/")
def home():
    return {"message": "Resume Matcher API is running", "docs": "/docs"}


def extract_text(filename: str, content: bytes) -> str:
    """Extract text from a PDF or DOCX resume."""
    filename = filename.lower()

    try:
        if filename.endswith(".pdf"):
            reader = PdfReader(BytesIO(content))
            return "\n".join(page.extract_text() or "" for page in reader.pages)

        if filename.endswith(".docx"):
            document = Document(BytesIO(content))
            return "\n".join(paragraph.text for paragraph in document.paragraphs)

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="Could not read this file. Check that it is a valid PDF or DOCX.",
        ) from exc

    raise HTTPException(
        status_code=415,
        detail="Unsupported file type. Upload a PDF or DOCX file.",
    )


@app.post("/analyze")
async def analyze_resume(
    job_description: str = Form(...),
    resume: UploadFile = File(...),
):
    if not job_description.strip():
        raise HTTPException(status_code=400, detail="Enter a job description.")

    filename = resume.filename or ""
    content = await resume.read()

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File is too large. Maximum size is 5 MB.",
        )

    resume_text = extract_text(filename, content)

    if not resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text was found in the resume.",
        )

    try:
        vectorizer = TfidfVectorizer(stop_words="english")
        vectors = vectorizer.fit_transform([resume_text, job_description])

        score = float(cosine_similarity(vectors[0:1], vectors[1:2])[0][0])
        percentage = round(score * 100, 2)

        # Helpful terms that appear in both texts.
        terms = vectorizer.get_feature_names_out()
        resume_vector = vectors[0].toarray()[0]
        jd_vector = vectors[1].toarray()[0]

        matched_terms = [
            terms[i]
            for i in range(len(terms))
            if resume_vector[i] > 0 and jd_vector[i] > 0
        ]

    except ValueError:
        percentage = 0.0
        matched_terms = []

    return {
        "match_percentage": percentage,
        "matched_terms": matched_terms[:30],
        "note": (
            "This is a text-similarity score, not a probability of getting "
            "hired or a definitive measure of qualification."
        ),
    }
