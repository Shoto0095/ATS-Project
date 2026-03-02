from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from typing import List, Optional
import tempfile
import os
import traceback

from .cors import setup_cors
from services.llm import invoke_chain_async
from services.resume_parser import parse_resume_async
from services.ats_matcher import match_resume_to_jd
from services.skills_matcher import match_resume_to_skills

app = FastAPI(title="AI Job Description Generator (Optimized)")
setup_cors(app)

# =========================
# Job Description Generator
# =========================
@app.post("/generate-jd")
async def generate_jd(request: dict):
    try:
        data = request.get("data", request)

        if not data or not isinstance(data, dict):
            raise HTTPException(
                status_code=400,
                detail="Request body must be a valid JSON object"
            )

        if "job_title" not in data:
            raise HTTPException(
                status_code=400,
                detail="job_title field is required"
            )

        job_title = data.get("job_title")
        if not str(job_title).strip():
            raise HTTPException(
                status_code=400,
                detail="job_title cannot be empty"
            )

        result_html = await invoke_chain_async(data)

        return {
            "status": "success",
            "job_description": result_html
        }

    except HTTPException:
        raise
    except Exception:
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail="Internal server error")


# =========================
# Resume Parsing (pymupdf + Gemini)
# =========================
@app.post("/parse-resume")
async def parse_resume_api(file: UploadFile = File(...)):
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file uploaded")

        suffix = os.path.splitext(file.filename)[1].lower()
        if suffix not in [".pdf", ".docx", ".doc"]:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type. Supported: pdf, docx, doc"
            )

        # Save to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name

        try:
            parsed_data = await parse_resume_async(tmp_path)

            return {
                "status": "success",
                "data": parsed_data
            }
        finally:
            os.remove(tmp_path)

    except HTTPException:
        raise
    except Exception:
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail="Internal server error")

# =========================
# Resume Parsing + JD Match
# =========================
@app.post("/match_resume_to_jd")
async def parse_and_match_api(
    file: UploadFile = File(...),
    jd: str = File(...)
):
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file uploaded")

        suffix = os.path.splitext(file.filename)[1].lower()

        if suffix not in [".pdf", ".docx", ".doc"]:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type. Supported: pdf, docx, doc"
            )

        if not jd.strip():
            raise HTTPException(
                status_code=400,
                detail="JD text cannot be empty"
            )

        # Save resume to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name

        try:
            # Parse resume + ATS match
            result = await match_resume_to_jd(tmp_path, jd)

            return {
                "status": "success",
                "data": result
            }

        finally:
            os.remove(tmp_path)

    except HTTPException:
        raise

    except Exception:
        print(traceback.format_exc())
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )


# =========================
# Resume Parsing + Skill Match
# =========================
@app.post("/match_resume_to_skills")
async def match_resume_to_skills_api(
    file: UploadFile = File(...),
    skills: List[str] = Form(...),
    jd: Optional[str] = File(None)
):
    try:

        # Validate skills list
        if not skills:
            raise HTTPException(
                status_code=400,
                detail="Skills list cannot be empty"
            )

        # Validate file
        suffix = os.path.splitext(file.filename)[1].lower()

        if suffix not in [".pdf", ".docx", ".doc"]:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type"
            )

        # Convert list → text for LLM
        skills_text = ", ".join(skills)

        # Save temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name

        try:

            result = await match_resume_to_skills(
                tmp_path,
                skills_text,
                jd
            )

            return {
                "status": "success",
                "data": result
            }

        finally:
            os.remove(tmp_path)

    except HTTPException:
        raise

    except Exception:
        print(traceback.format_exc())
        raise HTTPException(500, "Internal server error")