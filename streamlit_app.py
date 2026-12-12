import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000/analyze"

st.set_page_config(
    page_title="Resume Matcher",
    page_icon="📄",
    layout="centered",
)

st.title("📄 Resume–Job Description Matcher")
st.write(
    "Upload a resume and paste a job description to calculate their "
    "TF-IDF cosine similarity."
)

job_description = st.text_area(
    "Job description",
    height=250,
    placeholder="Paste the full job description here...",
)

resume_file = st.file_uploader(
    "Upload your resume",
    type=["pdf", "docx"],
    help="Accepted formats: PDF and DOCX. Maximum size: 5 MB.",
)

if st.button("Analyze match", type="primary", use_container_width=True):
    if not job_description.strip():
        st.error("Please paste a job description.")
    elif resume_file is None:
        st.error("Please upload a PDF or DOCX resume.")
    else:
        try:
            with st.spinner("Analyzing resume..."):
                response = requests.post(
                    API_URL,
                    data={"job_description": job_description},
                    files={
                        "resume": (
                            resume_file.name,
                            resume_file.getvalue(),
                            resume_file.type or "application/octet-stream",
                        )
                    },
                    timeout=60,
                )

            if response.ok:
                result = response.json()
                score = result["match_percentage"]

                st.subheader("Match result")
                st.metric("Cosine similarity", f"{score}%")
                st.progress(min(max(score / 100, 0.0), 1.0))

                matched_terms = result.get("matched_terms", [])
                if matched_terms:
                    st.write("**Terms found in both:**")
                    st.write(", ".join(matched_terms))
                else:
                    st.info("No shared terms were found.")

                st.caption(result.get("note", ""))

            else:
                try:
                    message = response.json().get("detail", response.text)
                except ValueError:
                    message = response.text
                st.error(f"Analysis failed: {message}")

        except requests.exceptions.ConnectionError:
            st.error(
                "Could not connect to the backend. Start FastAPI in another "
                "terminal and try again."
            )
        except requests.exceptions.Timeout:
            st.error("The request timed out. Try a smaller file.")
        except requests.exceptions.RequestException as exc:
            st.error(f"Request error: {exc}")

st.caption(
    "The score compares text patterns; it does not determine a person's "
    "qualifications or predict hiring outcomes."
)
